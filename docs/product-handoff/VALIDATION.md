# 验证记录与适用范围

整理日期 2026-12-25。测试针对本次导入/目录迁移，不代表自研板完成电气、RF、声学、功耗或量产验证。

| 检查 | 本次结果 | 边界 |
|---|---|---|
| 导入工程完整性 | 检查脚本核对 manifest 中 82 个原件的大小和 SHA-256 | 不修改源 PCB/CAD；具体报告见 validation/ |
| BOM 与表格 | 152 位号、合并数量一致、533 条焊盘记录 | 快照派生，不是最终投料/贴装放行 |
| Markdown 交接链接 | 检查新增总览和板型入口的本地路径 | 外部链接没有批量请求 |
| 网关 | 本地 109 项通过 | mock/本地单元与集成；未新测生产 AI |
| 部署 Node 测试 | 本地 5 项通过、1 项 Windows 跳过；Linux CI 通过 | 含新目录、运行输入摘要与镜像保留 |
| Python 主机测试 | 分区 4、升级助手 5、连接器 2、对话归档 3 项通过 | 不含需要 COM 设备的脚本 |
| C++ 主机测试 | MSVC 编译并运行 13 个测试程序，全部通过 | 算法/状态机与新 include 路径，不代表硬件驱动实测 |
| Rev D 几何 | 源码重新运行，六实体有效；既有碰撞/11 个滑入位置/4 行程点无报告碰撞 | 离散位置和假设包络；FPC/线束/弹性件未完整建模 |
| STEP/STL 重导出 | 六件有效 STEP、STL 封闭/绕向一致且正体积；重建与原件包围盒/体积一致（0.001 mm / mm³ 阈值） | 不是本次实体试打或生产工艺放行 |
| 固件构建 | 六个现有环境在新路径全部编译通过，113 个维护固件文件的 Git 内容与迁移前一致 | 自研 v0.6 仍无独立目标 |
| Docker 构建/部署 | Linux GitHub CI 的镜像、部署与 TLS 验证通过；本机 daemon 未运行 | CI 隔离环境，未操作生产服务 |
| EDA ERC/DRC | 本次未重跑 | 原报告 0 飞线/0 PCB DRC 为历史证据 |
| 真实整机 | 本次未接设备 | 历史 MiniCam/Taiji 结果不能迁移到自研板 |

软件检查环境为本机 Python 3.13.6 / PlatformIO 6.1.18 / Node 22.22.0，CI 使用 Python 3.12 / PlatformIO 6.2.0。六个本地环境为 waveshare_c6、waveshare_s3g、waveshare_amoled18_v2、zhengchen_minicam_20、zhengchen_minicam_20_gpio11_ptt、taiji_knob32。构建保留原有弃用等编译警告，没有宣称零警告。

[软件检查摘要](validation/software-checks.json)记录实际测试的代码提交与环境；[Linux CI](https://github.com/castoryan-looper/Voxi/actions/runs/51757258531)的网关和资料检查已通过，记录时固件 job 仍在运行。后续提交若只更新验证文档，应区分其提交号与已测代码提交号。

原件几何报告见 [verification.json](../../mechanical/rev-d/verification.json)，本次新生成报告会单独保存于 [validation](validation/)。CAD 的 `--check` 参数只做检查不导出；重新生成 STEP/STL 请不带该参数。

## 软件原有依赖提醒

本次 `npm ci` / `npm audit` 对现有锁定的 `ws` 报告 1 个 high 等级依赖告警。没有在资料归档中更换依赖；应单独评估更新并回归连接、音频和管理路径。该记录来自包管理器，不把其结果当作已经证明生产可利用性。

## 可复查命令

```powershell
python tools/handoff/export_tables.py
python tools/handoff/check_handoff.py --report docs/product-handoff/validation/handoff-check.json
cd software/gateway
npm ci
npm test
```

主机测试按 CI 的指定文件分别运行，不对 `software/tools/test_*.py` 做全量 unittest discover：其中 `test_opus_device.py` 与 `test_uplink_device.py` 是需要真实串口参数的诊断程序，不是可自动导入的 unittest。硬件诊断本次没有执行。
