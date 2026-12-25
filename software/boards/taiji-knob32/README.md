# Taiji Knob32 1.8 圆屏

双 MCU / USB 方向需核对，旋钮切频道、触摸 PTT、PDM 录音与 3.5 mm 输出；不同于金属对讲终端结构。

| 项目 | 对应位置 |
|---|---|
| 构建环境 | `taiji_knob32` |
| 板型选择 | `VOXI_BOARD_TAIJI` |
| 共用代码 | [firmware/src](../../firmware/src/) |
| 板级引脚 | [board_profile.h](../../firmware/include/board_profile.h) |
| 构建配置 | [platformio.ini](../../firmware/platformio.ini) |
| 原有说明与证据 | [TAIJI-KNOB32.md](../../../docs/TAIJI-KNOB32.md) |

从仓库根目录编译：

```powershell
pio run --project-dir software/firmware -e taiji_knob32
```

11-21 记录中屏幕、触摸、旋钮、录音上传和回复播放状态已实测；真实耳机听感仍待确认。 本次资料迁移的实际检查见[验证记录](../../../docs/product-handoff/VALIDATION.md)，不构成对用户手中设备的本次烧录验收。

本目录是硬件对应的软件索引；实现统一放在 `software/firmware`，没有复制成多套源码。接回真机前核对板型/批次、供电、Flash、分区、USB/串口及已保存配置。旧版命令中的 `firmware-c6` 已迁到 `software/firmware`。

[返回软件总览](../../README.md)
