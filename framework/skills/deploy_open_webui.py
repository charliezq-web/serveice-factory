# framework/skills/deploy_open_webui.py
import os
import sys
import subprocess
import json
from dotenv import load_dotenv

from framework.core.base_deployer import BaseDeployer
from framework.core.registry import ServiceRegistry

class OpenWebUIDeployer(BaseDeployer):
    def __init__(self):
        # 使用 "openwebui" 作为服务名，对应环境变量 OPENWEBUI_IMAGE
        super().__init__("openwebui")
        self.state_path = os.path.join(self.root_dir, "config", "state.json")

    def get_service_config(self):
        return {
            "container_name": "opencode-openwebui-global",
            "port": os.getenv("OPEN_WEBUI_PORT", "3000"),
            "image": self.image, # 使用动态解析的镜像
            "volume_path": os.getenv("OPEN_WEBUI_DATA_PATH", r"D:\DockerData\open-webui-data"),
            "ollama_host": os.getenv("OLLAMA_HOST", "host.docker.internal"),
            "ollama_port": os.getenv("OLLAMA_PORT", "11434")
        }

    def build_docker_cmd(self, cfg):
        """构建启动命令，包含智能依赖注入"""
        
        # 1. 基础环境变量
        env_vars = [
            # 关键：让容器能访问宿主机的 Ollama
            "--add-host", "host.docker.internal:host-gateway",
            "-e", f"OLLAMA_BASE_URL=http://{cfg['ollama_host']}:{cfg['ollama_port']}",
            # 认证与功能
            "-e", "WEBUI_AUTH=True", 
            "-e", "ENABLE_RAG_WEB_SEARCH=true",
            "-e", "RAG_EMBEDDING_MODEL=auto" # 自动检测，避免强制下载
        ]

        # 2. 智能检测依赖 (读取 state.json)
        services_state = {}
        if os.path.exists(self.state_path):
            with open(self.state_path, 'r', encoding='utf-8') as f:
                state_data = json.load(f)
                services_state = state_data.get("services", {})

        # -- 关联 ChromaDB (用于知识库/RAG) --
        if "chromadb" in services_state:
            chroma = services_state["chromadb"]
            c_host = chroma.get("container_name", "opencode-chromadb-global")
            c_port = chroma.get("port", "8000")
            
            env_vars.extend([
                "-e", f"CHROMA_DB_HOST={c_host}",
                "-e", f"CHROMA_DB_PORT={c_port}",
                "-e", "RAG_VECTOR_DB=chroma"
            ])
            print(f"   ✅ 已自动关联 ChromaDB: http://{c_host}:{c_port}")
            print(f"   ℹ️ 提示：登录后请在设置中选择 'nomic-embed-text' 作为嵌入模型。")
        else:
            print("   ⚠️ 未检测到 ChromaDB，将使用本地内存向量库 (重启后知识可能丢失)。")

        # -- 关联 MinIO (可选：用于存储上传的文件/图片) --
        if "minio" in services_state:
            minio = services_state["minio"]
            m_host = minio.get("container_name", "opencode-minio-global")
            env_vars.extend([
                "-e", "FILE_STORAGE_PROVIDER=s3",
                "-e", f"S3_ENDPOINT_URL=http://{m_host}:9000",
                "-e", f"S3_ACCESS_KEY_ID={os.getenv('MINIO_ACCESS_KEY', 'minioadmin')}",
                "-e", f"S3_SECRET_ACCESS_KEY={os.getenv('MINIO_SECRET_KEY', 'minioadmin')}",
                "-e", "S3_BUCKET_NAME=open-webui",
                "-e", "S3_REGION_NAME=us-east-1"
            ])
            print(f"   ✅ 已自动关联 MinIO 用于文件存储。")

        # 3. 组装最终命令
        # 注意：Open WebUI 内部端口固定为 8080
        cmd = [
            "docker", "run", "-d",
            "--name", cfg["container_name"],
            "--network", "opencode-network",
            "-p", f"{cfg['port']}:8080",
            "-v", f"{cfg['volume_path']}:/app/backend/data",
            *env_vars,
            "--restart", "unless-stopped",
            cfg["image"]
        ]
        return cmd

    def run(self):
        """重写 run 以插入自定义日志"""
        print(f"🚀 正在部署 Open WebUI (AI 交互界面)...")
        print(f"💡 提示：请确保本地 Ollama 服务已启动 (http://localhost:11434)")
        
        # 调用父类标准流程
        super().run()

def deploy_open_webui():
    OpenWebUIDeployer().run()

if __name__ == "__main__":
    deploy_open_webui()