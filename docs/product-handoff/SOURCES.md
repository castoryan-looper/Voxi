# 来源、完整性与缺失资料

本次软件从 GitHub `castoryan-looper/Voxi` 的 main 提交 `87419cd59bc60e7d085f262bc1d9ba14357e261d` 接续；目录迁移前的代码可按该提交回看。

工程输入来自用户提供的 `Voxi-PCB-AI交接资料包.zip`、原会话的 `outputs/Voxi_Talk_27_RevD`、认可的 2.7 寸正面比例及后续配色图。输入包中的“给下一位 AI”文字按历史说明保存，没有触发本次未请求的 PCB 修改、下单、部署或升级。

## 文件范围

- PCB 原生工程：保留入口及全部关联文件；原有 `native-source-sha256.json`、NOT-FOR-FAB 与历史检查回执保留原样。
- PCB 审核：保留 v06/v07 报告和快照，用于复核原结论；审核报告引用的全部中间文件并不都在原始 ZIP 中。
- 机械：Rev D 完整六件 STEP/STL、总装、源码依赖、器件参考、试孔件和原始几何报告；没有更改几何。
- 屏幕：用户提供 YRD0270BBS800F7 PDF 原件；模块两张原图按内容重命名，未更改图像。
- 设计：认可正面和四张配色图；Rev B PDF 归档且标注已替代。
- 对话：未重复上传原始聊天和本机工具日志。仓库已有的脱敏[软件对话](../conversations/README.md)仍保留。

[HANDOFF-MANIFEST.json](../../HANDOFF-MANIFEST.json)列出引入文件的原始相对来源、用途、字节数和 SHA-256。工程输入设置为不自动转换换行，以便换电脑核验。

```powershell
python tools/handoff/export_tables.py
python tools/handoff/check_handoff.py
```

导出的 BOM 和网络表来自已保存快照，不是通过网络重新查询的库存或采购资料，不带制造放行含义。对源工程做修改后应建立新版本与新清单，不覆盖冻结版本再沿用旧的校验值。

## 本次仍缺少

最终编码器/旋钮/电芯/线束/天线完整料号，整机电气和机械实测，确认对应新板的固件，自研板联调日志，最终 Gerber/CPL/钢网包、2D 加工公差图、防护等级、CNC/注塑工艺化结构及工厂签核。本次没有从概念图补猜这些数据。
