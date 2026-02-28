# 📘 OpenCode Factory 操作手册

## 1. 全局配置

所有服务的账号密码均存储在 `config/global.env`。修改后需重启相关容器。

## 2. 常用命令

### 🚀 部署服务

```bash
python framework/opencode.py deploy postgres
python framework/opencode.py deploy redis
```
