# Waveshare ESP32-C6-ePaper-1.54

板载 ES8311 和电子纸，BOOT 对讲，外接编码器。现有文档使用 GPIO16/17 作为旋钮示例；以板级源码和实物版本为准。

| 项目 | 对应位置 |
|---|---|
| 构建环境 | `waveshare_c6` |
| 板型选择 | `default C6` |
| 共用代码 | [firmware/src](../../firmware/src/) |
| 板级引脚 | [board_profile.h](../../firmware/include/board_profile.h) |
| 构建配置 | [platformio.ini](../../firmware/platformio.ini) |
| 原有说明与证据 | [WAVESHARE-C6.md](../../../docs/WAVESHARE-C6.md) |

从仓库根目录编译：

```powershell
pio run --project-dir software/firmware -e waveshare_c6
```

维护源码；历史记录中实机验证范围较其他板型有限，不能假定已做本次上板测试。 本次资料迁移的实际检查见[验证记录](../../../docs/product-handoff/VALIDATION.md)，不构成对用户手中设备的本次烧录验收。

本目录是硬件对应的软件索引；实现统一放在 `software/firmware`，没有复制成多套源码。接回真机前核对板型/批次、供电、Flash、分区、USB/串口及已保存配置。旧版命令中的 `firmware-c6` 已迁到 `software/firmware`。

[返回软件总览](../../README.md)
