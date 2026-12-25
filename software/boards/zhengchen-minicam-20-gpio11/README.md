# MiniCam GPIO11 PTT 改装版

只适用于主开关已从电源控制电气隔离、并按原记录完成 GPIO11 PTT 改装的实物。普通 MiniCam 选标准目标。

| 项目 | 对应位置 |
|---|---|
| 构建环境 | `zhengchen_minicam_20_gpio11_ptt` |
| 板型选择 | `VOXI_BOARD_MINICAM + VOXI_MINICAM_GPIO11_PTT` |
| 共用代码 | [firmware/src](../../firmware/src/) |
| 板级引脚 | [board_profile.h](../../firmware/include/board_profile.h) |
| 构建配置 | [platformio.ini](../../firmware/platformio.ini) |
| 原有说明与证据 | [zhengchen-minicam-2.0.md](../../../docs/zhengchen-minicam-2.0.md)、[MINICAM-4G.md](../../../docs/MINICAM-4G.md) |

从仓库根目录编译：

```powershell
pio run --project-dir software/firmware -e zhengchen_minicam_20_gpio11_ptt
```

独立维护构建环境；不能仅因外观相同而选择此目标。 本次资料迁移的实际检查见[验证记录](../../../docs/product-handoff/VALIDATION.md)，不构成对用户手中设备的本次烧录验收。

本目录是硬件对应的软件索引；实现统一放在 `software/firmware`，没有复制成多套源码。接回真机前核对板型/批次、供电、Flash、分区、USB/串口及已保存配置。旧版命令中的 `firmware-c6` 已迁到 `software/firmware`。

[返回软件总览](../../README.md)
