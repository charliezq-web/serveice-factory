# MinIO 部署与运维手册

## 1. 服务简介

- **功能**：高性能、兼容 Amazon S3 协议的对象存储服务，适合存储图片、视频、文档、备份文件等非结构化数据。
- **框架意义**：
    - **统一存储后端**：为 n8n 提供 S3 节点支持，用于工作流中的文件暂存、备份归档。
    - **私有云盘**：可替代公有云 S3，数据完全掌握在自己手中，无流量费用，速度极快（局域网内）。
    - **静态资源服务器**：配合 Nginx，可作为网站图片或大文件的托管源。
- **当前版本**：minio/minio:RELEASE.2023-12-20T01-00-02Z (由框架推荐决定)

## 2. 快速访问

- **容器名**: opencode-minio
- **API 端口**: 9000 (用于程序连接，如 n8n S3 节点)
- **控制台端口**: 9001 (用于浏览器管理界面)
- **宿主机地址**:
    - API: [http://localhost:9000](http://localhost:9000/)
    - 控制台: [http://localhost:9001](http://localhost:9001/)
- **默认账号**: 见 config/global.env 中的 MINIO_ACCESS_KEY (默认 minioadmin)
- **默认密码**: 见 config/global.env 中的 MINIO_SECRET_KEY (默认 minioadmin)
- **数据卷**: D:\DockerData\minio-data

## 3. 核心配置

|配置项|说明|默认值|
|:--|:--|:--|
|MINIO_API_PORT|S3 API 端口|9000|
|MINIO_CONSOLE_PORT|Web 管理控制台端口|9001|
|MINIO_ACCESS_KEY|访问密钥 (用户名)|minioadmin|
|MINIO_SECRET_KEY|秘密密钥 (密码)|minioadmin|
|数据卷|对象存储路径|D:\DockerData\minio-data|

## 4. 💡 最佳实践与技巧

- **常用命令**:  
    (以下命令在 PowerShell 或 CMD 中运行)
    
    查看容器日志:  
    docker logs -f opencode-minio
    
    进入容器内部 (使用 MinIO 客户端 mc):  
    docker exec -it opencode-minio /bin/sh
    
    在容器内配置别名 (方便操作):  
    mc alias set myminio [http://localhost:9000](http://localhost:9000/)
    
    列出所有桶 (Buckets):  
    mc ls myminio
    
    上传文件到桶:  
    mc cp C:\path\to\file.txt myminio/my-bucket/
    
- **在 n8n 中配置 S3 节点**:
    
    1. 凭证类型选择 "S3 Access Key"。
    2. Access Key: 填 MINIO_ACCESS_KEY。
    3. Secret Key: 填 MINIO_SECRET_KEY。
    4. Endpoint: 填 [http://opencode-minio:9000](http://opencode-minio:9000/) (注意是容器名，且 http)。
    5. Region: 填 us-east-1 (MinIO 默认区域，任意填通常也可)。
    6. 关闭 SSL (除非你配置了 HTTPS)。
- **创建 Bucket**:  
    推荐登录 Web 控制台 ([http://localhost:9001](http://localhost:9001/)) 可视化创建，勾选 "Object Locking" (如果需要防删除)。
    

## 5. ⚠️ 常见错误与排错 (FAQ)

### ❌ 错误 1: The AWS Access Key Id you provided does not exist...

- **原因**: 账号或密码错误。
- **解决**:
    1. 确认 global.env 中的密钥是否正确。
    2. 如果是旧容器，修改密码后需要重建容器才能生效（MinIO 不支持热更密码，除非用复杂策略）。
    3. 确保 n8n 中没有多余的空格。

### ❌ 错误 2: Connection refused (连接 9000 端口)

- **原因**: n8n 尝试连接 localhost 而不是容器名。
- **解决**: 在 Docker 网络内部（如 n8n 容器内），必须使用 [http://opencode-minio:9000，不能用](http://opencode-minio:9000%EF%BC%8C%E4%B8%8D%E8%83%BD%E7%94%A8/) localhost。

### ❌ 错误 3: Certificate Error (SSL 错误)

- **原因**: 客户端强制要求 HTTPS，但 MinIO 默认是 HTTP。
- **解决**:
    1. 在 n8n S3 节点中取消勾选 "SSL/TLS" 或 "Secure"。
    2. 或者在代码/SDK 中设置 `use_ssl=False`。

### ❌ 错误 4: 磁盘空间不足

- **原因**: 存储了大量大文件。
- **解决**:
    1. 登录控制台查看各 Bucket 用量。
    2. 清理无用文件或扩容 D:\DockerData\minio-data 所在磁盘。
    3. 配置生命周期规则 (Lifecycle Rules) 自动删除过期文件。

## 6. 变更记录

- 2026-02-28: 重构为 BaseDeployer 架构。
- 2026-02-28: 补充 n8n S3 节点配置指南。
