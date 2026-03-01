# 📚 OpenCode Factory 文档中心

欢迎来到 OpenCode Factory 的核心知识库。本文档中心采用**五维工程文档架构**。

> 💡 **Obsidian 用户提示**: 
> - 点击 `[[文件名]]` 可直接跳转到对应笔记。
> - 如果标准链接 `[文本](路径)` 无法点击，请使用 `Ctrl/Cmd + O` 搜索文件名。

---

## 🗺️ 文档导航地图

### 1. 🧠 Decisions (架构决策录)

> **路径**: `decisions/`  
> **核心问题**: **为什么 (Why)** 我们做出了这些选择？

记录关键架构决策 (ADR)。

- [查看文件夹](decisions/) ([[decisions]])

*(当前暂无文档，待创建第一篇 ADR)*

### 2. 💡 Knowledge (原理知识库)

> **路径**: `knowledge/`  
> **核心问题**: **是什么 (What)** 和 **怎么运作 (How)**？

深度解析技术原理。

- [🌐 代理工作原理深度解析](knowledge/proxy-principles.md) ([[proxy-principles]])

### 3. 📅 Plans (项目规划书)

> **路径**: `plans/`  
> **核心问题**: **将要做什么 (What's Next)**？

记录路线图与迭代计划。

- [查看文件夹](plans/) ([[plans]])

*(当前暂无文档，待创建 Roadmap)*

### 4. 🚀 SOPs (标准作业程序)

> **路径**: `sops/`  
> **核心问题**: **怎么做 (How to do)**？ **(新手入口)**

提供傻瓜式执行指南。

- [🌐 网络环境配置指南](sops/network-setup-sop.md) ([[network-setup-sop]])

- [🔒 Vultr 安全访问专用 SOP](sops/vultr-secure-access-sop.md) ([[vultr-secure-access-sop]])

- [🤖 Ollama 部署手册](sops/ollama-manual.md) ([[ollama-manual]])

- [🗄️ ChromaDB 部署手册](sops/chromadb-manual.md) ([[chromadb-manual]])

### 5. 📄 Templates (模板库)

> **路径**: `templates/`  
> **核心问题**: **如何复用 (How to Reuse)**？

标准化模板与规范。

- [查看文件夹](templates/) ([[templates]])

*(当前暂无文档，待创建 PR/Issue 模板)*

---

## 🎯 新手快速入门路径 (Obsidian 版)

1. **环境准备**: 打开 [[network-setup-sop]]

2. **核心部署**: 浏览 `sops` 文件夹，选择需要的服务。

3. **深入理解**: 遇到报错？打开 `knowledge` 文件夹查找原理。

4. **参与贡献**: 查看 `templates` 获取规范。

---

## 🛠️ 配套自动化脚本

| 脚本 | 关联文档 | 功能 |
| :--- | :--- | :--- |
| `git_proxy_guide.ps1` | [[network-setup-sop]] | 诊断代理，清除残留，指引文档。 |
| `opencode.py check-network` | [[network-setup-sop]] | 全局体检，自动生成/更新 SOP。 |

---

**🏆 核心理念**:

> **Decisions 记录历史，Knowledge 沉淀智慧，Plans 指引未来，SOPs 确保执行，Templates 提升效率。**