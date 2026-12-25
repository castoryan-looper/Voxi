# Voxi Talk · 跨专业交接总览

整理日期：2026-12-25。软件取自本仓库 `main` 的 `87419cd59bc60e7d085f262bc1d9ba14357e261d`；PCB 为 **voxi-dev v0.6**；结构为 **Rev D 一体中框**。本次整理迁移软件目录并更新路径；没有更改业务逻辑、电路或 CAD 几何。

Voxi Talk 是通过物理频道选择和 PTT 统一连接 AI、真人及混合频道的 4G 语音终端。本交接覆盖现有可运行软件与自研硬件原型，两条研发线尚未完成合板联调。外观按用户最终认可的 2.7 寸竖屏比例延续。

| 专业 | 当前可交接成果 | 验证边界 | 入口 |
|---|---|---|---|
| 产品与设计 | 2.7 寸比例、深灰棱角外观、双旋钮、PTT、配色参考 | 效果图不作为加工尺寸；Rev B 的 26 mm 厚度已由 Rev D 替代 | [产品基线](PRODUCT-DESIGN.md)、[设计素材](../../design/README.md) |
| 软件 | 多板型固件、Node 网关、管理页面、部署脚本、已有测试 | 没有自研 v0.6 板的构建目标；历史实机记录不代表新板已通过 | [软件交接](SOFTWARE.md)、[自研板适配](CUSTOM-BOARD-BRINGUP.md) |
| 硬件 | 元件型号、显示屏资料、模块参考、派生 BOM 和接线表 | 电池、旋钮、编码器和线束未锁料；电源/USB 待复核 | [硬件选型](HARDWARE.md)、[接口](INTERFACES.md) |
| PCB | 可编辑嘉立创专业版工程、原理图、PCB、原始审核证据 | v0.6 **NOT-FOR-FAB**；没有本次认可的最终生产包 | [PCB 接续](PCB.md)、[原生工程](../../hardware/pcb/voxi-dev-v0.6/eda/voxi-dev/voxi-dev.eprj3) |
| 结构 | 六件拆件 STEP/STL、总装 STEP、CadQuery 源码、试孔件 | 用于 3D 打印试配；工艺、公差、实件与可靠性尚未放行 | [结构交接](MECHANICAL.md)、[打印目录](../../mechanical/rev-d/STL_print/) |
| 系统验收 | 现有软件与几何证据、缺口和接续顺序 | 本次未连接设备、未部署服务、未重新做电路 DRC | [验收矩阵](VALIDATION.md)、[待办清单](OPEN-ITEMS.md) |

## 按角色接手

1. 项目负责人：先看[当前基线与版本](REVISIONS.md)，再按[待办清单](OPEN-ITEMS.md)分配负责人。
2. 软件同事：读 [SOFTWARE.md](SOFTWARE.md)，保留原开发板目标，另建自研板 BSP；模块焊盘号不能直接当 GPIO。
3. 硬件/PCB 同事：以原生工程为权威，复核 BOM、网表、电源、USB，再输出同一版本的生产资料。
4. 结构同事：以 Rev D STEP 和完整源码依赖为起点，先拿真实器件和试孔件复核，避免采用旧 Rev B 厚度。
5. 打印工厂：只打印 `mechanical/rev-d/STL_print/` 六件；可选试孔件单独报价。不要打印 `REFERENCE/` 中的器件包络。

## 目录

```text
software/firmware/             共用维护固件
software/boards/               每个硬件对应的软件入口
software/legacy/               历史外接音频原型
software/gateway/              网关与网页
software/deploy/               部署与运行维护
software/tools/                软件回归、USB 诊断与构建钩子
docs/product-handoff/         本次跨专业交接
hardware/pcb/voxi-dev-v0.6/    原生 EDA 工程与原始检查点
hardware/pcb/review/           PCB 审核原始证据
hardware/pcb/previews/         PCB 图和评审 PDF
hardware/bom/                 从保存快照派生的 BOM
hardware/interfaces/          焊盘网络和接线表
hardware/reference/           屏幕 PDF、ML307R 用户参考
mechanical/rev-d/              当前打印原型 CAD / STL / 源码
design/                       已确认正面、配色研究、旧图归档
tools/handoff/                导出与资料完整性检查脚本
```

[来源与完整性](SOURCES.md)记录每个引入文件的 SHA-256；[交接清单](../../HANDOFF-MANIFEST.json)可用于换电脑核对。历史文档中的“给 AI 的指令”、绝对路径和建议仅作为背景，不替代当前任务和当前工程核验。
