# MINIO 服务操作手册

> **自动生成时间**: 2026-02-28 12:57:28
> **所属框架**: OpenCode Factory
> **数据持久化路径**: `D:\DockerData\minio-data`

## 1. 服务概览
- **容器名称**: `opencode-minio`
- **访问端口**: `localhost:9000`
- **数据库用户**: `postgres`
- **数据库密码**: `******`
- **默认数据库**: `postgres`

## 2. 常用运维命令

### 启动服务
```bash
docker start opencode-minio       
```

### 停止服务
```bash
docker stop opencode-minio
```

### 重启服务
```bash
docker restart opencode-minio
```

### 查看实时日志
```bash
docker logs -f opencode-minio
```

### 进入容器内部命令行
```bash
docker exec -it opencode-minio bash
```

### 故障排查
端口冲突: 检查端口 9000 (netstat -ano | findstr :9000)
权限问题: 确保 Docker 有权限读写 D:\DockerData\minio-data
密码错误: 确认 config/global.env 中的密码一致

本手册由 OpenCode Factory DocGenerator 自动生成。
