# 🌐 网络环境初始化与代理配置 SOP

## 1. 核心痛点
国内开发者访问 GitHub、Docker Hub 及 Google 服务时常遭遇连接超时、DNS 污染等问题。本 SOP 旨在建立稳定、安全的开发网络环境。

## 2. 解决方案架构
- **代理工具**: V2RayN (客户端) + Vultr (自建美国节点)
- **策略**: 按需开关机 (省钱) + 规则模式 (智能分流)
- **浏览器隔离**: 独立 Profile 防止指纹关联

## 3. 快速自查清单
- [ ] **V2RayN**: 已安装，模式设为 `Rule` (绕过大陆)，系统代理已开启。
- [ ] **Git 配置**: 已根据代理软件状态配置 `http.proxy` (或使用一键脚本切换)。
- [ ] **Docker**: 已配置 `registry-mirrors` (镜像加速器)。
- [ ] **浏览器**: 已创建 `Vultr-Work` 独立 Profile，时区设为 `America/Los_Angeles`。

## 4. Git 代理一键管理
推荐使用项目根目录 `scripts/git_proxy_toggle.ps1` 脚本：
- **开启代理**: `.\scripts\git_proxy_toggle.ps1 -Action Start`
- **关闭代理**: `.\scripts\git_proxy_toggle.ps1 -Action Stop`

## 5. Docker 镜像加速器配置
编辑 Docker Desktop -> Settings -> Docker Engine，添加如下配置：

```json
{
  "registry-mirrors": [
    "https://docker.m.daocloud.io",
    "https://huecker.io"
  ]
}
```

*修改后务必点击 "Apply & Restart"*

## 6. 服务器管理 (Vultr)
- **开机**: 手机 App 点 `Start` (约 60 秒就绪)。
- **关机**: 用完即点 `Stop` (仅收硬盘费约 ¥0.35/天)。
- **IP 固定**: 停机保号 IP 不变，无需重配。

## 7. 验证测试
运行 `python framework/opencode.py check-network` 进行自动化诊断。
