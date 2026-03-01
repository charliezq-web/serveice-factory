import os
from datetime import datetime

def generate_service_doc(service_name: str, config_info: dict) -> str:
    """
    生成服务的操作手册 (基于模板填充)
    """
    # 1. 动态计算路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.abspath(os.path.join(current_dir, "..", ".."))
    
    # 新路径：模板在 docs/templates/
    template_path = os.path.join(root_dir, "docs", "templates", "operations-manual.md")
    # 输出路径：手册在 docs/sops/ (根据新结构，生成的具体手册属于 SOP 沉淀)
    output_dir = os.path.join(root_dir, "docs", "sops")
    os.makedirs(output_dir, exist_ok=True)
    
    # 2. 读取模板
    if not os.path.exists(template_path):
        # 如果找不到模板，降级使用旧逻辑或报错
        raise FileNotFoundError(f"未找到模板文件：{template_path}")
        
    with open(template_path, 'r', encoding='utf-8') as f:
        template_content = f.read()
    
    # 3. 提取配置
    container_name = config_info.get('container_name', f'{service_name}-container')
    port = config_info.get('port', '5432')
    password = config_info.get('password', '******')
    volume_path = config_info.get('volume_path', 'N/A')
    db_user = config_info.get('user', 'postgres')
    db_name = config_info.get('db_name', 'postgres')
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # 4. 填充模板 (假设模板中使用 {variable} 占位符)
    # 注意：你需要确保 operations-manual.md 里的占位符和这里一致
    content = template_content.format(
        service_name=service_name.upper(),
        generate_time=timestamp,
        volume_path=volume_path,
        container_name=container_name,
        port=port,
        db_user=db_user,
        password=password,
        db_name=db_name
    )
    
    # 5. 写入文件
    filename = f"{service_name}-manual.md"
    filepath = os.path.join(output_dir, filename)
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ 文档已生成：{filepath}")
        return filepath
    except Exception as e:
        print(f"❌ 文档生成失败：{e}")
        raise e