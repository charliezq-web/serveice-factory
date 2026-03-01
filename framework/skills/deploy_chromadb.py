import os
from framework.core.base_deployer import BaseDeployer

class ChromaDBDeployer(BaseDeployer):
    def __init__(self):
        # 初始化父类，父类会自动解析 self.image (支持环境变量 CHROMA_IMAGE)
        super().__init__("chromadb")

    def get_service_config(self):
        # 临时调试：打印当前读取到的 image
        print(f"   [DEBUG] 环境变量 CHROMA_IMAGE: {os.getenv('CHROMA_IMAGE', '未找到')}")
        print(f"   [DEBUG] 父类解析 self.image: {self.image}")
        return {
            "container_name": "opencode-chromadb-global", # 统一命名规范
            "port": os.getenv("CHROMA_PORT", "8000"),
            # 使用父类解析好的动态镜像版本
            "image": self.image, 
            "volume_path": os.getenv("CHROMA_DATA_PATH", r"D:\DockerData\chromadb"),
            "url": f"http://localhost:{os.getenv('CHROMA_PORT', '8000')}"
        }

    def build_docker_cmd(self, cfg):
        cmd = [
            "docker", "run", "-d",
            "--name", cfg["container_name"],
            "--network", "opencode-network",
            "-p", f"{cfg['port']}:8000",
            "-v", f"{cfg['volume_path']}:/chroma/chroma",
            "--restart", "unless-stopped",
            cfg["image"] # 使用动态解析的镜像
        ]
        return cmd

def deploy_chromadb():
    ChromaDBDeployer().run()

if __name__ == "__main__":
    deploy_chromadb()