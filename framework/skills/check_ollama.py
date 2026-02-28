import os
import sys
import requests
import subprocess
from dotenv import load_dotenv

def check_ollama():
    print("🔍 正在检查本地 Ollama 服务状态...")
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.abspath(os.path.join(current_dir, "..", ".."))
    env_path = os.path.join(root_dir, "config", "global.env")
    
    if os.path.exists(env_path):
        load_dotenv(env_path)
    
    host = os.getenv("OLLAMA_HOST", "localhost")
    port = os.getenv("OLLAMA_PORT", "11434")
    base_url = f"http://{host}:{port}"
    
    # 1. 检查服务连通性
    try:
        response = requests.get(f"{base_url}/api/tags", timeout=5)
        if response.status_code == 200:
            print("✅ Ollama 服务运行正常！")
            data = response.json()
            models = data.get("models", [])
            
            if not models:
                print("⚠️ 当前未下载任何模型。")
            else:
                print(f"📦 已发现 {len(models)} 个模型:")
                for model in models:
                    name = model.get("name", "unknown")
                    size = model.get("size", 0)
                    size_gb = round(size / (1024**3), 2)
                    print(f"   - {name} ({size_gb} GB)")
            
            # 2. 生成简单的状态报告 (可选：也可以生成文档)
            # 这里我们直接打印操作建议
            print("\n💡 常用操作命令:")
            print(f"   # 拉取新模型 (例如 qwen2.5)")
            print(f"   ollama pull qwen2.5")
            print(f"\n   # 删除模型")
            print(f"   ollama rm <model_name>")
            print(f"\n   # 在框架其他服务中连接地址:")
            print(f"   http://host.docker.internal:{port}")
            
            return True
        else:
            print(f"❌ Ollama 服务响应异常：{response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"❌ 无法连接到 Ollama 服务 ({base_url})")
        print("   请检查:")
        print("   1. Ollama 是否已安装并运行？")
        print("   2. 防火墙是否阻止了端口 11434？")
        print("   3. 尝试在浏览器访问：http://localhost:11434")
        return False
    except Exception as e:
        print(f"❌ 发生未知错误：{e}")
        return False

if __name__ == "__main__":
    check_ollama()