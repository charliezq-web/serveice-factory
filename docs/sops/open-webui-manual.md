# Open WebUI 部署与运维手册

## 1. 服务简介

- **功能**：功能丰富的本地 LLM 交互界面，支持多模型管理、RAG 知识库、语音对话、代码解释器等，体验媲美 ChatGPT。
- **框架意义**：
    - **AI 交互门户**：为用户提供统一的聊天入口，屏蔽底层模型（Ollama）的复杂性。
    - **知识库中枢**：自动连接 ChromaDB，让用户能上传 PDF/TXT 文档，实现“私有数据问答”（RAG）。
    - **模型管理**：可视化的模型拉取、删除、参数调整界面，降低 Ollama 使用门槛。
- **当前版本**：ghcr.io/open-webui/open-webui:main (由框架推荐决定)

## 2. 快速访问

- **容器名**: opencode-open-webui
- **访问地址**: [http://localhost:3000](http://localhost:3000/)
- **初始账号**: 首次访问时注册的第一个账号即为管理员。
- **数据卷**: D:\DockerData\open-webui-data
- **依赖服务**:
    - Ollama (宿主机运行)
    - ChromaDB (可选，用于知识库)

## 3. 核心配置 (自动注入)

框架在启动时会自动配置以下关键环境变量：

|配置项|说明|值/来源|
|:--|:--|:--|
|OLLAMA_BASE_URL|Ollama 服务地址|[http://host.docker.internal:11434](http://host.docker.internal:11434/)|
|CHROMA_DB_HOST|向量库主机|opencode-chromadb (若检测到)|
|CHROMA_DB_PORT|向量库端口|8000|
|RAG_VECTOR_DB|向量库类型|chroma|
|WEBUI_AUTH|是否启用登录认证|True|
|ENABLE_RAG_WEB_SEARCH|是否启用网络搜索|True|

## 4. 💡 最佳实践与技巧

- **常用命令**:  
    (以下命令在 PowerShell 或 CMD 中运行)
    
    查看实时日志 (排查模型加载失败):  
    docker logs -f opencode-open-webui
    
    进入容器内部 (调试用):  
    docker exec -it opencode-open-webui bash
    
    重置管理员密码 (极端情况):  
    需进入容器操作数据库，建议直接删除 `D:\DockerData\open-webui-data` 重建 (会丢失聊天记录)。
    
- **首次配置指南**:
    
    1. 访问 [http://localhost:3000，注册管理员账号。](http://localhost:3000%EF%BC%8C%E6%B3%A8%E5%86%8C%E7%AE%A1%E7%90%86%E5%91%98%E8%B4%A6%E5%8F%B7%E3%80%82/)
    2. 点击左下角 **Settings (齿轮)** -> **Models**。
    3. 点击 **Add Model**，选择 **Ollama**，它会自动列出你本地已下载的模型（如 `qwen2.5:7b`）。
    4. 选中模型，即可开始聊天。
- **配置知识库 (RAG)**:
    
    1. 确保 ChromaDB 已启动且本服务已关联。
    2. 进入 **Settings** -> **Documents** (或 RAG)。
    3. **Embedding Model**: 选择 **Ollama**，然后在下拉框选 `nomic-embed-text` (需先在 Ollama 拉取该模型: `ollama pull nomic-embed-text`)。
    4. 保存后，进入 **Documents** 面板，上传 PDF/TXT 文件。
    5. 上传完成后，在聊天界面选择该文档集合，即可基于文档提问。
- **模型推荐**:
    
    - **通用对话**: `qwen2.5:7b`, `llama3.1:8b`
    - **代码生成**: `qwen2.5-coder:7b`, `deepseek-coder:6.7b`
    - **嵌入模型 (RAG 必备)**: `nomic-embed-text`, `mxbai-embed-large`

## 5. ⚠️ 常见错误与排错 (FAQ)

### ❌ 错误 1: "No models found" 或 Ollama 连接失败

- **原因**: 容器无法连接到宿主机的 Ollama 服务。
- **解决**:
    1. 确认宿主机 Ollama 正在运行 (`ollama list`)。
    2. 检查 Ollama 是否允许跨域：设置环境变量 `OLLAMA_ORIGINS=*` 并重启 Ollama 服务。
    3. 确认框架启动时添加了 `--add-host host.docker.internal:host-gateway`。
    4. 在 Open WebUI 设置中，手动将 Ollama URL 改为 `http://host.docker.internal:11434` 并保存。

### ❌ 错误 2: RAG 上传文件失败 或 "Embedding model not found"

- **原因**: 未配置嵌入模型，或 ChromaDB 未连接。
- **解决**:
    1. 确保 `opencode-chromadb` 容器正在运行。
    2. 在 Open WebUI 设置中，明确选择 **Embedding Model** 为 `ollama/nomic-embed-text`。
    3. 确保你已经在 Ollama 中拉取了该模型：`ollama pull nomic-embed-text`。

### ❌ 错误 3: 启动时报错 "OSError: sentence-transformers/auto is not a local folder..."

- **原因**: 旧版本配置遗留问题，试图自动下载无效模型。
- **解决**:  
    框架已修复此问题，不再设置 `RAG_EMBEDDING_MODEL=auto`。  
    若仍报错，请删除容器重建：`docker rm -f opencode-open-webui`，然后重新运行部署脚本。

### ❌ 错误 4: 聊天响应极慢

- **原因**: 模型过大，显存不足导致 swapping 到内存；或 RAG 检索耗时。
- **解决**:
    1. 换用更小的模型（如 7b 以下）。
    2. 在 Ollama 中限制上下文长度 (`num_ctx`)。
    3. 检查 Docker 资源限制，确保分配了足够的内存和 GPU。

## 6. 变更记录

- 2026-02-28: 修复 Embedding 模型加载崩溃问题。
- 2026-02-28: 实现 ChromaDB 自动关联。
- 2026-02-28: 完善 RAG 配置与排错指南。
