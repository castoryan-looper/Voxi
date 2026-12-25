# 软件交接

基线来自本仓库 `main` 的 `87419cd59bc60e7d085f262bc1d9ba14357e261d`。本次迁移目录、更新引用与补文档，保持原有业务实现。当前代码已支持多个现成开发板，**尚无自研 voxi-dev v0.6 + 2.7 寸裸屏的独立构建目标**。

## 软件位置与板型

| 内容 | 入口 | 说明 |
|---|---|---|
| 所有维护板型 | [板型索引](../../software/README.md) | 每个硬件有独立入口和编译环境，共用源码避免多份漂移 |
| 共用固件 | [software/firmware](../../software/firmware/) | Arduino / PlatformIO；原 firmware-c6，名字不再局限 C6 |
| 板级引脚 | [board_profile.h](../../software/firmware/include/board_profile.h) | 当前已支持板型的 GPIO 定义，不适用于新 PCB |
| 板级音频 | [board_audio.cpp](../../software/firmware/src/board_audio.cpp)、[MiniCam](../../software/firmware/src/board_minicam.cpp)、[Taiji](../../software/firmware/src/board_taiji.cpp) | 不同编解码、麦克风与功放实现 |
| 主流程 | [main.cpp](../../software/firmware/src/main.cpp) | PTT、频道、上传、回复、缓存与重连 |
| 4G | [minicam_modem.cpp](../../software/firmware/src/minicam_modem.cpp)、[cellular_socket.cpp](../../software/firmware/src/cellular_socket.cpp) | 已有 MiniCam ML307 路径；自研电源与 UART 须适配 |
| 网关 | [software/gateway](../../software/gateway/) | Node.js 22+；WebSocket、Opus、mock / OpenAI / Pocket |
| 后台与用户页面 | [admin.mjs](../../software/gateway/admin.mjs)、[user-app.mjs](../../software/gateway/user-app.mjs)、[user-capabilities.mjs](../../software/gateway/user-capabilities.mjs) | 管理、账户、频道、连接与任务展示 |
| 运维与测试 | [software/deploy](../../software/deploy/)、[software/tools](../../software/tools/) | Compose、TLS、更新、诊断及回归；根 deploy.sh 仅旧服务兼容入口 |
| 历史外接音频原型 | [software/legacy/firmware-s3-external](../../software/legacy/firmware-s3-external/) | 非当前统一 Opus 固件入口 |

## 架构和依赖

```mermaid
flowchart LR
  IO[PTT / 编码器 / 电子纸] <--> FW[ESP32 固件]
  FW <--> NET[Wi-Fi 或 ML307 4G]
  NET <-->|WSS / 控制与音频| GW[Voxi 网关]
  GW <--> RT[Realtime 后端]
  GW <--> PC[Pocket Cloud]
  PC <--> AG[语音 / Agent / 任务 / 能力]
  WEB[管理页 / 用户页] <--> GW
```

Pocket Cloud 实现在独立仓库 [codex-pocket-cloud](https://github.com/castoryan-looper/codex-pocket-cloud)，本仓库保留适配器、管理代理和部署关联脚本，不假装已经包含完整 Pocket 后端。跨仓接口和历史版本见[既有 11-11 软件交接](../handoffs/2026-11-11.md)。本次没有核验另一个仓库的当前 HEAD 或生产运行版本。

## 当前协议与功能边界

设备通过 `/radio` 连接，物理 `ptt_down` 开始、`ptt_up` 提交，控制为 JSON，音频为 binary。回复下行统一 Opus 24 kHz/单声道/20 ms；通常 16 kbps，网关可配置 8/12/16 kbps。部分板型/Pocket 路径协商批量下行；S3 的部分现成板型已支持压缩上行，C6 仍有 PCM 上行路径。细节按[设备协议](../PROTOCOL.md)和[上行 Opus](../MINICAM-UPLINK-OPUS.md)，不能把旧 README 的 PCM 描述当作全部板型现状。

当前固件频道目录容量为 16，实际可用频道受后端配置、路由和板型 UI 影响；历史文档常用 CH0–CH3。产品要求的真人/混合多人频道、最终动态列表交互不能仅凭已存在的 AI 频道选择认定全部完成。顶部旋钮按压确认、侧面无段落音量、电源 LTC2954、PTT 锁换台均须在自研板目标上逐项验收。

MiniCam 具备联网关屏待机的代码及历史实机记录；其他板型存在不同策略。将该行为迁移到本产品时需同时核对供电、唤醒、电池功耗与网络保持。原多天续航目标没有实测证明。

OTA 曾被用户撤回，见[原决定](../OTA-WITHDRAWN.md)。不恢复实验分支，不把双槽或旧文件存在解释为功能已上线。服务器自动更新与设备固件升级是两件事。

## 本地启动与构建

从仓库根目录运行：

```powershell
cd software/gateway
npm ci
npm test
Copy-Item .env.example .env
# 在本机 .env 中配置 DEVICE_TOKEN；默认 MODE=mock
npm start
```

固件统一在 `software/firmware` 构建，按[板型入口](../../software/README.md)选择 `-e`；例如：

```powershell
pio run --project-dir software/firmware -e zhengchen_minicam_20
```

这只是编译；烧录必须再确认实际板型、Flash、分区、配置备份与端口。没有提供可直接刷自研板 v0.6 的已验证二进制。

配置使用示例 `.env` 和设备 NVS/USB 配置，实际令牌、账号登录、私钥和设备 Flash 备份不纳入交接仓库。证书信任和已有部署按[云端说明](../TENCENT-CLOUD.md)、[Web 配置](../WEB-SETUP.md)接续。

## 软件验证

既有 GitHub CI 包括网关、部署、主机侧算法测试和六个固件目标；已同步新路径。本次运行结果单列于[验证记录](VALIDATION.md)。历史“已部署”“已烧录”记录只在其日期和板型范围内成立，本次没有操作生产服务或真实设备。
