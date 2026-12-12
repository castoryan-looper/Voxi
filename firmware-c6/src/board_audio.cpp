#if !defined(VOXI_BOARD_AMOLED) && !defined(VOXI_BOARD_MINICAM) && !defined(VOXI_BOARD_TAIJI) && !defined(VOXI_BOARD_TAIJI)
#include "board_profile.h"
#ifdef VOXI_BOARD_ALPHA
#include "minicam_modem.h"
#include "radio_network.h"
#include <atomic>
#include <esp_timer.h>
#endif
#include "board_audio.h"
#include "diagnostics.h"
#include "output_gain.h"
#include <WiFi.h>
#include <HWCDC.h>
#include <math.h>
#include <Preferences.h>
#if __has_include("config.h")
#include "config.h"
#else
#include "config.example.h"
#endif
#include <driver/i2s_std.h>
#include <driver/i2c_master.h>
#include <esp_codec_dev.h>
#include <esp_codec_dev_defaults.h>
#if ENABLE_EPAPER
#ifdef VOXI_BOARD_S3G
#include <s3g_screen.h>
#else
#include <GxEPD2_BW.h>
#endif
#include <SPI.h>
#endif

static i2s_chan_handle_t output,input;
static i2c_master_bus_handle_t bus;
static i2c_master_dev_handle_t expander;
static esp_codec_dev_handle_t codec;
static volatile bool standbyRequested=false,standbyDisplayReady=false;
static int volumePercent=45;static int codecDacRegister=-1;
int speakerVolume(){return volumePercent;}
bool speakerSetVolume(int percent){
  if(percent<0||percent>100)return false;Preferences p;if(!p.begin("voxi-audio",false))return false;
  bool ok=p.putUChar("volume",percent)==1;p.end();if(ok)volumePercent=percent;return ok;
}
static void expWrite(uint8_t reg,uint8_t value){uint8_t b[]={reg,value};ESP_ERROR_CHECK(i2c_master_transmit(expander,b,2,100));}

static int batteryMv=-1,batteryLevel=-1;
int batteryPercent(){return batteryLevel;}
int batteryMillivolts(){return batteryMv;}
#ifdef VOXI_BOARD_ALPHA
struct AlphaEncoder {
  int pinA, pinB;
  int previous=0, steps=0;
  std::atomic<int> pending{0};
  std::atomic<unsigned> edges{0}, detents{0}, levels{0};

  int read() const { return (digitalRead(pinA)<<1)|digitalRead(pinB); }
  void sample() {
    static constexpr int8_t transitions[]={0,-1,1,0,1,0,0,-1,-1,0,0,1,0,1,-1,0};
    int next=read();
    if(next!=previous){edges++;levels.fetch_or(1u<<next);}
    steps+=transitions[(previous<<2)|next];
    previous=next;
    if(abs(steps)>=4){
      detents++;
      pending.fetch_add(steps>0?1:-1,std::memory_order_relaxed);
      steps=0;
    }
  }
};
static AlphaEncoder volumeEncoder{10,48};
static AlphaEncoder channelEncoder{BOARD_ENCODER_A,BOARD_ENCODER_B};
static esp_timer_handle_t encoderTimer;
static int setupChannel=0;

int alphaTakeChannelDelta(){return channelEncoder.pending.exchange(0);}
void alphaSetDisplayChannel(int channel){setupChannel=channel;}

static void sampleAlphaEncoders(void*){
  volumeEncoder.sample();
  channelEncoder.sample();
}
static void startAlphaEncoders(){
  volumeEncoder.previous=volumeEncoder.read();
  channelEncoder.previous=channelEncoder.read();
  esp_timer_create_args_t args{};
  args.callback=sampleAlphaEncoders;
  args.name="alpha_encoders";
  ESP_ERROR_CHECK(esp_timer_create(&args,&encoderTimer));
  ESP_ERROR_CHECK(esp_timer_start_periodic(encoderTimer,1000));
}
static void alphaVolumeTick(){
  int delta=volumeEncoder.pending.exchange(0);
  if(delta)volumePercent=constrain(volumePercent+5*delta,0,100);
}

