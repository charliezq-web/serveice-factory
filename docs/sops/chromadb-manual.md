# ChromaDB 部署与运维手册

## 1. 服务简介

- **功能**：轻量级、开源的向量数据库，专为 AI 嵌入（Embeddings）设计，支持快速相似度搜索。
- **框架意义**：
    - **RAG 核心**：是 Open WebUI 和 n8n 实现“知识库”功能的大脑。它将文档转化为向量存储，让 AI 能“记住”并检索你的私有文件。
    - **解耦存储**：将向量数据从应用逻辑中剥离，独立存储，便于扩展和备份。
    - **零配置互联**：自动加入框架网络，应用启动时自动发现并连接。
- **当前版本**：chromadb/chroma:0.5.20 (由框架推荐决定)

## 2. 快速访问

- **容器名**: opencode-chromadb
- **内部端口**: 8000
- **宿主机端口**: 由 CHROMA_PORT 决定 (默认 8000)
- **API 地址**: [http://localhost:8000](http://localhost:8000/) (宿主机) 或 [http://opencode-chromadb:8000](http://opencode-chromadb:8000/) (容器内)
- **数据卷**: D:\DockerData\chromadb

## 3. 核心配置

|配置项|说明|默认值|
|:--|:--|:--|
|CHROMA_PORT|服务端口|8000|
|CHROMA_DATA_PATH|数据持久化路径|D:\DockerData\chromadb|
|认证|默认无认证 (内网安全)|无|
|网络|加入 opencode-network|自动|

## 4. 💡 最佳实践与技巧

- **常用命令**:  
    (以下命令在 PowerShell 或 CMD 中运行)
    
    查看容器日志 (排查启动问题):  
    docker logs -f opencode-chromadb
    
    进入容器内部 (调试用):  
    docker exec -it opencode-chromadb bash
    
    测试 API 连通性 (返回 JSON 表示正常):  
    curl [http://localhost:8000/api/v1](http://localhost:8000/api/v1)
    
    查看数据目录大小:  
    du -sh /chroma/chroma (需在容器内运行)
    
- **备份策略**:  
    ChromaDB 的数据直接存储在挂载卷中。  
    备份方法：直接复制 D:\DockerData\chromadb 文件夹到安全位置即可。  
    还原方法：停止容器，覆盖该文件夹，重启容器。
    
- **性能调优**:  
    对于海量数据（百万级向量），建议调整 Docker 资源限制（增加内存），或在启动参数中配置 HNSW 索引参数（需修改启动命令，当前为默认配置）。
    

## 5. ⚠️ 常见错误与排错 (FAQ)

### ❌ 错误 1: Connection refused (连接被拒绝)

- **原因**: 容器未启动，或应用配置的 URL 错误。
- **解决**:
    1. 确认容器状态：docker ps | findstr chromadb
    2. 确认应用（如 n8n/OpenWebUI）中配置的 URL 是 [http://opencode-chromadb:8000](http://opencode-chromadb:8000/) (容器间通信) 而不是 localhost。
    3. 检查是否在同一网络：docker network inspect opencode-network。

### ❌ 错误 2: Permission denied (权限拒绝)

- **原因**: Windows 挂载卷权限问题，导致 Chroma 无法写入数据文件。
- **解决**:
    1. 确保 D:\DockerData\chromadb 文件夹存在。
    2. 尝试以管理员身份运行 Docker Desktop 或终端。
    3. 删除该文件夹内容（先备份），让容器重新初始化。

### ❌ 错误 3: 向量维度不匹配 (Dimension Mismatch)

- **原因**: 存入的向量维度（如 384 维）与查询时的模型维度（如 768 维）不一致。
- **解决**:
    1. 检查 Open WebUI 或 n8n 中使用的 Embedding 模型是否一致。
    2. 如果更换了模型，需要清空 ChromaDB 中的数据（Collection），重新上传文档。

### ❌ 错误 4: 内存溢出 (OOM)

- **原因**: 加载超大文件或过多数据导致内存不足。
- **解决**:
    1. 在 Docker Desktop 设置中增加容器内存限制。
    2. 分批次上传文档，避免一次性处理 GB 级文件。

## 6. 变更记录

- 2026-02-28: 重构为 BaseDeployer 架构。
- 2026-02-28: 完善 RAG 相关排错指南。
