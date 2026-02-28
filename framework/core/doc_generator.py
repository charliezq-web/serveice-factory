import os
from datetime import datetime

def generate_service_doc(service_name: str, config_info: dict) -> str:
    """
    生成服务的操作手册 (纯文本格式，无 Markdown 代码块标记，方便复制)
    """
    # 1. 动态计算路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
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
    
    # 3. 生成内容 (纯文本格式，无 ``` 标记)
    content = f"""# {service_name.upper()} 服务操作手册

> 自动生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
> 所属框架：OpenCode Factory
> 数据持久化路径：{volume_path}

## 1. 服务概览
- 容器名称：{container_name}
- 访问端口：localhost:{port}
- 数据库用户：{db_user}
- 数据库密码：{password}
- 默认数据库：{db_name}

## 2. 常用运维命令

(以下命令请在 PowerShell 或 CMD 中运行)

启动服务：
  docker start {container_name}

停止服务：
  docker stop {container_name}

重启服务：
  docker restart {container_name}

查看实时日志：
  docker logs -f {container_name}

进入容器内部命令行：
  docker exec -it {container_name} bash

删除容器 (慎用)：
  docker rm -f {container_name}

## 3. 故障排查指南

1. 端口冲突
   现象：无法启动，报错 port already allocated
   解决：检查端口 {port} 是否被占用
   命令：netstat -ano | findstr :{port}

2. 权限问题
   现象：容器启动后立即退出，报错 permission denied
   解决：确保 Docker 有权限读写目录 {volume_path}
   操作：尝试以管理员身份运行终端，或检查文件夹安全属性。

3. 密码/认证错误
   现象：连接被拒绝，authentication failed
   解决：确认 config/global.env 中的密码与启动时一致。
   注意：如果修改了密码，必须删除旧容器并重新部署，数据卷内的旧配置不会自动更新。

---
本手册由 OpenCode Factory DocGenerator 自动生成。
"""
    # 4. 写入文件
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ 文档已生成：{filepath}")
        return filepath
        
    except Exception as e:
        print(f"❌ 文档生成失败：{e}")
        raise e