#endif
void boardStatusTick(){
#ifdef VOXI_BOARD_ALPHA
  alphaVolumeTick();
#endif
  static uint32_t last=0;
  if(last&&millis()-last<30000)return;
  last=millis();uint32_t total=0;
  // Board ADC channel 0 / GPIO0, calibrated millivolts, 1:2 divider.
  for(int i=0;i<16;i++)total+=analogReadMilliVolts(BOARD_BAT_ADC);
  int mv=(total/16)*2;
  if(mv<2800||mv>4500){batteryMv=batteryLevel=-1;return;}
  batteryMv=mv;
  // Voltage estimate, not a coulomb counter. Match the board vendor range.
  int estimate=constrain((mv-3000)*100/1120,0,100);
  if(batteryLevel<0||abs(estimate-batteryLevel)>=3)batteryLevel=estimate;
}

static volatile uint32_t screenFullRefreshes=0,screenPartialRefreshes=0;
#if ENABLE_EPAPER
#ifdef VOXI_BOARD_S3G
static S3GScreen screen;
#elif defined(VOXI_BOARD_ALPHA)
using AlphaPanel = GxEPD2_270_GDEY027T91;
static GxEPD2_BW<AlphaPanel, AlphaPanel::HEIGHT> screen(AlphaPanel(13,14,15,16));
#else
static GxEPD2_BW<GxEPD2_154_D67,200> screen(GxEPD2_154_D67(7,15,11,10));
#endif
struct ScreenState{int volume=0;bool cellular=false,dataReady=false;int channel=0,battery=-1,signal=0;bool online=false,setup=false,hotspot=false,wifi=false,gateway=false,usb=false;char name[24]={},key[16]={},label[24]={};RadioDebugSnapshot debug;ChannelLabel channelLabel;};
static QueueHandle_t screenQueue;
static ScreenState screenBase;
static void enqueueScreen(ScreenState s){
#ifdef VOXI_BOARD_ALPHA
  if(s.setup)s.channel=setupChannel;
  s.volume=speakerVolume();
  s.cellular=radioUsesCellular();
  s.dataReady=s.cellular&&minicamModemReady();
  s.wifi=!s.cellular&&WiFi.status()==WL_CONNECTED;
  if(s.cellular){
    int csq=s.dataReady?minicamSignal():-1;
    s.signal=csq<0||csq>31?0:1+(csq>=10)+(csq>=16)+(csq>=22);
  }
#endif
  screenBase=s;s.channelLabel=radioChannelLabel(s.channel);s.debug=radioDebugRead();xQueueOverwrite(screenQueue,&s);}
