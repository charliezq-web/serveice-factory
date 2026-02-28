# Ollama (本地宿主机) 运维手册

## 1. 服务简介

- **功能**：轻量级、易用的本地大语言模型（LLM）运行时，支持一键拉取和运行 Llama3, Qwen2.5, Mistral 等开源模型。
- **框架意义**：
    - **AI 算力核心**：为 Open WebUI 提供聊天模型，为 n8n 提供 Agent 推理能力，为 RAG 提供嵌入向量生成能力。
    - **数据隐私**：所有模型推理均在本地完成，数据不出境，完全私有化。
    - **统一接口**：提供标准的 OpenAI 兼容 API，让框架内的所有应用能以统一方式调用 AI。
- **部署方式**：**宿主机原生运行** (非 Docker 容器)，以便直接调用 GPU 驱动。
- **当前版本**：通过官方脚本自动更新到 Latest。

## 2. 快速访问与状态

- **服务地址**: [http://localhost:11434](http://localhost:11434/)
- **API 端点**: [http://localhost:11434/api](http://localhost:11434/api)
- **模型存储路径**:
    - Windows: `E:\Models` (由环境变量 `OLLAMA_MODELS` 指定，见 global.env)
    - 默认: `~/.ollama/models`
- **配置文件**:
    - Windows (System Environment Variables): 系统环境变量设置界面
    - Linux/Mac: `/etc/systemd/system/ollama.service` 或 `~/.bashrc`

## 3. 核心配置 (宿主机环境变量)

为了让框架内的 Docker 容器能访问 Ollama，必须正确配置以下环境变量：

|变量名|说明|推荐值 (Windows)|
|:--|:--|:--|
|`OLLAMA_HOST`|监听地址 (允许容器访问)|`0.0.0.0:11434`|
|`OLLAMA_ORIGINS`|允许跨域来源 (关键!)|`*` (或具体域名)|
|`OLLAMA_MODELS`|模型文件存储路径|`E:\Models`|
|`OLLAMA_MAX_LOADED_MODELS`|同时加载的最大模型数|`1` (节省显存)|

**⚠️ 重要配置步骤 (Windows)**:

1. 搜索 "编辑系统环境变量" -> "环境变量"。
2. 新建系统变量 `OLLAMA_HOST` = `0.0.0.0:11434`。
3. 新建系统变量 `OLLAMA_ORIGINS` = `*`。
4. 新建系统变量 `OLLAMA_MODELS` = `E:\Models`。
5. **重启 Ollama 服务** (任务栏右下角退出 Ollama 图标，或重启电脑) 使配置生效。

## 4. 💡 最佳实践与技巧

- **常用命令**:  
    (在 PowerShell 或 CMD 中运行)
    
    查看已下载的模型列表:  
    ollama list
    
    下载/拉取新模型 (示例):  
    ollama pull qwen2.5:7b  
    ollama pull nomic-embed-text (RAG 必备)  
    ollama pull llama3.1:8b
    
    运行模型进行测试:  
    ollama run qwen2.5:7b "你好，请介绍一下你自己"
    
    删除模型:  
    ollama rm
    
    查看模型详细信息 (Modelfile):  
    ollama show
    
    复制模型 (创建自定义版本):  
    ollama cp qwen2.5:7b my-qwen-custom
    
- **创建自定义模型 (Modelfile)**:
    
    1. 创建文件 `MyModelfile`:
        
        ```dockerfile
        FROM qwen2.5:7b
        SYSTEM "你是一个专业的 Python 助手，只回答代码相关问题。"
        PARAMETER temperature 0.3
        ```
        
    2. 创建模型:  
        ollama create my-python-assistant -f MyModelfile
    3. 运行:  
        ollama run my-python-assistant
- **显存优化**:  
    如果显存不足，可以在 Modelfile 中设置 `PARAMETER num_ctx 2048` 来限制上下文长度，或者使用量化版本更高的模型（如 `q4_K_M`）。
    

## 5. ⚠️ 常见错误与排错 (FAQ)

### ❌ 错误 1: Docker 容器无法连接 Ollama (Connection Refused)

- **原因**: Ollama 默认只监听 `127.0.0.1`，拒绝外部（包括 Docker 网桥）连接。
- **解决**:
    1. 必须设置系统环境变量 `OLLAMA_HOST=0.0.0.0:11434`。
    2. **重启 Ollama 服务**。
    3. 验证：在浏览器访问 `http://<你的局域网IP>:11434` 应看到 "Ollama is running"。
    4. 确保防火墙允许 11434 端口入站。

### ❌ 错误 2: CORS Error (跨域错误)

- **原因**: 浏览器或 WebUI 发起的请求被 Ollama 拦截。
- **解决**:
    1. 必须设置系统环境变量 `OLLAMA_ORIGINS=*`。
    2. **重启 Ollama 服务**。

### ❌ 错误 3: 模型下载极慢或失败

- **原因**: 网络连接 HuggingFace/GitHub 源不稳定。
- **解决**:
    1. 配置镜像源 (如果官方支持) 或使用代理。
    2. 手动下载模型文件 (GGUF 格式) 并导入 (高级用法)。
    3. 检查 `E:\Models` 磁盘空间是否充足。

### ❌ 错误 4: 显存不足 (OOM) 导致模型卸载或系统卡顿

- **原因**: 模型太大，超过 GPU 显存，被迫使用系统内存。
- **解决**:
    1. 换用更小的模型或更高量化的版本 (如 `q4_0`, `q5_K_M`)。
    2. 关闭其他占用显存的程序 (游戏、渲染软件)。
    3. 在 Modelfile 中限制 `num_ctx`。

### ❌ 错误 5: 修改了 `OLLAMA_MODELS` 路径后不生效

- **原因**: 环境变量未正确设置为“系统变量”，或服务未重启。
- **解决**:
    1. 确认是在“系统变量”区域添加的，而不是“用户变量”。
    2. 彻底退出 Ollama (右下角托盘图标 -> Quit)，然后重新运行 `ollama serve` 或重启电脑。
    3. 运行 `ollama list` 确认模型是否出现在新路径下。

## 6. 与框架的协同

- **Open WebUI**: 通过 `host.docker.internal:11434` 访问本服务。
- **n8n**: 通过 `host.docker.internal:11434` 调用 LangChain 节点。
- **自动发现**: 框架启动脚本会自动检测 Ollama 状态，并在日志中提示连接信息。

## 7. 变更记录

- 2026-02-28: 新增宿主机运维手册，强调环境变量配置。
- 2026-02-28: 补充 Docker 连通性排错指南。
