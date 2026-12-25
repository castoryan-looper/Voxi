# Voxi-dev v0.7 收尾前：独立电源逻辑审核

日期：2026-11-16。范围：读取 `design/v06-final-native-snapshot.json` 的真实器件/焊盘网络，结合缓存原厂手册核对电源 IC；**未修改任何原生工程**。PCB 几何回路/REGN/PMID 布局由主审核单独处理，本报告不重复判定其通过。

方法参考 KiCad Happy `references/deep-review.md` 的 per-IC/相互作用审核。输入是嘉立创原生 JSON，不是 KiCad analyzer；没有声称运行 KiCad ERC 或通过该 skill 的证据 gate。本报告引用与计算属于人工交叉核对，证据状态 **partial**，不等于整机放行。

## 结论

本次限定的电源**引脚角色、标称设定值**审核没有确认到新增的必然烧板/必然不起机接错。不能由此得出电源已合格：电流/热设计、真实电芯规格和高频回路仍是打板审核缺口。无需仅凭这些逻辑核对推翻主电源芯片选型；也不应该为得到“审核通过”改掉现有正常连接。

## 已核实的连接与数值

### U5/U6 TPS630702RNMR

真实网络：1=MAIN_PSM/RADIO_PSM，2=MCU_EN/MODEM_REG_PG，3=VAUX，4/10=GND，5=FB，6=GND，7/8 对应合并焊盘输出，9=L2，11=L1，12/13 对应合并焊盘 SYS_RAW，14=SYS_ON，15=GND。厂家资料第3页明确 FB2 不用时 “Leave the pin open or connect to GND if not used.”；因此 FB2 接地不是错误。VSEL 接地、PS/SYNC 经100k拉 SYS_RAW 为省电模式合法。VAUX各100nF不带外部负载。

- R40=470k、R41=150k：0.8 × (1 + 470/150) = **3.306667 V**。
- R43=374k、R44=100k：0.8 × (1 + 374/100) = **3.792 V**。
- L3/L4=XFL4020-152MEC，1.5µH，属于手册第18页 Table5 推荐系列（表中 Isat4.6A/DCR14.4mΩ）。不能把 3.6A 输入/开关限流当 3.6A 输出能力。
- C52/53/54、C62/63/64 各3×22µF标称输出电容，另有10µF等；输入各2×22µF标称。第4页要求 VOUT有效15–470µF、第19页明确考虑直流偏压降容。**本次未取得这些 Samsung 电容的实测/厂商 DC-bias 曲线，不标记有效容量通过。**
- U5 PG直连 MCU_EN，有R1 10k上拉及C1 1µF；U6 PG有R46 100k拉3V3。未见把开漏输出悬空又当驱动的逻辑错误。

来源：`projects/voxi-pcb/references/datasheets/tps63070.txt`，原文件标题TPS63070系列覆盖TPS630702，PDF第3、4、5、7、18、19页。

### U4 BQ25606RGER

焊盘：1/24=CHG_5V，23=PMID，22=REGN，21=BTST，19/20=SW，17/18/25=GND，15/16=SYS_RAW，13/14=BAT_PACK，12=VSET，11=NTC，10=ICHG，9=CE，8=ILIM，7=PG，6=GND（OTG禁用），5=STAT，3/4=USB D+/D−。外设存在：C43 47nF BTST→SW、C42 4.7µF REGN→GND、C41 10µF PMID→GND、L2 1µH SW→SYS、BAT10µF及SYS22µF群。

- R30=1.37k：KICHG典型677 AΩ /1370Ω = **0.494161 A**。不是3A充电配置；该值仍须满足具体电芯限制。
- R34=100k：VSET>50k模式，手册第10页电压典型 **4.208V，范围4.187–4.229V**。必须用匹配4.2V制式电芯并确认其容许电压，而不是仅以“软包”作为电气型号。
- R31=910Ω：未知适配器的典型输入限制478/910=**0.525275A**。
- **确认的重要边界：R31并非全部输入场景的0.5A上限。** 手册第18页：“If an adapter is detected as DCP, the input current limit is set at 2.4 A.” 第19页Table9-2亦列 DCP2.4A/SDP500mA/unknown由ILIM确定。因此CHG_5V/LM66200/USB回路应按实际DCP最高输入与容差审计，不能按0.5A选导线/热预算。
- CE由R9 100k下拉，主控掉电默认允许充电；属于需明确的产品行为，不是缺省安全关断。Ntc断开应停充但不替代保护电池。

