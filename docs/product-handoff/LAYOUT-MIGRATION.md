# 目录迁移与兼容

2026-12-25 按用户要求将软件、自研硬件、机械结构和设计素材分开。代码从同一软件基线迁移，没有复制出多套板型固件。

| 旧路径 | 新路径 | 说明 |
|---|---|---|
| firmware-c6/ | software/firmware/ | 六个环境共用固件，文件名不再误导为仅 C6 |
| firmware/ | software/legacy/firmware-s3-external/ | 旧外接音频原型 |
| gateway/ | software/gateway/ | 网关、网页、协议与测试 |
| deploy/ | software/deploy/ | 实际部署实现与服务模板 |
| tools/ | software/tools/ | 既有软件测试、设备诊断、构建钩子 |
| 新增 | software/boards/ | 每个现成板型及自研板的独立说明入口 |
| 新增 | hardware/ | PCB、BOM、接口、器件资料 |
| 新增 | mechanical/ | 当前 Rev D 拆件及源码 |
| 新增 | design/ | 外观素材和旧交底归档 |
| 新增 | tools/handoff/ | 跨专业资料导出/完整性工具 |

## 已更新的依赖

Dockerfile 的网关 COPY、Compose 的 Caddy 挂载、CI 工作目录/编译命令、部署脚本的仓库根计算、运行输入摘要、服务模板、Git hook、测试夹具和当前软件文档的路径已对应新布局。固件与软件工具同属 software，PlatformIO 的 `../tools/` 和网页嵌入工具的 `../gateway` 相对关系继续成立。

根 `deploy/deploy.sh` 保留转发到新实现，使已经安装并调用 `/etc/voxi/repo/deploy/deploy.sh` 的旧 systemd 服务仍能找到入口。新安装的服务模板直接使用 `software/deploy/deploy.sh`。旧服务脚本拉取目录迁移后也可经更新后的 Git hook 进入新脚本；无需本次操作生产服务器。

Dockerfile 和 Compose 继续从仓库根目录使用。硬件、机械、设计和文档已从 Docker 构建上下文排除，运行输入摘要也不将其当成云端软件变化。首次目录迁移本身涉及运行文件路径，会改变摘要，不能承诺首次更新不重建服务。

历史交接和对话保留原路径、原提交和当时测试数量；阅读时按本页换算。外部 Pocket Cloud 仓库自己的 `deploy/docker.sh` 没有迁移，不应机械替换它的路径。