#ifdef VOXI_BOARD_ALPHA
static volatile int renderedVolume=-1, renderedBars=0, renderedLink=-1;
static void alphaPage(const ScreenState& s){
  constexpr auto ink=GxEPD_BLACK;
  screen.setTextWrap(false);
  screen.setTextSize(1);
  const bool connected=s.cellular?s.dataReady:s.wifi;
  if(s.cellular){
    for(int i=0;i<4;i++){
      int h=4+i*4,x=8+i*6;
      if(i<s.signal)screen.fillRect(x,24-h,4,h,ink);
      else screen.drawRect(x,24-h,4,h,ink);
    }
  }else{
    screen.fillCircle(19,23,2,ink);
    for(int i=0;i<3;i++)if(!connected||i<s.signal)screen.drawCircleHelper(19,23,5+4*i,3,ink);
  }
  if(!connected)screen.drawLine(6,7,32,26,ink);
  screen.setCursor(38,13);screen.printf("%s %s",s.cellular?"4G":"WiFi",connected?"ON":"OFF");
  screen.setCursor(112,13);
  if(s.battery<0)screen.print("--");else screen.printf("%3d%%",s.battery);
  screen.drawRect(141,10,24,13,ink);screen.fillRect(165,14,3,5,ink);
  if(s.battery>0)screen.fillRect(143,12,max(1,s.battery/5),9,ink);
  screen.drawFastHLine(6,32,164,ink);
  screen.setCursor(8,44);screen.print("VOXI / ALPHA");
  screen.setCursor(8,64);
  if(s.setup){
    screen.setTextSize(2);screen.printf("%.13s",s.name);
    screen.setTextSize(1);screen.setCursor(8,94);
    screen.print(s.hotspot?"http://192.168.4.1/":"http://127.0.0.1:8788/");
    screen.setCursor(8,109);
    if(s.hotspot)screen.printf("KEY: %s",s.key);else screen.print("Chrome / Edge: Connect USB");
  }else{
    auto& label=s.channelLabel;
    screen.setTextSize(4);
    if(label.disabled())screen.print("CH --");else screen.printf("CH %02d",label.number(s.channel));
    screen.setTextSize(1);screen.setCursor(8,105);
    if(label.hasBitmap)screen.drawBitmap(8,100,label.bitmap,ChannelLabel::width,ChannelLabel::height,ink);
    else if(!label.disabled()&&label.asciiName())screen.printf("%.22s",label.name);
    else screen.print(s.online||s.gateway?"Cloud connected":"Cloud offline");
  }
  if(s.setup){screen.setCursor(8,119);screen.printf("CH %02d",s.channelLabel.number(s.channel));}
  screen.drawRoundRect(6,132,164,32,4,ink);
  screen.setCursor(12,142);screen.setTextSize(strlen(s.debug.phase)>12?1:2);screen.printf("%.25s",s.debug.phase);
  screen.setTextSize(2);screen.setCursor(8,182);screen.printf("VOL  %3d%%",s.volume);
  screen.drawRect(8,207,160,13,ink);
  if(s.volume>0)screen.fillRect(10,209,156*s.volume/100,9,ink);
  screen.setTextSize(1);screen.setCursor(8,240);screen.print(s.setup?"USB / NETWORK SETUP":"Hold PTT to talk");
}
#else
static void statusIcons(const ScreenState& state){
  const int color=GxEPD_BLACK;
  // Wi-Fi arcs. A slash distinguishes disconnected from a weak signal.
  screen.fillCircle(20,23,2,color);
  for(int i=0;i<3;i++){
    int radius=5+i*4;
    if(state.wifi&&i<state.signal)screen.drawCircleHelper(20,24,radius,3,color);
    else if(!state.wifi)screen.drawCircleHelper(20,24,radius,3,color);
  }
  if(!state.wifi)screen.drawLine(7,10,32,27,color);
  screen.setTextSize(1);screen.setCursor(39,15);screen.print(state.wifi?"WiFi":"OFF");
  screen.drawRoundRect(146,9,31,15,2,color);screen.fillRect(177,13,3,7,color);
  screen.setCursor(108,14);
  if(state.battery<0){screen.print("--");screen.setCursor(158,13);screen.print('?');}
  else{screen.printf("~%d%%",state.battery);int cells=state.battery>0?max(1,(state.battery+24)/25):0;for(int i=0;i<cells;i++)screen.fillRect(149+i*6,12,4,9,color);}
  screen.drawFastHLine(10,33,180,color);
}

