# OLLAMA 本地运行时说明

> **类型**: 本地宿主机服务 (非 Docker 容器)
> **端口**: 11434
> **连接地址 (容器内)**: http://host.docker.internal:11434

## ℹ️ 服务简介

**Ollama** 是一个轻量级、易用的本地大模型运行框架。

- **核心用途**: 在本地 CPU/GPU 上运行 LLM 模型（如 Llama3, Qwen, Mistral 等）。
- **在本框架中**: 作为所有 AI 应用（Open WebUI, n8n）的“推理引擎”，提供算力支持。
- **关键特性**: 一键拉取模型、API 兼容 OpenAI 格式、支持 GPU 加速、完全离线隐私安全。
- **适用场景**: 本地聊天机器人、代码生成助手、RAG 知识库推理后端。

## 🛠️ 常用运维命令

### 检查状态

```bash
python opencode.py ollama
```
