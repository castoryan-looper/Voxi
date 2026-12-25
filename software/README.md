# 软件 · 按硬件选择入口

维护固件统一在 [firmware](firmware/)，各板型通过 PlatformIO environment 和板型宏独立构建；[boards](boards/)目录负责按硬件导航，不复制共用源码。[软件完整交接](../docs/product-handoff/SOFTWARE.md)。

| 硬件 | 软件入口 | PlatformIO environment |
|---|---|---|
| 自研 voxi-dev v0.6 + 2.7 寸 | [custom-v0.6](boards/custom-v0.6/README.md) | **未建立，待适配** |
| 微雪 C6 1.54 墨水屏 | [waveshare-c6](boards/waveshare-c6/README.md) | waveshare_c6 |
| 微雪 S3G 1.54 四彩屏 | [waveshare-s3g](boards/waveshare-s3g/README.md) | waveshare_s3g |
| 微雪 S3 AMOLED 1.8 V2 | [waveshare-amoled18-v2](boards/waveshare-amoled18-v2/README.md) | waveshare_amoled18_v2 |
| 正辰 MiniCam 2.0 / ML307 | [zhengchen-minicam-20](boards/zhengchen-minicam-20/README.md) | zhengchen_minicam_20 |
| MiniCam GPIO11 改装 | [zhengchen-minicam-20-gpio11](boards/zhengchen-minicam-20-gpio11/README.md) | zhengchen_minicam_20_gpio11_ptt |
| Taiji Knob32 圆屏 | [taiji-knob32](boards/taiji-knob32/README.md) | taiji_knob32 |

## 通用模块

| 目录 | 作用 |
|---|---|
| [firmware/](firmware/) | 维护固件，含源码、头文件、板级驱动和分区配置 |
| [gateway/](gateway/) | Node.js 22+ 语音网关、管理/用户页面、Opus 和软件测试 |
| [deploy/](deploy/) | 服务器部署、TLS、自动更新、后端关联、运行诊断 |
| [tools/](tools/) | USB 诊断、固件构建钩子、主机侧回归与对话归档工具 |
| [legacy/firmware-s3-external/](legacy/firmware-s3-external/) | 旧 S3 外接音频原型，不能直接接入当前统一 Opus 网关 |

构建使用 Python 3.10–3.13，CI 固定 Python 3.12 / PlatformIO 6.2.0。系统默认 Python 3.14 不被当前 pioarduino 平台接受，需在支持的 Python 虚拟环境安装 PlatformIO。每个环境共用源码但使用各自屏幕/音频/Flash 配置。

```powershell
pio run --project-dir software/firmware -e waveshare_c6
```

网关在 `software/gateway` 执行 `npm ci`、`npm test`、`npm start`。完整部署、设置与板型原文档仍位于根 [docs](../docs/handoffs/LATEST.md)。历史对话中的旧路径按[目录迁移表](../docs/product-handoff/LAYOUT-MIGRATION.md)换算。
