#pragma once
#include "runtime_config.h"
#include <WiFi.h>
#if defined(VOXI_BOARD_MINICAM) || defined(VOXI_BOARD_ALPHA)
#include "minicam_modem.h"
const char* radioIdleDisplayPhase();
#endif
inline bool radioUsesCellular(){
#if defined(VOXI_BOARD_MINICAM) || defined(VOXI_BOARD_ALPHA)
 return radioConfig.networkMode=="cellular";
#else
 return false;
#endif
}
inline bool radioNetworkConnected(){
#if defined(VOXI_BOARD_MINICAM) || defined(VOXI_BOARD_ALPHA)
 if(radioUsesCellular())return minicamModemReady();
#endif
 return WiFi.status()==WL_CONNECTED;
}
