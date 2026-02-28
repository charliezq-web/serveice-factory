# 🏭 OpenCode Factory

一个基于 Python 的、模块化的本地服务部署框架。  
旨在通过“基础设施即代码”理念，实现本地数据库、向量库、存储及自动化工具的一键部署、自动互联与集中管理。

## 🚀 核心特性

- 🧱 模块化架构：基于 BaseDeployer 基类，新增服务仅需少量代码即可集成。
- 🌐 自动网络编排：所有服务自动加入统一 Docker 网络，零配置内网互通。
- 🧠 智能配置注入：应用启动时自动读取全局配置，动态连接数据库、向量库等服务。
- 📚 文档即代码：部署时自动生成服务运维手册，记录版本、端口、账号及排错指南。
- 🛡️ 安全预检：自动检查端口冲突、数据卷兼容性及环境依赖。
- 🩺 内置健康诊断：提供命令行工具，一键验证所有服务的连通性与状态。

## 📦 已集成的服务

|服务|描述|状态|
|:--|:--|:--|
|PostgreSQL|核心关系型数据库，支持自动建库与版本检查|✅ 就绪|
|Redis|高速缓存与消息队列|✅ 就绪|
|ChromaDB|轻量级向量数据库，赋能 RAG 知识库|✅ 就绪|
|MinIO|兼容 S3 的对象存储|✅ 就绪|
|Nginx Proxy Manager|可视化反向代理与 SSL 证书管理|✅ 就绪|
|n8n|工作流自动化平台 (自动关联数据库与存储)|✅ 就绪|
|Open WebUI|大模型交互界面 (自动关联本地模型与知识库)|✅ 就绪|
|Ollama (Local)|本地大模型运行时 (宿主机部署)|✅ 就绪|

## 🛠️ 快速开始

### 前置要求

- Docker Desktop (Windows/Mac/Linux)
- Python 3.9+
- (可选) 本地 Ollama 服务

### 安装与运行

1. 克隆项目  
    git clone [https://github.com/ymbbmtsl/opencode-factory.git](https://github.com/ymbbmtsl/opencode-factory.git)  
    cd opencode-factory
    
2. 一键启动 (Windows 推荐)  
    直接双击根目录下的 Start.bat 文件。
    
    它将自动完成以下操作：
    
    - 检查 Python 和 Docker 环境是否就绪
    - 自动安装所需的 Python 依赖库
    - 自动创建并初始化配置文件
    - 弹出交互式菜单，供你选择部署的服务
    
    全程无需输入任何命令，小白也能轻松上手！
    
    (如果是 Mac/Linux 用户，请先运行 python framework/setup_env.py 检查环境，然后手动执行下方的部署命令)
    
3. 开始使用  
    在弹出的菜单中输入数字选择服务（例如输入 1 部署全套基础服务）。  
    部署完成后，脚本会自动打开浏览器访问对应的管理后台。
    
4. 手动部署命令 (可选)  
    如果你更喜欢命令行，也可以直接运行：
    
    # 部署单个服务
    
    python framework/opencode.py deploy postgres  
    python framework/opencode.py deploy n8n
    
    # 查看所有可用命令
    
    python framework/opencode.py --help
    
5. 访问服务  
    部署成功后，可通过以下地址访问：
    
    - n8n: [http://localhost:5678](http://localhost:5678/)
    - Open WebUI: [http://localhost:3000](http://localhost:3000/)
    - MinIO Console: [http://localhost:9001](http://localhost:9001/)
    - Nginx Proxy Manager: [http://localhost:81](http://localhost:81/)

## 🩺 服务健康检查 (故障诊断)

如果你不确定服务是否启动成功，或者遇到连接错误，可以使用内置的健康检查工具进行快速诊断。

使用方法  
在项目根目录打开终端，运行以下命令：

1. 检查所有服务  
    python framework/utils/health_check.py
    
    输出示例：  
    ✅ [POSTGRES] 正常  
    ✅ [OLLAMA] 正常 - Status: 200  
    ❌ [REDIS] 异常 - 连接拒绝 (可能未启动)
    
2. 按需检查特定服务  
    只检查你关心的服务（节省时间）：
    
    # 只检查数据库和 AI 模型
    
    python framework/utils/health_check.py --services postgres,ollama
    
    # 只检查 n8n 和 WebUI
    
    python framework/utils/health_check.py --services n8n,webui
    

常见报错处理

- ❌ 缺少库 (Missing Library):  
    如果提示“缺少库”，请根据提示安装对应的驱动，例如：  
    pip install psycopg2-binary redis minio
    
- ❌ 连接拒绝 (Connection Refused):  
    说明该服务的 Docker 容器可能未启动。请运行 Start.bat 重新部署，或检查 Docker Desktop 是否正常运行。
    
- ❌ 认证失败 (Authentication Failed):  
    请检查 config/global.env 中的账号密码是否与 Docker 启动时的环境变量一致。
    

## 📂 项目结构

opencode-factory/  
├── Start.bat # [核心] Windows 一键启动器 (双击运行)  
├── requirements.txt # Python 依赖列表 (自动安装)  
├── README.md # 项目说明文档  
├── config/ # 全局配置目录  
│ ├── global.env # 实际生效的配置文件 (由脚本自动创建)  
│ └── global.env.example # 配置模板 (含占位符)  
├── docs/ # 知识库与文档中心  
│ ├── services/ # 详细服务运维手册 (纯文本格式)  
│ │ ├── postgres-manual.md  
│ │ ├── redis-manual.md  
│ │ └── ...  
│ └── roadmap.md # 项目开发路线图  
├── framework/ # 核心框架代码  
│ ├── core/ # 基类 (BaseDeployer), 注册中心, 文档生成器  
│ ├── skills/ # 具体服务的部署脚本 (Redis, Postgres, n8n 等)  
│ ├── roles/ # AI 角色定义 (供外部助手使用)  
│ └── opencode.py # 主入口程序  
└── DockerData/ # (Git 忽略) 数据持久化目录 (自动创建)

## 🌟 项目愿景

1. Phase 1 (当前): 打造最强的本地个人 AI 基础设施。让每个开发者都能在本地一键拥有企业级的数据栈 (DB, Vector, Workflow)。
2. Phase 2 (未来): 适配 Linux 服务器部署。支持团队协作，提供 7x24 小时私有云服务。
3. Phase 3 (终极): 演变为 AI Agent 操作系统。让任何 AI 模型都能即插即用，安全、高效地调用本地数据与服务。

## 🤝 贡献与开发

本项目采用“以项目为核心”的知识管理流。所有设计思路、排错记录均沉淀在 docs/ 目录。  
详见 docs/roadmap.md。

## 📄 许可证

MIT License

---