#endif
static void screenTask(void*){
#if defined(VOXI_BOARD_ALPHA)
  SPI.begin(11,-1,12,13);
  screen.epd2.selectSPI(SPI,SPISettings(2000000,MSBFIRST,SPI_MODE0));
#elif !defined(VOXI_BOARD_S3G)
  pinMode(7,OUTPUT);pinMode(11,OUTPUT);pinMode(15,OUTPUT);
  SPI.begin(6,4,5,7);
#endif
#ifdef VOXI_BOARD_ALPHA
  screen.init(115200,true,10,false);
  screen.setRotation(0);
#else
  screen.init(0,true,20,false);
#endif
  ScreenState state,previous;bool drawn=false;unsigned refreshes=0;uint32_t refreshCompletedAt=0;
  while(true){
    if(standbyRequested){screen.powerOff();standbyDisplayReady=true;vTaskSuspend(nullptr);}
    if(xQueueReceive(screenQueue,&state,pdMS_TO_TICKS(25))!=pdTRUE)continue;
    // Coalesce rapid channel changes. Screen BUSY waits run in this low-priority task.
#ifdef VOXI_BOARD_S3G
    vTaskDelay(pdMS_TO_TICKS(1000));
#else
    vTaskDelay(pdMS_TO_TICKS(100));
#endif
    ScreenState next;
    while(xQueueReceive(screenQueue,&next,0)==pdTRUE)state=next;
    // Progress counters and jitter events remain live in USB status, but do
    // not repaint e-paper every second during the same interaction phase.
    if(!strcmp(state.debug.phase,"BUFFERING")||!strcmp(state.debug.phase,"DRAINING"))strlcpy(state.debug.phase,"PLAYING",sizeof(state.debug.phase));
    bool active=!strcmp(state.debug.phase,"PLAYING")||!strcmp(state.debug.phase,"RECORDING")||!strcmp(state.debug.phase,"SENDING")||!strcmp(state.debug.phase,"WAIT AI");
    bool labelChanged=memcmp(&state.channelLabel,&previous.channelLabel,sizeof(ChannelLabel))!=0;
    bool samePage=state.volume==previous.volume&&state.cellular==previous.cellular&&state.dataReady==previous.dataReady&&drawn&&!labelChanged&&state.channel==previous.channel&&state.online==previous.online&&state.setup==previous.setup&&state.hotspot==previous.hotspot&&state.wifi==previous.wifi&&state.gateway==previous.gateway&&state.usb==previous.usb&&!strcmp(state.name,previous.name)&&!strcmp(state.key,previous.key);
#ifdef VOXI_BOARD_S3G
    // Snapshot status in idle. Never follow per-second counters in speech.
    if(active)continue;
    bool pageChanged=!drawn||labelChanged||state.channel!=previous.channel||state.setup!=previous.setup||state.hotspot!=previous.hotspot||state.usb!=previous.usb||strcmp(state.name,previous.name)||strcmp(state.key,previous.key);
    bool connectionChanged=!drawn||state.wifi!=previous.wifi||strcmp(state.debug.phase,previous.debug.phase);
    bool detailChanged=!drawn||state.battery!=previous.battery||state.signal!=previous.signal||memcmp(&state.debug,&previous.debug,sizeof(state.debug));
    if(!pageChanged&&!connectionChanged&&(!detailChanged||millis()-refreshCompletedAt<60000))continue;
#endif
    if(active&&samePage&&!strcmp(state.debug.phase,previous.debug.phase))continue;
    if(samePage&&state.battery==previous.battery&&state.signal==previous.signal&&!strcmp(state.label,previous.label)&&!memcmp(&state.debug,&previous.debug,sizeof(state.debug)))continue;
    previous=state;
    refreshes++;
#ifdef VOXI_BOARD_S3G
    // All physical four-color updates are full refreshes, even at low frequency.
    screen.setFullWindow();refreshes=0;screenFullRefreshes++;
#else
    // Ghosting maintenance waits until idle; never flash a full refresh in speech.
    if(!drawn||(refreshes>=60&&!active)){screen.setFullWindow();refreshes=0;screenFullRefreshes++;}else{screen.setPartialWindow(0,0,screen.width(),screen.height());screenPartialRefreshes++;}
#endif
    drawn=true;screen.firstPage();
    do{
      screen.fillScreen(GxEPD_WHITE);screen.setTextColor(GxEPD_BLACK);screen.setTextSize(2);
#ifdef VOXI_BOARD_S3G
      screen.fillRect(0,0,200,34,0xffe0);
#endif
#ifdef VOXI_BOARD_ALPHA
      alphaPage(state);
#else
      statusIcons(state);
      screen.setTextSize(1);screen.setCursor(12,41);screen.print("VOXI / AI RADIO");
      if(state.setup){
        screen.setTextSize(2);screen.setCursor(12,55);screen.print(state.name);
        screen.setTextSize(1);screen.setCursor(12,80);
        if(state.hotspot){screen.print("http://192.168.4.1/");screen.setCursor(12,94);screen.printf("KEY:%s",state.key);}
        else{screen.print("http://127.0.0.1:8788/");screen.setCursor(12,94);screen.print("Chrome / Edge: Connect USB");}
      }else{
        const auto& label=state.channelLabel;
        screen.setTextSize(3);screen.setCursor(18,53);
        if(label.disabled())screen.print("CH --");else screen.printf("CH %02d",label.number(state.channel));
        screen.setTextSize(1);screen.setCursor(18,84);
        if(label.hasBitmap)screen.drawBitmap(18,81,label.bitmap,ChannelLabel::width,ChannelLabel::height,GxEPD_BLACK);
        else if(!label.disabled()&&label.asciiName())screen.printf("%.20s",label.name);
        else screen.printf("WiFi:%s Gateway:%s",state.wifi?"OK":"--",state.gateway?"OK":"--");
      }
      screen.drawRoundRect(8,107,184,22,3,GxEPD_BLACK);
      screen.setTextSize(2);screen.setCursor(12,110);screen.print(state.debug.phase);
      screen.setTextSize(1);screen.setCursor(10,133);screen.printf("MIC:%luK TX:%luK RX:%luK",(unsigned long)(state.debug.micBytes/1024),(unsigned long)(state.debug.txBytes/1024),(unsigned long)(state.debug.rxBytes/1024));
      screen.setCursor(10,145);screen.printf("REC:%lu.%lus PEAK:%u",(unsigned long)(state.debug.micBytes/48000),(unsigned long)(state.debug.micBytes/4800%10),state.debug.peak);
      for(int i=0;i<3;i++){screen.setCursor(10,158+i*12);screen.print(state.debug.logs[i]);}
      screen.setCursor(10,190);screen.print(state.usb||state.setup?"USB settings + live debug":"Hold BOOT >0.3s to talk");

#endif
    }while(screen.nextPage());
#ifdef VOXI_BOARD_ALPHA
    renderedVolume=state.volume;
    renderedBars=state.signal;
    renderedLink=state.cellular?(state.dataReady?3:2):(state.wifi?1:0);
#endif
    screen.powerOff();refreshCompletedAt=millis();
  }
}
#endif
static int signalBars(bool connected){
  static uint32_t sampled=0;static int bars=0;
  if(!connected){bars=0;return 0;}
  if(!bars||millis()-sampled>=10000){sampled=millis();int rssi=WiFi.RSSI();
    if(!bars)bars=rssi>-55?3:rssi>-72?2:1;
    else if(bars==3&&rssi<-58)bars=2;
    else if(bars==2){if(rssi>-52)bars=3;else if(rssi<-75)bars=1;}
    else if(bars==1&&rssi>-69)bars=2;
  }return bars;
}
void displayChannel(int channel,bool online){
#if ENABLE_EPAPER
  if(screenQueue){ScreenState s;s.channel=channel;s.online=online;s.battery=batteryLevel;s.wifi=WiFi.status()==WL_CONNECTED;s.usb=HWCDC::isPlugged();s.signal=signalBars(s.wifi);enqueueScreen(s);}
#endif
}
void displayConnection(int channel,const char* label,bool wifi,bool gateway,bool usb){
#if ENABLE_EPAPER
  if(screenQueue){ScreenState s;s.channel=channel;s.battery=batteryLevel;s.signal=signalBars(wifi);s.wifi=wifi;s.gateway=gateway;s.usb=usb;s.online=!strcmp(label,"READY");strlcpy(s.label,label,sizeof(s.label));enqueueScreen(s);}
#endif
}
void displaySetup(const char* name,const char* key,bool hotspot){
#if ENABLE_EPAPER
  if(screenQueue){ScreenState s;s.battery=batteryLevel;s.wifi=WiFi.status()==WL_CONNECTED;s.signal=signalBars(s.wifi);s.setup=true;s.hotspot=hotspot;strlcpy(s.name,name,sizeof(s.name));strlcpy(s.key,key,sizeof(s.key));enqueueScreen(s);}
#endif
}
void displayDebugTick(){
#if ENABLE_EPAPER
  static uint32_t sampled=0;if(!screenQueue||millis()-sampled<1000)return;sampled=millis();
  // Setup stays open across Wi-Fi transitions; refresh live icons as well as logs.
  ScreenState s=screenBase;
  s.wifi=WiFi.status()==WL_CONNECTED;s.signal=signalBars(s.wifi);
  s.battery=batteryLevel;s.usb=HWCDC::isPlugged();
  enqueueScreen(s);
#endif
}
void boardInit(){
  Preferences volumePrefs;if(volumePrefs.begin("voxi-audio",true)){volumePercent=volumePrefs.getUChar("volume",45);volumePrefs.end();}
  analogReadResolution(12);analogSetPinAttenuation(BOARD_BAT_ADC,ADC_11db);boardStatusTick();
  i2c_master_bus_config_t b={};b.i2c_port=I2C_NUM_0;b.sda_io_num=(gpio_num_t)BOARD_I2C_SDA;b.scl_io_num=(gpio_num_t)BOARD_I2C_SCL;
  b.clk_source=I2C_CLK_SRC_DEFAULT;b.glitch_ignore_cnt=7;b.flags.enable_internal_pullup=true;
  ESP_ERROR_CHECK(i2c_new_master_bus(&b,&bus));
#ifdef VOXI_BOARD_S3G
  pinMode(17,OUTPUT);digitalWrite(17,HIGH); // battery power latch
  pinMode(42,OUTPUT);digitalWrite(42,LOW); // audio supply enable is active-low
  pinMode(46,OUTPUT);digitalWrite(46,LOW); // amplifier muted until codec clocks run
#elif defined(VOXI_BOARD_ALPHA)
  pinMode(10,INPUT_PULLUP);
  pinMode(48,INPUT_PULLUP);
  startAlphaEncoders();
  pinMode(BOARD_ALPHA_AMP_EN,OUTPUT);
  digitalWrite(BOARD_ALPHA_AMP_EN,LOW);
  pinMode(BOARD_ALPHA_MODEM_EN,OUTPUT);
  digitalWrite(BOARD_ALPHA_MODEM_EN,LOW);
  minicamModemBegin();
#else
  i2c_device_config_t e={};e.dev_addr_length=I2C_ADDR_BIT_LEN_7;e.device_address=0x20;e.scl_speed_hz=100000;
  ESP_ERROR_CHECK(i2c_master_bus_add_device(bus,&e,&expander));
  // TCA9554: P0 e-paper power, P1 audio power, P3 PA, P5 battery latch.
  // Write outputs before changing direction; preserve other pins as inputs.
  expWrite(1,0x23);expWrite(3,0xD4);delay(30); // PA initially muted
#endif
  i2s_chan_config_t c=I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0,I2S_ROLE_MASTER);
  c.dma_desc_num=6;c.dma_frame_num=240;c.auto_clear=true;
  ESP_ERROR_CHECK(i2s_new_channel(&c,&output,&input));
  i2s_std_config_t s={};s.clk_cfg=I2S_STD_CLK_DEFAULT_CONFIG(24000);
  s.slot_cfg=I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT,I2S_SLOT_MODE_STEREO);
  s.gpio_cfg.mclk=(gpio_num_t)BOARD_I2S_MCLK;s.gpio_cfg.bclk=(gpio_num_t)BOARD_I2S_BCLK;s.gpio_cfg.ws=(gpio_num_t)BOARD_I2S_WS;
  s.gpio_cfg.dout=(gpio_num_t)BOARD_I2S_DOUT;s.gpio_cfg.din=(gpio_num_t)BOARD_I2S_DIN;
  ESP_ERROR_CHECK(i2s_channel_init_std_mode(output,&s));ESP_ERROR_CHECK(i2s_channel_init_std_mode(input,&s));
  audio_codec_i2s_cfg_t data={};data.port=0;data.rx_handle=input;data.tx_handle=output;
  audio_codec_i2c_cfg_t ctrl={};ctrl.port=0;ctrl.addr=ES8311_CODEC_DEFAULT_ADDR;ctrl.bus_handle=bus;
  es8311_codec_cfg_t chip={};chip.ctrl_if=audio_codec_new_i2c_ctrl(&ctrl);chip.gpio_if=audio_codec_new_gpio();
  chip.codec_mode=ESP_CODEC_DEV_WORK_MODE_BOTH;chip.pa_pin=-1;chip.use_mclk=true;chip.hw_gain.pa_gain=6;
  esp_codec_dev_cfg_t dev={};dev.dev_type=ESP_CODEC_DEV_TYPE_IN_OUT;
  dev.codec_if=es8311_codec_new(&chip);dev.data_if=audio_codec_new_i2s_data(&data);
  codec=esp_codec_dev_new(&dev);assert(codec);
  esp_codec_dev_sample_info_t fs={};fs.sample_rate=24000;fs.channel=2;fs.bits_per_sample=16;
  ESP_ERROR_CHECK(esp_codec_dev_open(codec,&fs));
  // Use the codec DAC volume curve for +6dB versus the previous output setting.
  esp_codec_dev_vol_map_t points[]={{0,-50.0f},{100,6.0f}};
  esp_codec_dev_vol_curve_t curve={points,2};
  ESP_ERROR_CHECK(esp_codec_dev_set_vol_curve(codec,&curve));
  ESP_ERROR_CHECK(esp_codec_dev_set_out_vol(codec,100));
  ESP_ERROR_CHECK(esp_codec_dev_read_reg(codec,0x32,&codecDacRegister));
  ESP_ERROR_CHECK(esp_codec_dev_set_in_gain(codec,MICROPHONE_GAIN_DB));
  ESP_ERROR_CHECK(esp_codec_dev_set_out_mute(codec,false));
  audioFlush();
