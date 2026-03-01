# <Service Name> 部署与运维手册

## 1. 服务简介

- **功能**：它是做什么的？
- **框架意义**：为什么我们需要它？(例如：Postgres 是 n8n 的状态存储基石；ChromaDB 是 RAG 的核心...)
- **版本**：当前部署版本 (从 state.json 读取)

## 2. 快速访问

- **URL**: http://localhost:xxxx
- **账号/密码**: (从 env 读取或提示查看 global.env)
- **容器名**: `opencode-xxx`

## 3. 核心配置

- **端口映射**: xxx:xxx
- **数据卷**: `D:\DockerData\xxx` -> `/data`
- **关键环境变量**: 列出最重要的 3-5 个。

## 4. 💡 最佳实践与技巧 (手动维护区)

- **常用命令**:
  ```bash
  docker exec -it opencode-xxx bash
  docker logs -f opencode-xxx
  ```
