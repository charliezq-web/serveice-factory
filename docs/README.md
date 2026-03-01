# 📚 OpenCode Factory 文档中心

欢迎来到 OpenCode Factory 的核心知识库。本文档中心采用**五维工程文档架构**，旨在记录从**架构决策**到**落地执行**的全生命周期知识。

## 🗺️ 文档导航地图

### 1. 🧠 Decisions (架构决策录)

> **路径**: [`./decisions/`](./decisions/) > **核心问题**: **为什么 (Why)** 我们做出了这些选择？

记录项目发展过程中的关键架构决策 (ADR - Architecture Decision Records)。

- **内容示例**: 为什么选择 V2RayN 而非其他代理方案？为什么选定 ChromaDB 作为向量库？
- **价值**: 避免后人重复讨论已解决的问题，理解技术选型背后的权衡 (Trade-offs)。
- **适合人群**: 核心开发者、架构师、新加入的技术负责人。

### 2. 💡 Knowledge (原理知识库)

> **路径**: [`./knowledge/`](./knowledge/) > **核心问题**: **是什么 (What)** 和 **怎么运作 (How it works)**？

深度解析技术领域的基础原理、工作机制和最佳实践。

- **当前文档**:
  - [🌐 代理工作原理深度解析](./knowledge/proxy-principles.md) - 流量流转、Git 代理机制、故障排查。
- **价值**: 提升团队技术深度，培养“知其然更知其所以然”的工程文化。
- **适合人群**: 所有希望深入理解技术的开发者。

### 3. 📅 Plans (项目规划书)

> **路径**: [`./plans/`](./plans/) > **核心问题**: **将要做什么 (What's Next)**？

记录项目的路线图、迭代计划、功能待办列表 (Backlog) 和里程碑。

- **内容示例**: v1.0 发布计划、Q2 功能迭代路线图、技术债务偿还计划。
- **价值**: 对齐团队目标，明确优先级，让进度透明化。
- **适合人群**: 项目经理、产品负责人、核心开发。

### 4. 🚀 CSOPs / SOPs (标准作业程序)

> **路径**: [`./csops/`](./csops/) _(注：若为通用 SOP 建议重命名为 sops)_ > **核心问题**: **怎么做 (How to do)**？

提供傻瓜式、步骤清晰的执行指南。无需理解原理，照做即可成功。

- **当前文档**:
  - [🌐 网络环境配置指南 (通用版)](./csops/network-setup-generic-sop.md)
  - [🔒 Vultr 安全访问专用 SOP](./csops/vultr-secure-access-sop.md)
  - [🤖 Ollama 本地大模型部署手册](./csops/ollama-manual.md)
  - [🗄️ ChromaDB 向量数据库部署手册](./csops/chromadb-manual.md)
- **价值**: 降低上手门槛，确保操作一致性，减少人为错误。
- **适合人群**: **所有用户** (新手必读起点)。

### 5. 📄 Templates (模板库)

> **路径**: [`./templates/`](./templates/) > **核心问题**: **如何复用 (How to Reuse)**？

提供标准化的文档、代码、沟通模板，提升协作效率。

- **内容示例**: Pull Request 模板、Issue 报告模板、API 设计文档模板、代码注释规范。
- **价值**: 统一输出格式，减少重复劳动，提升专业度。
- **适合人群**: 贡献者、日常开发人员。

---

## 🎯 新手快速入门路径

如果你是第一次接触本项目，请按以下顺序阅读：

1.  **第一步 (环境准备)**:
    👉 阅读 [`./csops/network-setup-generic-sop.md`](./csops/network-setup-generic-sop.md)
    <br>_(搞定网络和 Git 配置，确保能跑通代码)_
2.  **第二步 (核心部署)**:
    👉 阅读 [`./csops/`](./csops/) 下你需要的服务部署手册 (如 Ollama, ChromaDB)。
3.  **第三步 (深入理解)**:
    👉 遇到原理性问题？查看 [`./knowledge/`](./knowledge/)。
    <br>好奇为什么这么设计？查看 [`./decisions/`](./decisions/)。

4.  **第四步 (参与贡献)**:
    👉 查看 [`./templates/`](./templates/) 获取标准模板，参考 [`./plans/`](./plans/) 了解开发方向。

---

## 🛠️ 配套自动化工具

文档不仅是用来读的，更是用来执行的。项目根目录 `scripts/` 提供了与文档联动的工具：

| 脚本                                  | 关联文档                                             | 功能                                                  |
| :------------------------------------ | :--------------------------------------------------- | :---------------------------------------------------- |
| `git_proxy_guide.ps1`                 | [网络配置 SOP](./csops/network-setup-generic-sop.md) | 诊断代理状态，自动清除残留配置，指引文档。            |
| `framework/opencode.py check-network` | [网络配置 SOP](./csops/network-setup-generic-sop.md) | 全局环境体检 (GitHub/Docker/Git)，自动生成/更新 SOP。 |

---

## 🤝 贡献指南

- **新增决策**: 在 `decisions/` 下新建 `YYYYMMDD-title.md`，遵循 ADR 模板。
- **补充知识**: 在 `knowledge/` 下撰写原理文章，鼓励使用 Mermaid 图表。
- **更新 SOP**: 确保步骤经过验证，语言简练，以“动词”开头。
- **提交规范**: Commit 信息请标注类别，如 `docs(sops): ...`, `docs(knowledge): ...`, `adr: ...`。

---

**🏆 核心理念**:

> **Decisions 记录历史，Knowledge 沉淀智慧，Plans 指引未来，SOPs 确保执行，Templates 提升效率。**
>
> 五位一体，构建可进化、可传承的工程体系。
