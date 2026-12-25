# Voxi · AI 对讲终端

Voxi Talk 将频道选择和 PTT 作为 AI、真人及混合语音通信的统一入口。本仓库汇总软件、自研硬件、PCB、结构打印件与外观设计资料。

**交接入口：[完整交接总览](docs/product-handoff/README.md)** · [按硬件找固件](software/README.md) · [当前待办](docs/product-handoff/OPEN-ITEMS.md)

当前软件已支持多种现成开发板；自研 **voxi-dev PCB v0.6** 与 **2.7 寸 Rev D 结构**仍处工程验证阶段，尚未完成专用固件适配或制造放行。资料整理日期 2026-12-25。

## 按专业找资料

| 目录 | 内容 | 先读 |
|---|---|---|
| [software/](software/README.md) | 共用固件、按板型入口、网关、后台、部署和软件测试 | [软件交接](docs/product-handoff/SOFTWARE.md) |
| [hardware/](hardware/README.md) | 自研 PCB 原生工程、原理图、BOM、接口和器件资料 | [硬件](docs/product-handoff/HARDWARE.md)、[PCB](docs/product-handoff/PCB.md) |
| [mechanical/](mechanical/README.md) | Rev D 六件 STEP/STL、总装、参数源码和打印装配 | [结构交接](docs/product-handoff/MECHANICAL.md) |
| [design/](design/README.md) | 认可的 2.7 寸正面、配色与旧版交底归档 | [产品与设计基线](docs/product-handoff/PRODUCT-DESIGN.md) |
| [docs/](docs/product-handoff/README.md) | 跨专业交接、既有软件说明、历史验证记录 | [验收状态](docs/product-handoff/VALIDATION.md) |
| [tools/handoff/](tools/handoff/) | BOM/网络表导出与交接完整性检查 | [来源](docs/product-handoff/SOURCES.md) |

根目录 Dockerfile / Compose 为仓库构建入口；`.github` / `.githooks` 为自动化；`deploy/deploy.sh` 仅保留旧服务器服务调用的兼容转发，实际部署在 `software/deploy/`。[目录迁移表](docs/product-handoff/LAYOUT-MIGRATION.md)解释旧路径与新路径的对应关系。

## 按硬件找软件

| 硬件 | 独立入口 | 编译环境 | 状态 |
|---|---|---|---|
| 自研 voxi-dev v0.6 + 2.7 寸 BBS | [custom-v0.6](software/boards/custom-v0.6/README.md) | 尚未建立 | 待 BSP、屏幕、电源和整机联调 |
| Waveshare ESP32-C6 ePaper 1.54 | [waveshare-c6](software/boards/waveshare-c6/README.md) | waveshare_c6 | 已有维护源码 |
| Waveshare ESP32-S3 ePaper 1.54G | [waveshare-s3g](software/boards/waveshare-s3g/README.md) | waveshare_s3g | 已有维护源码 |
| Waveshare S3 AMOLED 1.8 V2 | [waveshare-amoled18-v2](software/boards/waveshare-amoled18-v2/README.md) | waveshare_amoled18_v2 | 已有维护源码 |
| 正辰 MiniCam 2.0 ML307 | [zhengchen-minicam-20](software/boards/zhengchen-minicam-20/README.md) | zhengchen_minicam_20 | 已有 4G/音频实机历史记录 |
| MiniCam GPIO11 改装版 | [zhengchen-minicam-20-gpio11](software/boards/zhengchen-minicam-20-gpio11/README.md) | zhengchen_minicam_20_gpio11_ptt | 只适用于已完成电气改装的板 |
| Taiji Knob32 1.8 圆屏 | [taiji-knob32](software/boards/taiji-knob32/README.md) | taiji_knob32 | 已有屏幕/旋钮/录音历史记录 |

## 快速使用

本地模拟网关（Node.js 22+）：

```powershell
cd software/gateway
npm ci
npm test
Copy-Item .env.example .env
# 配置本机 DEVICE_TOKEN，保持 MODE=mock
npm start
```

固件使用支持的 Python 3.10–3.13 与 PlatformIO，编译目标从对应板型入口选择：

```powershell
pio run --project-dir software/firmware -e zhengchen_minicam_20
```

打印验证从 [六件 STL](mechanical/rev-d/STL_print/)开始，单位 mm；装配顺序见[原始说明](mechanical/rev-d/RevD_打印与装配说明.md)。设备配置、账号/令牌、私钥和 Flash 备份留在各自环境，不进入仓库。

## 软件专题与历史

- [网关/后台与 Pocket Cloud](docs/VOXI-AGENT.md)、[账户](docs/USER-ACCOUNTS.md)、[设备登记](docs/DEVICE-ENROLLMENT.md)、[Web 配置](docs/WEB-SETUP.md)。
- [设备协议](docs/PROTOCOL.md)、[Opus 上行](docs/MINICAM-UPLINK-OPUS.md)、[MiniCam 4G](docs/MINICAM-4G.md)、[联网待机](docs/MINICAM-STANDBY.md)。
- [部署说明](docs/TENCENT-CLOUD.md)、[自动更新与空间管理](docs/SERVER-SPACE.md)。
- [历史软件交接](docs/handoffs/LATEST.md)、[脱敏对话](docs/conversations/README.md)、[OTA 撤回决定](docs/OTA-WITHDRAWN.md)。

本次检查与未完成项见[验证记录](docs/product-handoff/VALIDATION.md)。原报告的零 DRC、软件测试通过和几何无碰撞分别属于不同验证范围，不能替代整机、续航或量产验收。
