# 自研 Voxi-dev v0.6 · 2.7 寸 BBS

**状态：尚未适配，没有可直接烧录的专用固件。** 此目录是接续入口，不是一个已实现的 PlatformIO 环境。

- [PCB / 原理图 / BOM](../../../hardware/README.md)
- [结构 Rev D](../../../mechanical/README.md)
- [器件型号](../../../docs/product-handoff/HARDWARE.md)
- [MCU 模块焊盘网络](../../../hardware/interfaces/mcu-module-pad-net-v0.6.csv)
- [BSP 映射工作表](../../../hardware/interfaces/custom-board-bsp-worksheet.csv)
- [自研板逐步接入任务书](../../../docs/product-handoff/CUSTOM-BOARD-BRINGUP.md)

目标组合是 ESP32-S3-WROOM-1U-N16R8、ES8311、ICS-40720、NS4150B、ML307R Tiny CORE、2.7 寸裸屏、双编码器与 LTC2954 电源控制。不要把 MiniCam / S3G / AMOLED 的现有固件直接视为兼容。

接手时在共用 `software/firmware` 中增设独立 environment、板型宏和 BSP，再把本页更新为真实构建入口。不得用占位 GPIO 或假屏幕驱动凑出可编译版本作为交付。
