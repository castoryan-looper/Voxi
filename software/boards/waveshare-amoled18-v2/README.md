# Waveshare ESP32-S3-Touch-AMOLED-1.8 V2

AMOLED / 触摸，CO5300 / CST820；不能与同尺寸其他硬件版本混刷。

| 项目 | 对应位置 |
|---|---|
| 构建环境 | `waveshare_amoled18_v2` |
| 板型选择 | `VOXI_BOARD_AMOLED` |
| 共用代码 | [firmware/src](../../firmware/src/) |
| 板级引脚 | [board_profile.h](../../firmware/include/board_profile.h) |
| 构建配置 | [platformio.ini](../../firmware/platformio.ini) |
| 原有说明与证据 | [WAVESHARE-AMOLED18-V2.md](../../../docs/WAVESHARE-AMOLED18-V2.md) |

从仓库根目录编译：

```powershell
pio run --project-dir software/firmware -e waveshare_amoled18_v2
```

维护源码；显示、触摸和音频的既有记录见板型说明。 本次资料迁移的实际检查见[验证记录](../../../docs/product-handoff/VALIDATION.md)，不构成对用户手中设备的本次烧录验收。

本目录是硬件对应的软件索引；实现统一放在 `software/firmware`，没有复制成多套源码。接回真机前核对板型/批次、供电、Flash、分区、USB/串口及已保存配置。旧版命令中的 `firmware-c6` 已迁到 `software/firmware`。

[返回软件总览](../../README.md)
