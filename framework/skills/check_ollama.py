# framework/skills/check_ollama.py
import os
import sys
import requests
import subprocess
from dotenv import load_dotenv

def load_doc_generator():
    current_file = os.path.abspath(__file__)
    # 定位到 framework/core/doc_generator.py
    generator_path = os.path.abspath(os.path.join(current_file, "..", "..", "core", "doc_generator.py"))
    
    if not os.path.exists(generator_path):
        print(f"⚠️ 警告：找不到文档生成器脚本：{generator_path}")
        return None
    
    # 使用 exec 动态执行脚本来获取函数 (这是一种不依赖 import 的黑客方法)
    # 或者更优雅的方式：使用 importlib
    import importlib.util
    spec = importlib.util.spec_from_file_location("doc_generator", generator_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

# 加载模块
doc_gen_module = load_doc_generator()
generate_service_doc = doc_gen_module.generate_service_doc if doc_gen_module else None

def get_ollama_version(base_url):
    """获取 Ollama 版本信息"""
    try:
        # Ollama 没有直接的 /api/version，但可以通过请求根路径或特定接口获取部分信息
        # 或者尝试执行本地命令 ollama --version
        result = subprocess.run(['ollama', '--version'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            return result.stdout.strip()
        return "未知 (可能未安装 CLI)"
    except Exception:
        return "未知 (无法执行本地命令)"

def generate_ollama_doc(host, port, version, models_info):
    """生成 Ollama 运维手册"""
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = os.path.abspath(os.path.join(current_dir, "..", ".."))
        
        config_info = {
            "container_name": "ollama-local-host", # Ollama 不是容器，用此标记
            "port": port,
            "volume_path": os.getenv("OLLAMA_MODELS_PATH", "E:\\Models"),
            "image": f"ollama-cli:{version}",
            "url": f"http://{host}:{port}",
            "models_count": len(models_info),
            "models_list": ", ".join([m['name'] for m in models_info]) if models_info else "无"
        }
        
        # 复用通用的文档生成器，或者专门为 Ollama 定制一个模板
        # 这里我们调用通用生成器，它会生成基础手册
        # 注意：你可能需要调整 doc_generator.py 以处理非 Docker 服务的特殊情况
        filepath = generate_service_doc("ollama", config_info)
        print(f"   ✅ 文档已生成：{filepath}")
    except Exception as e:
        print(f"   ⚠️ 文档生成失败：{e}")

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
            
            # 2. 获取版本
            version = get_ollama_version(base_url)
            print(f"📦 版本信息：{version}")
            
            if not models:
                print("⚠️ 当前未下载任何模型。")
                models_info = []
            else:
                print(f"📦 已发现 {len(models)} 个模型:")
                models_info = []
                for model in models:
                    name = model.get("name", "unknown")
                    size = model.get("size", 0)
                    size_gb = round(size / (1024**3), 2)
                    print(f"   - {name} ({size_gb} GB)")
                    models_info.append({"name": name, "size_gb": size_gb})
            
            # 3. 生成文档
            generate_ollama_doc(host, port, version, models_info)
            
            # 4. 操作建议
            print("\n💡 常用操作命令:")
            print(f"   # 拉取新模型 (例如 qwen2.5)")
            print(f"   ollama pull qwen2.5")
            print(f"\n   # 删除模型")
            print(f"   ollama rm <model_name>")
            
            # 5. 跨平台连接提示
            docker_host = "host.docker.internal"
            if sys.platform == "linux":
                docker_host = "172.17.0.1 (或配置网络模式)"
            
            print(f"\n   # 在 Docker 容器中连接地址:")
            print(f"   http://{docker_host}:{port}")
            print(f"   (确保 Ollama 允许跨域: OLLAMA_ORIGINS='*')")
            
            return True
        else:
            print(f"❌ Ollama 服务响应异常：{response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"❌ 无法连接到 Ollama 服务 ({base_url})")
        print("   请检查:")
        print("   1. Ollama 是否已安装并运行？(查看任务栏托盘图标)")
        print("   2. 防火墙是否阻止了端口 11434？")
        print("   3. 尝试在浏览器访问：http://localhost:11434")
        return False
    except Exception as e:
        print(f"❌ 发生未知错误：{e}")
        return False

def setup_ollama():
    """预留的安装/设置入口，未来可扩展自动安装逻辑"""
    print("🔧 正在检查 Ollama 安装情况...")
    if check_ollama():
        print("✅ Ollama 已就绪，无需额外设置。")
    else:
        print("\n⚠️ Ollama 未运行或未安装。")
        print("请访问 https://ollama.com 下载并安装 Ollama。")
        print("安装后，确保在后台运行，然后重试。")

if __name__ == "__main__":
    setup_ollama()