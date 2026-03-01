# 服务健康检查标准作业程序 (SOP)

> 版本：v1.0
> 最后更新：2026-02-28
> 适用角色：开发者 / 运维人员
> 前置条件：已安装 Python 依赖 (psycopg2-binary, redis, minio 等)

## 1. 目标 (Objective)

- 快速诊断 OpenCode Factory 中各核心服务 (DB, AI, Storage, App) 的连通性与状态。
- 区分“服务未启动”与“配置错误/缺库”问题，减少排错时间。

## 2. 核心原则 (Principles)

- **按需检查**: 优先检查故障相关服务，避免全量扫描浪费时间。
- **配置驱动**: 严格基于 `config/global.env` 中的配置进行检查，不硬编码。
- **非侵入式**: 检查过程只读不写，不影响服务正常运行。

## 3. 操作步骤 (Steps)

### 步骤 1: 打开终端

- **动作**: 在项目根目录 (`D:\opencode-factory`) 打开 PowerShell。
- **预期结果**: 路径显示为 `PS D:\opencode-factory>`。

### 步骤 2: 运行检查脚本

- **动作**: 根据需求选择以下命令之一：

  **场景 A: 全面体检**
  `python framework/utils/health_check.py`

  **场景 B: 针对性检查 (推荐)**
  `python framework/utils/health_check.py --services postgres,ollama`
  (可替换为 n8n, webui, redis 等任意组合)

- **预期结果**: 终端输出带颜色的状态报告 (✅ 正常 / ❌ 异常)。

### 步骤 3: 解读结果与处置

- **若显示 ✅ 正常**: 服务可用，继续开发。
- **若显示 ❌ 缺少库**:
  - **动作**: 根据提示运行 `pip install <库名>`。
  - **重试**: 再次运行检查脚本。
- **若显示 ❌ 连接拒绝/异常**:
  - **动作**: 检查 Docker Desktop 是否运行，容器是否启动 (`docker ps`)。
  - **重试**: 启动对应容器后再次检查。

## 4. 验证与测试 (Verification)

- **验证方法**: 看到 `🎉 所有检查通过！` 提示。
- **成功标志**: 所有目标服务状态为绿色 ✅。

## 5. 常见错误与排错 (Troubleshooting)

| 错误现象                            | 可能原因                 | 解决方案                                                  |
| :---------------------------------- | :----------------------- | :-------------------------------------------------------- |
| ❌ 缺少库: psycopg2-binary          | Python 环境未安装驱动    | 运行 `pip install psycopg2-binary`                        |
| ❌ 连接拒绝 (Connection Refused)    | 容器未启动或端口映射失败 | 运行 `docker start <容器名>` 或检查 `global.env` 端口配置 |
| ❌ 认证失败 (Authentication Failed) | 密码不匹配               | 检查 `global.env` 密码，必要时重建容器和数据卷            |
| ❌ 配置文件未找到                   | `config/global.env` 缺失 | 运行 `Start.bat` 自动初始化配置                           |

## 6. 相关链接

- 关联脚本：`framework/utils/health_check.py`
- 配置文件：`config/global.env`
- 依赖列表：`requirements.txt`
