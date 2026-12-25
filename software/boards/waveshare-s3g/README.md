# Waveshare ESP32-S3-ePaper-1.54G

四彩电子纸现成开发板，8 MB Flash / PSRAM 配置见 PlatformIO；不是自研 2.7 寸黑白屏。

| 项目 | 对应位置 |
|---|---|
| 构建环境 | `waveshare_s3g` |
| 板型选择 | `VOXI_BOARD_S3G` |
| 共用代码 | [firmware/src](../../firmware/src/) |
| 板级引脚 | [board_profile.h](../../firmware/include/board_profile.h) |
| 构建配置 | [platformio.ini](../../firmware/platformio.ini) |
| 原有说明与证据 | [WAVESHARE-S3G.md](../../../docs/WAVESHARE-S3G.md) |

从仓库根目录编译：

```powershell
pio run --project-dir software/firmware -e waveshare_s3g
```

维护源码和既有构建记录；新一轮硬件联调按原文档边界接续。 本次资料迁移的实际检查见[验证记录](../../../docs/product-handoff/VALIDATION.md)，不构成对用户手中设备的本次烧录验收。

本目录是硬件对应的软件索引；实现统一放在 `software/firmware`，没有复制成多套源码。接回真机前核对板型/批次、供电、Flash、分区、USB/串口及已保存配置。旧版命令中的 `firmware-c6` 已迁到 `software/firmware`。

[返回软件总览](../../README.md)
