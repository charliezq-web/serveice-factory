# PostgreSQL 部署与运维手册

## 1. 服务简介

- **功能**：全球最流行的开源关系型数据库，支持复杂查询、事务处理和高并发。
- **框架意义**：
    - **核心基石**：作为 n8n、Dify 等应用的状态存储后端，替代不稳定的 SQLite。
    - **数据隔离**：框架支持为每个应用自动创建独立数据库（如 n8n_db），实现数据物理隔离。
    - **版本管理**：部署脚本包含版本兼容性检查，防止因升级导致的数据损坏。
- **当前版本**：postgres:16.1-alpine (由 global.env 或框架推荐决定)

## 2. 快速访问

- **容器名**: opencode-postgres-global
- **内部端口**: 5432
- **宿主机端口**: 由 POSTGRES_PORT 决定 (默认 5432)
- **默认用户**: postgres
- **默认密码**: 见 config/global.env 中的 POSTGRES_PASSWORD
- **连接地址**: opencode-postgres-global:5432 (容器内) 或 localhost:5432 (宿主机)

## 3. 核心配置

|配置项|说明|默认值|
|:--|:--|:--|
|POSTGRES_USER|超级管理员用户名|postgres|
|POSTGRES_PASSWORD|超级管理员密码|(需在 env 中设置)|
|POSTGRES_DB|初始化时创建的默认库|opencode_db|
|DB_NAME|应用专用库名 (自动创建)|n8n_db|
|数据卷|持久化路径|D:\DockerData\postgres-global|

## 4. 💡 最佳实践与技巧

- **常用命令**:  
    (以下命令在 PowerShell 或 CMD 中运行)
    
    进入容器命令行:  
    docker exec -it opencode-postgres-global psql -U postgres
    
    查看现有数据库列表:  
    \l
    
    切换到特定库 (如 n8n_db):  
    \c n8n_db
    
    查看表:  
    \dt
    
    退出:  
    \q
    
- **备份命令**:  
    docker exec opencode-postgres-global pg_dump -U postgres n8n_db > backup.sql
    
- **还原命令**:  
    cat backup.sql | docker exec -i opencode-postgres-global psql -U postgres -d n8n_db  
    (Windows CMD 用户请使用 type backup.sql | docker exec ... )
    
- **性能优化**: 生产环境建议调整 shared_buffers 和 work_mem，可通过挂载自定义 postgresql.conf 实现。
    

## 5. ⚠️ 常见错误与排错 (FAQ)

### ❌ 错误 1: password authentication failed for user "postgres"

- **原因**: 密码不匹配。可能是 global.env 修改了，但容器用了旧的数据卷。
- **解决**:
    1. 确认 global.env 中的密码。
    2. 如果是新部署，删除旧容器重试。
    3. 如果是旧数据，需进入容器修改密码：ALTER USER postgres WITH PASSWORD '新密码';

### ❌ 错误 2: database "n8n_db" does not exist

- **原因**: 应用启动时，该库尚未创建。
- **解决**: 框架已自动化此过程。确保先运行 python opencode.py deploy postgres，再启动 n8n。若仍报错，手动进入容器创建：CREATE DATABASE n8n_db;

### ❌ 错误 3: data directory "/var/lib/postgresql/data" has invalid permissions

- **原因**: Windows 下挂载卷权限问题。
- **解决**: 确保 D:\DockerData\postgres-global 文件夹存在且当前用户有读写权限。尝试删除该文件夹内容后重新部署（注意备份数据）。

### ❌ 错误 4: 版本不兼容 (Version Mismatch)

- **原因**: 用旧版本镜像启动了新版本的数据文件，或反之。
- **解决**: 框架会在部署前检查。若强制升级，需参考 PostgreSQL 官方升级文档使用 pg_upgrade。

## 6. 变更记录

- 2026-02-28: 重构为 BaseDeployer 架构，增加自动建库逻辑。
- 2026-02-28: 完善 FAQ 与备份命令。