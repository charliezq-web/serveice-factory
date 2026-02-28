import os
from datetime import datetime

def generate_service_doc(service_name: str, config_info: dict) -> str:
    """
    生成服务的操作手册 (Markdown 格式)
    """
    # 1. 动态计算路径
    current_dir = os.path.dirname(os.path.abspath(__file__))  # 这里必须是 __file__
    root_dir = os.path.abspath(os.path.join(current_dir, "..", ".."))
    docs_dir = os.path.join(root_dir, "docs", "services")
    
    os.makedirs(docs_dir, exist_ok=True)
    
    filename = f"{service_name}-manual.md"
    filepath = os.path.join(docs_dir, filename)
    
    # 2. 提取配置
    container_name = config_info.get('container_name', f'{service_name}-container')
    port = config_info.get('port', '5432')
    password = config_info.get('password', '******')
    volume_path = config_info.get('volume_path', 'N/A')
    db_user = config_info.get('user', 'postgres')
    db_name = config_info.get('db_name', 'postgres')
    
    # 3. 生成内容 (保留了 Markdown 格式符号)
    content = f"""# {service_name.upper()} 服务操作手册

> **自动生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
> **所属框架**: OpenCode Factory
> **数据持久化路径**: `{volume_path}`

## 1. 服务概览
- **容器名称**: `{container_name}`
- **访问端口**: `localhost:{port}`
- **数据库用户**: `{db_user}`
- **数据库密码**: `{password}`
- **默认数据库**: `{db_name}`

## 2. 常用运维命令

### 启动服务
```bash
docker start {container_name}       
```

### 停止服务
```bash
docker stop {container_name}
```

### 重启服务
```bash
docker restart {container_name}
```

### 查看实时日志
```bash
docker logs -f {container_name}
```

### 进入容器内部命令行
```bash
docker exec -it {container_name} bash
```

### 故障排查
端口冲突: 检查端口 {port} (netstat -ano | findstr :{port})
权限问题: 确保 Docker 有权限读写 {volume_path}
密码错误: 确认 config/global.env 中的密码一致

本手册由 OpenCode Factory DocGenerator 自动生成。
"""
    # 4. 写入文件 (注意：这部分必须缩进在函数内部！)
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ 文档已生成：{filepath}")
        return filepath
        
    except Exception as e:
        print(f"❌ 文档生成失败：{e}")
        raise e