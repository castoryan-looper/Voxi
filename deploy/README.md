# 部署兼容入口

软件部署实现已迁移到 [software/deploy](../software/deploy/)。此处只保留旧版服务器 systemd 单元调用的 deploy.sh 转发入口，避免更新源码后已安装的定时更新服务失效。新安装和人工运维请使用新路径；没有在本次整理中操作服务器。
