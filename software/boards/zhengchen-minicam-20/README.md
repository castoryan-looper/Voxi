# 正辰 MiniCam 2.0 / ML307R

现成 S3 + ML307R + ES8388 + ST7789 组合。它的编解码、电源、串口、屏幕不同于自研 ES8311 + 2.7 寸板。

| 项目 | 对应位置 |
|---|---|
| 构建环境 | `zhengchen_minicam_20` |
| 板型选择 | `VOXI_BOARD_MINICAM` |
| 共用代码 | [firmware/src](../../firmware/src/) |
| 板级引脚 | [board_profile.h](../../firmware/include/board_profile.h) |
| 构建配置 | [platformio.ini](../../firmware/platformio.ini) |
| 原有说明与证据 | [zhengchen-minicam-2.0.md](../../../docs/zhengchen-minicam-2.0.md)、[MINICAM-4G.md](../../../docs/MINICAM-4G.md)、[MINICAM-STANDBY.md](../../../docs/MINICAM-STANDBY.md)、[CONNECTED-STANDBY-VALIDATION.md](../../../docs/CONNECTED-STANDBY-VALIDATION.md) |

从仓库根目录编译：

```powershell
pio run --project-dir software/firmware -e zhengchen_minicam_20
```

已有 4G、显示、音频、压缩上行与联网待机的历史实机证据；长语音连续性、耗电和最新生产版本仍须按原记录验收。 本次资料迁移的实际检查见[验证记录](../../../docs/product-handoff/VALIDATION.md)，不构成对用户手中设备的本次烧录验收。

本目录是硬件对应的软件索引；实现统一放在 `software/firmware`，没有复制成多套源码。接回真机前核对板型/批次、供电、Flash、分区、USB/串口及已保存配置。旧版命令中的 `firmware-c6` 已迁到 `software/firmware`。

[返回软件总览](../../README.md)