#ifdef VOXI_BOARD_S3G
  digitalWrite(46,HIGH);
#elif defined(VOXI_BOARD_ALPHA)
  digitalWrite(BOARD_ALPHA_AMP_EN,HIGH);
#else
  expWrite(1,0x2B);
#endif
#if ENABLE_EPAPER
  screenQueue=xQueueCreate(1,sizeof(ScreenState));assert(screenQueue);
#ifdef VOXI_BOARD_S3G
  xTaskCreatePinnedToCore(screenTask,"epaper",4096,nullptr,1,nullptr,0);
#else
  xTaskCreate(screenTask,"epaper",4096,nullptr,1,nullptr);
#endif
#endif
}
void audioFlush(){
  // Stop DMA and replace the whole six-descriptor queue with silence.
  if(!output)return;
  esp_err_t stopped=i2s_channel_disable(output);
  if(stopped!=ESP_OK&&stopped!=ESP_ERR_INVALID_STATE){diagnosticError("audio disable failed");return;}
  static const uint8_t silence[5760]={};size_t loaded=0;
  if(i2s_channel_preload_data(output,silence,sizeof(silence),&loaded)!=ESP_OK)diagnosticError("audio preload failed");
  esp_err_t enabled=i2s_channel_enable(output);
  if(enabled!=ESP_OK&&enabled!=ESP_ERR_INVALID_STATE)diagnosticError("audio enable failed");
}
size_t audioRead(int16_t* mono,size_t samples){
  int16_t stereo[480];samples=min(samples,(size_t)240);size_t bytes=0;
  i2s_channel_read(input,stereo,samples*4,&bytes,0);
  for(size_t i=0;i<bytes/4;i++)mono[i]=stereo[2*i+MIC_SLOT];
  return bytes/4;
}
static uint32_t outputSamples=0,outputErrors=0;static unsigned outputPeak=0;static volatile bool testPending=false;
void speakerTestRequest(){testPending=true;}
bool speakerTestPending(){return testPending;}
void speakerDiagnostics(JsonDocument& out){
#ifdef VOXI_BOARD_ALPHA
  minicamModemDiagnostics(out);
  out["encoderVolumeAB"]=volumeEncoder.read();
  out["encoderVolumeEdges"]=volumeEncoder.edges.load();
  out["encoderVolumeDetents"]=volumeEncoder.detents.load();
  out["encoderVolumeLevels"]=volumeEncoder.levels.load();
  out["encoderChannelAB"]=channelEncoder.read();
  out["encoderChannelEdges"]=channelEncoder.edges.load();
  out["encoderChannelDetents"]=channelEncoder.detents.load();
  out["encoderChannelLevels"]=channelEncoder.levels.load();
#if ENABLE_EPAPER
  static const char* links[]={"WiFi OFF","WiFi ON","4G OFF","4G ON"};
  int link=renderedLink;
  out["displayIcon"]=link<0?"pending":links[link];
  out["displayVolume"]=int(renderedVolume);
  out["displayBars"]=int(renderedBars);
  out["displayWidth"]=screen.width();
  out["displayHeight"]=screen.height();
#endif
#endif
  out["screenFullRefreshes"]=(uint32_t)screenFullRefreshes;out["screenPartialRefreshes"]=(uint32_t)screenPartialRefreshes;out["codecDacRegister"]=codecDacRegister;out["codecExtraGainDb"]=6;out["pttHoldMs"]=300;out["speakerBoostDb"]=18;out["speakerVolume"]=volumePercent;out["speakerWrittenSamples"]=outputSamples;out["speakerPeak"]=outputPeak;out["speakerWriteErrors"]=outputErrors;}
