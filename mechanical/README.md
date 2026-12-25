# Voxi Talk 结构资料

当前使用 [Rev D 一体中框](../docs/product-handoff/MECHANICAL.md)，机身 **82 × 53.5 × 31.5 mm**。六件拆件模型适用于本轮 3D 打印试配。

- [六件 STL](rev-d/STL_print/)
- [六件 STEP](rev-d/STEP_parts/)
- [总装 STEP](rev-d/Voxi_Talk_27_RevD_Assembly.step)
- [参数化 CadQuery 源码](rev-d/SOURCE/)
- [原始打印与装配说明](rev-d/RevD_打印与装配说明.md)
- [可选试孔/试配件](rev-d/OPTIONAL_FIT_GAUGES/)

单位 mm，STL 按 100% 切片。`REFERENCE/` 仅器件包络，不作为打印任务；采购旋钮未建模。源码依赖 Rev B / Rev C 的基础函数，须保留 SOURCE 内三个 Python 文件和 JSON；入口仅 `voxi27_revd.py`。

## 重新生成

历史建模环境为 Python 3.13。安装 [requirements.txt](requirements.txt) 后，从仓库根目录运行：

```powershell
py -3.13 -m venv .venv-cad
.\.venv-cad\Scripts\python.exe -m pip install -r mechanical/requirements.txt
.\.venv-cad\Scripts\python.exe mechanical/rev-d/SOURCE/voxi27_revd.py build/mechanical-revd
```

输出在 `build/`，不会覆盖交接原件。STEP 总装包含六个壳体零件，不是全物料真实尺寸装配。源码为参数化建模方式，不包含商业 CAD 软件的特征树文件。新工艺、实物公差、柔性件和线束需要结构工程师继续细化。
