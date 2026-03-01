# Nginx Proxy Manager 部署与运维手册

## 1. 服务简介

- **功能**：基于 Nginx 的可视化反向代理管理工具，提供简单的 Web 界面来配置域名转发、SSL 证书（Let's Encrypt）、访问控制等。
- **框架意义**：
    - **统一入口**：将 n8n, Open WebUI, MinIO 等服务通过自定义域名（如 n8n.local, ai.local）暴露，无需记忆多个端口。
    - **SSL 自动化**：一键申请和续期 HTTPS 证书，让本地服务也能拥有安全锁标志。
    - **安全屏障**：隐藏后端真实端口，提供基础的 IP 黑名单、认证保护功能。
- **当前版本**：jc21/nginx-proxy-manager:latest (由框架推荐决定)

## 2. 快速访问

- **容器名**: opencode-nginx-proxy-manager
- **HTTP 端口**: 80 (用于 HTTP 挑战和普通转发)
- **HTTPS 端口**: 443 (用于 HTTPS 访问)
- **管理后台端口**: 81 (默认)
- **管理后台地址**: [http://localhost:81](http://localhost:81/)
- **默认账号**: [admin@example.com](mailto:admin@example.com)
- **默认密码**: changeme (首次登录强制修改)
- **数据卷**:
    - 配置数据: D:\DockerData\npm-data
    - SSL 证书: D:\DockerData\npm-le

## 3. 核心配置

|配置项|说明|默认值|
|:--|:--|:--|
|NPM_HTTP_PORT|HTTP 转发端口|80|
|NPM_HTTPS_PORT|HTTPS 转发端口|443|
|NPM_ADMIN_PORT|管理后台端口|81|
|NPM_DATA_PATH|数据库与配置存储|D:\DockerData\npm-data|
|NPM_LETS_ENCRYPT_PATH|SSL 证书存储|D:\DockerData\npm-le|

## 4. 💡 最佳实践与技巧

- **常用命令**:  
    (以下命令在 PowerShell 或 CMD 中运行)
    
    查看日志 (排查转发失败):  
    docker logs -f opencode-nginx-proxy-manager
    
    查看访问日志 (实时看谁在访问):  
    docker exec -it opencode-nginx-proxy-manager tail -f /data/logs/access.log
    
    重启服务 (应用配置后通常自动重载，无需重启):  
    docker restart opencode-nginx-proxy-manager
    
- **配置本地域名转发 (示例: 将 n8n.local 转发到 n8n)**:
    
    1. 修改 hosts 文件 (C:\Windows\System32\drivers\etc\hosts)，添加: `127.0.0.1 n8n.local`
    2. 登录 NPM 后台 -> Hosts -> Proxy Hosts -> Add Proxy Host。
    3. Domain Names: 填 `n8n.local`。
    4. Forward Hostname/IP: 填 `opencode-n8n` (注意是容器名，不是 localhost)。
    5. Forward Port: 填 `5678`。
    6. Scheme: 选 `http`。
    7. 勾选 "Block Common Exploits" 和 "Websockets Support" (n8n 需要)。
    8. 点击 Save。
- **申请 SSL 证书**:  
    在添加 Proxy Host 时，切换到 "SSL" 标签页 -> 选择 "Request a new SSL Certificate" -> 输入邮箱 -> 勾选 "Force SSL" 和 "HTTP/2 Support" -> Save。  
    _注意：本地局域网环境通常无法通过 Let's Encrypt 验证，除非你有公网 IP 和域名解析。内网建议自签名证书或使用 HTTP 即可。_
    

## 5. ⚠️ 常见错误与排错 (FAQ)

### ❌ 错误 1: 502 Bad Gateway

- **原因**: NPM 无法连接到后端服务（如 n8n）。
- **解决**:
    1. 检查 Forward Hostname 是否填写了正确的容器名（如 `opencode-n8n`）。
    2. 确认后端容器正在运行且健康。
    3. 确认 NPM 和后端容器在同一个网络 `opencode-network` 中。
    4. 尝试在 NPM 容器内 ping 后端容器名：`docker exec opencode-nginx-proxy-manager ping opencode-n8n`。

### ❌ 错误 2: 403 Forbidden

- **原因**: 触发了 "Block Common Exploits" 规则，或者权限设置问题。
- **解决**: 编辑 Proxy Host，取消勾选 "Block Common Exploits" 测试是否正常。

### ❌ 错误 3: 无法访问管理后台 (端口 81)

- **原因**: 端口冲突或被防火墙拦截。
- **解决**:
    1. 检查是否有其他服务占用 81 端口。
    2. 修改 `global.env` 中的 `NPM_ADMIN_PORT` 为其他端口（如 8181），然后重建容器。
    3. 检查 Windows 防火墙入站规则。

### ❌ 错误 4: SSL 证书申请失败

- **原因**: 80 端口被占用，或域名未解析到本机，或防火墙阻挡了 Let's Encrypt 验证。
- **解决**:
    1. 确保 80 端口未被 IIS 或其他 Web 服务器占用。
    2. 如果是内网环境，不要强行申请公网 SSL，使用 HTTP 或自签名证书即可。

## 6. 变更记录

- 2026-02-28: 重构为 BaseDeployer 架构。
- 2026-02-28: 补充本地域名转发配置指南。
