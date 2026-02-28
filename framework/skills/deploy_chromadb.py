# skills/deploy_chromadb.py
import os
from framework.core.base_deployer import BaseDeployer

class ChromaDBDeployer(BaseDeployer):
    def __init__(self):
        super().__init__("chromadb")

    def get_service_config(self):
        return {
            "container_name": "opencode-chromadb",
            "port": os.getenv("CHROMA_PORT", "8000"),
            "image": self.registry.get_recommended_image("chromadb"),
            "volume_path": os.getenv("CHROMA_DATA_PATH", r"D:\DockerData\chromadb"),
            "url": f"http://localhost:{os.getenv('CHROMA_PORT', '8000')}"
        }

    def build_docker_cmd(self, cfg):
        return [
            "docker", "run", "-d",
            "--name", cfg["container_name"],
            "--network", "opencode-network",
            "-p", f"{cfg['port']}:8000",
            "-v", f"{cfg['volume_path']}:/chroma/chroma",
            "--restart", "unless-stopped",
            cfg["image"]
        ]

def deploy_chromadb():
    ChromaDBDeployer().run()

if __name__ == "__main__":
    deploy_chromadb()