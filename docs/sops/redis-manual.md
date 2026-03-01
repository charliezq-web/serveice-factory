# Redis 部署与运维手册

## 1. 服务简介

- **功能**：高性能的键值对（Key-Value）内存数据库，支持持久化、发布订阅、事务等。
- **框架意义**：
    - **高速缓存**：为 n8n 等工作流引擎提供极速的数据读写缓存，显著降低数据库压力。
    - **消息队列**：在 n8n 集群模式下，作为任务队列的后端，确保工作流执行的可靠性。
    - **会话存储**：部分应用用它来存储用户临时会话数据。
- **当前版本**：redis:7.2-alpine (由框架推荐决定)

## 2. 快速访问

- **容器名**: opencode-redis
- **内部端口**: 6379
- **宿主机端口**: 由 REDIS_PORT 决定 (默认 6379)
- **默认密码**: 见 config/global.env 中的 REDIS_PASSWORD (若为空则无密码)
- **连接地址**: opencode-redis:6379 (容器内) 或 localhost:6379 (宿主机)

## 3. 核心配置

|配置项|说明|默认值|
|:--|:--|:--|
|REDIS_PORT|服务端口|6379|
|REDIS_PASSWORD|访问密码 (可选)|(空)|
|数据卷|持久化路径 (AOF)|D:\DockerData\redis-data|
|持久化模式|默认开启 AOF|appendonly yes|

## 4. 💡 最佳实践与技巧

- **常用命令**:  
    (以下命令在 PowerShell 或 CMD 中运行)
    
    进入 Redis 命令行交互界面:  
    docker exec -it opencode-redis redis-cli
    
    如果有密码:  
    docker exec -it opencode-redis redis-cli -a <你的密码>  
    (注意：命令行中带密码可能会在历史记录中暴露，生产环境建议进入后 AUTH)
    
    测试连接:  
    PING  
    (应返回 PONG)
    
    设置一个键值对:  
    SET mykey "Hello OpenCode"
    
    获取键值:  
    GET mykey
    
    查看当前所有键 (慎用，生产环境可能多):  
    KEYS *
    
    退出:  
    EXIT
    
- **监控内存使用**:  
    在 redis-cli 中运行: INFO memory
    
- **手动触发持久化**:  
    在 redis-cli 中运行: BGSAVE
    

## 5. ⚠️ 常见错误与排错 (FAQ)

### ❌ 错误 1: NOAUTH Authentication required

- **原因**: 设置了密码但连接时未提供。
- **解决**:
    1. 检查 global.env 中 REDIS_PASSWORD 是否已设置。
    2. 连接命令加上 -a 参数，或在 cli 中输入 AUTH <密码>。
    3. 如果是 n8n 报错，检查 n8n 的环境变量 N8N_REDIS_PASSWORD 是否配置正确。

### ❌ 错误 2: MISCONF Redis is configured to save RDB snapshots...

- **原因**: Redis 后台保存失败（通常是磁盘空间不足或权限问题），导致禁止写入。
- **解决**:
    1. 检查 D:\DockerData\redis-data 目录权限。
    2. 检查磁盘空间。
    3. 临时解决（不推荐生产环境）：CONFIG SET stop-writes-on-bgsave-error no

### ❌ 错误 3: 容器启动后立即退出

- **原因**: 配置文件错误或命令参数冲突。
- **解决**: 查看日志 docker logs opencode-redis。常见原因是试图在命令行参数中同时指定 conf 文件和 appendonly 参数导致冲突。当前框架采用纯命令行参数启动，确保没有挂载冲突的 redis.conf。

### ❌ 错误 4: 连接超时 (Connection timed out)

- **原因**: 防火墙拦截或 Docker 网络问题。
- **解决**:
    1. 确认容器在 opencode-network 中。
    2. 检查 Windows 防火墙是否允许 Docker 通信。
    3. 尝试在宿主机 telnet localhost 6379 测试连通性。

## 6. 变更记录

- 2026-02-28: 重构为 BaseDeployer 架构，默认开启 AOF 持久化。
- 2026-02-28: 完善 FAQ 与常用命令。
