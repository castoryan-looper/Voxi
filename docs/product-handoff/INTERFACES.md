# 接口、线束与软件信号

以下网络来自 PCB v0.6 的保存快照，接线前须用原理图、PCB 焊盘 1 标记和实物连接器核对。不用壳体视角猜左右，也不把 MCU 模块焊盘号当 ESP32 GPIO。

| 接口 | 连接器/对象 | 逻辑触点 |
|---|---|---|
| J4 | SM05B-SRSS-TB(LF)(SN)，频道编码器 | 1 CH_A；2 CH_B；3 GND；4 CH_SW_N；5 GND |
| J5 | 同上，音量/电源编码器 | 1 VOL_A；2 VOL_B；3 GND；4 PWR_PB_N；5 GND |
| J6 | SM02B-SRSS-TB(LF)(SN)，外置 PTT 开关 | 1 PTT_N；2 GND |
| J2 | 同上，喇叭 | 1 SPK_P；2 SPK_N；不能把 SPK_N 随意接地 |
| JB1 | 三针电池接口 | 1 BAT_PACK；2 GND；3 BAT_NTC |
| JML1 | 六针外置模组 | 1 未连；2 GND；3 MODEM_TXD；4 MODEM_RXD；5 未连；6 MODEM_BAT |
| J3 | 24pin 裸屏 FPC | 完整脚位见 CSV 与屏幕 PDF，含高压驱动网络，非通用 SPI 成品屏接口 |
| JDC1 | 历史触点输入 | 1 POGO_5V；2 GND；3 未连；电路保留状态待决 |

J4/J5 的 6、7 是接地固定焊盘，不是额外两根编码器信号线；J2/J6 同号或辅助固定焊盘也应与封装核对。JML1 的 TX/RX 网络名不证明线束两端已经交叉正确，需按模块原图确认。

J5 的按压首先进入 LTC2954 的 PWR_PB_N，MCU 收到的是 VOL_SW_N 等关联信号，不是把按压线直接接到任意 MCU GPIO。历史需求曾出现“另有电源键”，CAD 保留过可选位置；当前六件结构及电路采用旋钮按压供电控制，若恢复独立按键须明确并联/独立逻辑和装配方案。

## 可下载表格

- [外部接口完整焊盘表](../../hardware/interfaces/connectors-v0.6.csv)
- [全部 PCB 焊盘网络](../../hardware/interfaces/pcb-pad-net-map-v0.6.csv)
- [U1 模块焊盘到网络](../../hardware/interfaces/mcu-module-pad-net-v0.6.csv)
- [自研板 BSP 映射工作表](../../hardware/interfaces/custom-board-bsp-worksheet.csv)：GPIO/极性/上拉尚待确认的列留空，不能作为烧录配置。

上述是从冻结快照派生的资料，不包含线束线长、线径、端子压接、应力释放或完整调试串口规范。实际排线/端子需锁料后补图。