size_t audioWrite(const int16_t* mono,size_t samples){
  int16_t stereo[480];samples=min(samples,(size_t)240);
  int gainPercent=volumePercent;
#ifdef VOXI_BOARD_ALPHA
  // Scale the Alpha output to 60% of the original digital gain.
  constexpr int alphaMaxGainPercent=60;
  gainPercent=(gainPercent*alphaMaxGainPercent+50)/100;
#endif
  for(size_t i=0;i<samples;i++)stereo[2*i]=stereo[2*i+1]=speakerSample(mono[i],gainPercent);
  size_t bytes=0;esp_err_t err=i2s_channel_write(output,stereo,samples*4,&bytes,0);
  if(err!=ESP_OK&&err!=ESP_ERR_TIMEOUT){outputErrors++;diagnosticError("I2S speaker write failed");}
  size_t written=bytes/4;outputSamples+=written;
  for(size_t i=0;i<written;i++)outputPeak=max(outputPeak,(unsigned)abs((int)stereo[2*i]));
  return written;
}
void speakerTestRun(){
  testPending=false;radioDebug("SPEAKER TEST","Local test: 2 quiet tones");
  audioFlush();esp_codec_dev_set_out_mute(codec,false);esp_codec_dev_set_out_vol(codec,100);
#ifdef VOXI_BOARD_S3G
  digitalWrite(46,HIGH);
#elif defined(VOXI_BOARD_ALPHA)
  digitalWrite(BOARD_ALPHA_AMP_EN,HIGH);
#else
  expWrite(1,0x2B);
#endif
  outputPeak=0;uint32_t start=millis();size_t position=0;
  while(position<18000&&millis()-start<3000){
    int16_t block[240];size_t n=min((size_t)240,18000-position);
    for(size_t i=0;i<n;i++){
      size_t t=position+i;int frequency=t<6000?660:t<12000?0:880;
      block[i]=frequency?(int16_t)(3500*sin(2*3.141592653589793*frequency*t/24000)):0;
    }
    position+=audioWrite(block,n);delay(1);
  }
  delay(50);radioDebug(position==18000?"TEST DONE":"TEST ERROR",position==18000?"2 tones written to speaker":"Local tone write timeout");
}

bool boardPowerPressed(){return BOARD_POWER_KEY>=0 && digitalRead(BOARD_POWER_KEY)==LOW;}
bool boardTouchPttPressed(){return false;}
bool boardTouchActive(){return false;}
int boardTouchWakePin(){return -1;}
bool boardPrepareStandby(){
 standbyRequested=true;
#if ENABLE_EPAPER
 uint32_t began=millis();while(!standbyDisplayReady&&millis()-began<35000)delay(10);
 if(!standbyDisplayReady)return false;
#endif
 esp_codec_dev_set_out_mute(codec,true);esp_codec_dev_close(codec);
 i2s_channel_disable(output);i2s_channel_disable(input);
#ifdef VOXI_BOARD_S3G
 digitalWrite(46,LOW);digitalWrite(42,HIGH); // PA off, audio rail off; retain battery latch.
#elif defined(VOXI_BOARD_ALPHA)
 digitalWrite(BOARD_ALPHA_AMP_EN,LOW);
#else
 expWrite(1,0x20); // Keep battery latch only, turn off audio/PA/e-paper supplies.
#endif
 return true;
}
#endif
