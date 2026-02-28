import os
import sys
import subprocess
import json
from dotenv import load_dotenv

from framework.roles.devops_engineer import DevOpsEngineer
from framework.core.doc_generator import generate_service_doc
from framework.core.registry import ServiceRegistry

def deploy_open_webui():
    print("🚀 正在初始化 DevOps 工程师角色...")
    try:
        engineer = DevOpsEngineer()
    except Exception as e:
        print(f"⚠️ 角色初始化警告：{e}")
        engineer = None

    current_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.abspath(os.path.join(current_dir, "..", ".."))
    
    registry = ServiceRegistry(root_dir)
    env_path = os.path.join(root_dir, "config", "global.env")
    
    if not os.path.exists(env_path):
        print(f"❌ 未找到全局配置文件：{env_path}")
        return
    load_dotenv(env_path)

    # 1. 获取配置
    webui_port = os.getenv("OPEN_WEBUI_PORT", "3000")
    container_name = "opencode-open-webui"
    host_volume_path = r"D:\DockerData\open-webui-data"
    
    recommended_image = registry.get_recommended_image("open-webui")
    print(f"📦 框架推荐使用镜像：{recommended_image}")

    os.makedirs(host_volume_path, exist_ok=True)
    print(f"📂 数据持久化路径：{host_volume_path}")
    print(f"💡 提示：请确保本地 Ollama 服务已启动 (通常在 http://host.docker.internal:11434)")

    # ==========================================
    # 安全预检
    # ==========================================
    print("🛡️ 正在执行安全预检...")
    ok, msg = registry.check_port_conflict(webui_port, "open-webui")
    if not ok and "其他进程" in msg:
        print(msg)

    config_info = {
        "container_name": container_name,
        "port": webui_port,
        "volume_path": host_volume_path,
        "image": recommended_image,
        "url": f"http://localhost:{webui_port}"
    }

    # 2. 生成文档
    print("📝 正在生成服务操作手册...")
    try:
        generate_service_doc("open-webui", config_info)
    except Exception as e:
        print(f"⚠️ 文档生成失败：{e}")

    # 3. 清理旧容器
    print("🔍 清理旧容器...")
    try:
        res = subprocess.run(["docker", "ps", "-a", "-q", "-f", f"name={container_name}"], capture_output=True, text=True)
        if res.stdout.strip():
            subprocess.run(["docker", "stop", container_name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(["docker", "rm", container_name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("   ✅ 旧容器已清理。")
        else:
            print("   ✅ 未发现冲突的旧容器。")
    except: pass

    # ==========================================
    # 4. 智能依赖检测与配置注入
    # ==========================================
    print("🔗 正在智能检测并关联依赖服务...")
    
    state_path = os.path.join(root_dir, "config", "state.json")
    services_state = {}
    if os.path.exists(state_path):
        with open(state_path, 'r', encoding='utf-8') as f:
            state_data = json.load(f)
            services_state = state_data.get("services", {})
    
    env_vars = [
        # 关键：让容器能访问宿主机的 Ollama
        "--add-host", "host.docker.internal:host-gateway",
        "-e", f"OLLAMA_BASE_URL=http://host.docker.internal:11434",
        # 允许跨域 (可选，防止某些浏览器插件问题)
        "-e", "WEBUI_AUTH=True", 
        "-e", "ENABLE_RAG_WEB_SEARCH=true" # 启用 RAG 网络搜索功能
    ]

    # 5. 关联 ChromaDB (可选 - 用于知识库/RAG)
    if "chromadb" in services_state:
        chroma = services_state["chromadb"]
        chroma_host = chroma.get("container_name", "opencode-chromadb")
        chroma_port = chroma.get("port", "8000")
        
        env_vars.extend([
            # ✅ 只配置 ChromaDB 连接
            "-e", f"CHROMA_DB_HOST={chroma_host}",
            "-e", f"CHROMA_DB_PORT={chroma_port}",
            "-e", "RAG_VECTOR_DB=chroma",
            
            # ✅ 确保 Ollama 基础 URL 正确 (用于聊天和后续的嵌入模型选择)
            # 注意：不要设置 RAG_EMBEDDING_MODEL=ollama，这会导致它去 HuggingFace 下载
        ])
        print(f"   ✅ 已自动关联 ChromaDB: http://{chroma_host}:{chroma_port}")
        print(f"   ℹ️ 嵌入模型请在登录后于设置页面选择 'nomic-embed-text' (来自 Ollama)")
    else:
        # 如果没有 ChromaDB，也不设置任何 Embedding 模型，避免启动报错
        pass

    # 6. 关联本地 Ollama (始终注入)
    print("   ✅ 已预设本地 Ollama 连接地址：http://host.docker.internal:11434")

    # ==========================================
    # 7. 构建并执行启动命令
    # ==========================================
    
    # 确保统一网络存在
    print("🌐 正在检查并创建统一网络 (opencode-network)...")
    try:
        subprocess.run(
            ["docker", "network", "inspect", "opencode-network"], 
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
        )
        print("   ℹ️ 网络 opencode-network 已存在。")
    except subprocess.CalledProcessError:
        print("   🆕 网络不存在，正在创建...")
        subprocess.run(
            ["docker", "network", "create", "opencode-network"], 
            check=True
        )
        print("   ✅ 网络创建成功。")

    # 构建最终启动命令
    docker_cmd = [
        "docker", "run", "-d",
        "--name", container_name,
        "--network", "opencode-network",
        "-p", f"{webui_port}:8080",
        "-v", f"{host_volume_path}:/app/backend/data",
        *env_vars,
        "--restart", "unless-stopped",
        recommended_image
    ]
    
    print(f"🐳 正在启动 Open WebUI ({recommended_image}) ...")
    try:
        subprocess.run(docker_cmd, check=True)
        print("✅ Open WebUI 部署成功！")
        
        registry.register_service("open-webui", config_info)
        
        print(f"💡 访问地址：http://localhost:{webui_port}")
        print(f"💡 提示：首次登录将创建管理员账号。请在设置中确认 Ollama 连接状态。")
        if "chromadb" in services_state:
            print(f"💡 知识库：已自动连接 ChromaDB，可在 'Documents' 面板上传文件测试 RAG。")
        
        registry.suggest_obsolete_images("open-webui", recommended_image)
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 部署失败：{e}")

if __name__ == "__main__":
    deploy_open_webui()