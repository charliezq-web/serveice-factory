# n8n 部署与运维手册

## 1. 服务简介

- **功能**：强大的工作流自动化平台，支持通过可视化界面连接数百种应用（如 Google Sheets, Slack, GitHub, AI 模型等），实现任务自动化。
- **框架意义**：
    - **自动化核心**：作为 OpenCode Factory 的“大脑”，负责编排复杂的 AI 任务、数据处理流程和定时任务。
    - **智能集成**：框架自动为其配置 PostgreSQL（持久化）、ChromaDB（知识库）、MinIO（文件存储）、Redis（队列），实现开箱即用。
    - **AI 赋能**：内置 LangChain 节点，可无缝调用本地 Ollama 和 Open WebUI，构建私有 AI Agent。
- **当前版本**：n8n/n8n:latest (由框架推荐决定)

## 2. 快速访问

- **容器名**: opencode-n8n
- **访问地址**: [http://localhost:5678](http://localhost:5678/)
- **默认账号**: admin
- **默认密码**: 见 config/global.env 中的 N8N_PASSWORD (默认 admin)
- **数据卷**: D:\DockerData\n8n

## 3. 核心配置 (自动注入)

框架在启动时会自动读取 `state.json` 并注入以下环境变量，**无需手动修改 docker-compose**：

|配置项|说明|来源|
|:--|:--|:--|
|DB_TYPE|数据库类型 (postgresdb)|自动检测 PG|
|DB_POSTGRESDB_HOST|数据库主机 (opencode-postgres-global)|自动检测 PG|
|DB_POSTGRESDB_DATABASE|专用库名 (n8n_db)|自动创建|
|N8N_VECTOR_STORE_PROVIDER|向量库提供者 (chroma)|自动检测 Chroma|
|S3_ENDPOINT|对象存储地址 ([http://opencode-minio:9000](http://opencode-minio:9000/))|自动检测 MinIO|
|OLLAMA_HOST|AI 模型地址|固定指向宿主机 Ollama|
|N8N_QUEUE_MODE|队列模式 (redis)|自动检测 Redis|

## 4. 💡 最佳实践与技巧

- **常用命令**:  
    (以下命令在 PowerShell 或 CMD 中运行)
    
    查看实时日志 (调试工作流报错):  
    docker logs -f opencode-n8n
    
    进入容器内部 (安装自定义 npm 包):  
    docker exec -it opencode-n8n bash
    
    在容器内安装社区节点 (示例):  
    npm install n8n-nodes-starter  
    (然后重启容器)
    
- **导入工作流**:  
    框架支持一键导入 `.json` 工作流文件。将导出的 json 文件放在项目目录，在 n8n 界面点击右上角 "Import from File" 即可。
    
- **配置本地 AI 模型**:
    
    1. 在 n8n 中创建 "Ollama Chat Model" 节点。
    2. Base URL 填: `http://host.docker.internal:11434` (框架已预设 host.docker.internal)。
    3. Model Name 填: `qwen2.5:7b` (或其他你拉取的模型)。
- **使用知识库 (RAG)**:
    
    1. 确保 ChromaDB 已启动且 n8n 已关联。
    2. 使用 "Vector Store Tool" 节点，Provider 选 "Chroma"，URL 填 `http://opencode-chromadb:8000`。
    3. 配合 "Embeddings" 节点 (选 Ollama Embedding)，即可实现文档问答。

## 5. ⚠️ 常见错误与排错 (FAQ)

### ❌ 错误 1: Error: connect ECONNREFUSED ... (连接数据库失败)

- **原因**: PostgreSQL 未启动，或自动建库失败。
- **解决**:
    1. 确认 `opencode-postgres-global` 容器运行正常。
    2. 检查 n8n 日志，看是否有 "database 'n8n_db' does not exist"。若有，手动运行 `python opencode.py deploy postgres` 触发建库逻辑。
    3. 确认 n8n 和 PG 在同一网络。

### ❌ 错误 2: Workflow 执行超时或卡住

- **原因**: 内存不足或队列堵塞。
- **解决**:
    1. 检查 Redis 是否正常运行。
    2. 在 n8n 设置中增加 `EXECUTIONS_DATA_PRUNE=true` 和 `EXECUTIONS_DATA_MAX_AGE=168` (自动清理旧执行记录)。
    3. 增加 Docker 容器内存限制。

### ❌ 错误 3: 无法连接 Ollama

- **原因**: 容器内无法解析 `host.docker.internal`。
- **解决**:
    1. 框架已在启动命令中加入 `--add-host host.docker.internal:host-gateway`。
    2. 若仍失败，尝试在 Ollama 节点 URL 中使用宿主机的真实局域网 IP (如 `http://192.168.1.x:11434`)。
    3. 确保 Ollama 服务允许跨域 (`OLLAMA_ORIGINS=*`)。

### ❌ 错误 4: 自定义节点安装失败

- **原因**: 容器重启后 `/node_modules` 被重置 (如果未正确挂载)。
- **解决**:  
    框架默认挂载了 `/home/node/.n8n`，但自定义节点通常安装在容器内部。  
    建议构建自定义 Docker 镜像，或在启动脚本中添加 `npm install` 步骤。临时方案：每次重启后手动进入容器安装。

## 6. 变更记录

- 2026-02-28: 实现全自动依赖注入 (PG, Chroma, MinIO, Redis)。
- 2026-02-28: 增加 Ollama 自动关联配置。
- 2026-02-28: 完善 RAG 配置指南。