温度网络R32=9.53k、R33=330k是既有 **Vishay NTCLE100E3103GB0**方案，不是TI103AT-2典型网络。原项目 `design/ntc-threshold-review.json` 给出标称冷停2.694°C/热停41.453°C，初步角点0.879–4.466°C和39.569–42.926°C；本次确认板上电阻型号匹配，并未独立重算所有温差容差。**不要误改成手册103AT示例5.23k/30.9k。** 仍需实际外接NTC采购、与电池贴合及绝缘、滞回、实际电芯窗确认。

来源：`projects/voxi-pcb/references/datasheets/bq25606.txt` PDF第6、7、10、11、18、19、22页；`projects/voxi-pcb/docs/requirements-v0.3.md`。

### U10 LTC2954ITS8-1 + U11 TLV3011AIDBVR

- LTC: VIN=SYS_RAW、PB来自J5旋钮按压、ONT100nF、PDT2.2µF、EN=SYS_ON并经R60 100k拉SYS_RAW、INT=VOL_SW_N经10k拉3V3、KILL与MCU及比较器开漏共享并经R61 10k拉3V3。采用 **-1高有效EN** 型号匹配DC/DC EN。手册第6页规定外部上拉适用，KILL启动有512ms空白期；上拉3V3会在主电源起来后自保持，不必依赖固件先完成启动。
- TLV: pin3(IN+)=UV_SENSE，pin4(IN−)=REF，pin5(REF)=REF，pin1(OUT)=PWR_KILL，pin6电源SYS_RAW，pin2GND；开漏适合与MCU共享。R63=158k、R64=100k给 **1.242×2.58=3.20436V** 标称SYS欠压阈值。它监测SYS_RAW，不是直接测BAT；USB插入时不能当电池电压门限，电池独立保护仍需存在。
- 按键时间：ONT额外0.1µF×6.4s/µF=0.64s（还加内部消抖）；PDT额外2.2µF×6.4=14.08s（还加内部定时）。若期望常见3s硬关机，当前约14s额外时间并不符合；这是人机目标待核对，不是烧板问题，未擅自改值。
- J5按压同时承担电源键/音量按压通知的设计事实，应与最终面板需求和固件保持一致。

来源：`projects/voxi-pcb/references/datasheets/ltc2954.txt` PDF第6页；`tlv3011.txt` Pin Functions（手册第3页）及参考电压规格。

## 打板前须关闭、但不能伪称已证实故障的项目

1. **电源共同峰值预算和电池包选型**：ML307真实模块峰值/占空比、电池内阻/保护限流、线束接插件额定值尚未形成一份可追踪预算。
   - 仅为筛选，假设3.792V modem2A、效率90%、SYS=3.20436V，U6输入=2.629750A，损耗0.842667W。
   - 再假设3V3主控0.5A、音频0.7W并均按90%，SYS总输入约3.45A，还不含其它负载。**这些是场景，不是测出的ML307实际负载。**
2. **热设计**：用TPS手册63°C/W仅作场景筛选，上述0.842667W约53.1°C温升；真实密闭外壳、相邻U5/充电IC、铜层/过孔不同，不能引用此数当实测结温。需要按板级功耗与目标环境建立预算，并留上电限流测试。
3. **DC-bias降容及启动瞬态**：确认4层实际去耦回路、两路DC/DC有效容量、TPS约1A启动限流情况下是否有重负载过早开启。MODEM_EN有100k下拉有利于延迟上电，但固件策略待定义。
4. **实际电池与NTC**：完整型号、尺寸膨胀、电压容差、充电倍率、放电脉冲电流、保护板和绝缘安装未落实；空白占位电池不能作为BOM完结。
5. **母线与地回流**：由主审核根据真实铜线、孔数、回路和版图决定；本报告不把0DRC当载流/散热合格。

## 可复算证据

运行：`python3 projects/voxi-dev/analysis/helpers/check_power_v07.py`

输出：`analysis/power-v07-evidence.txt`，直接核对真实BOM后计算；未写原生EDA。该报告仅完成限定电源逻辑审核，不能代替所有IC审核、全板ERC/DRC、制造文件/装配检查或真实上电验证。
