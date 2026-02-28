# skills/deploy_minio.py
import os
from framework.core.base_deployer import BaseDeployer

class MinIODeployer(BaseDeployer):
    def __init__(self):
        super().__init__("minio")

    def get_service_config(self):
        api_port = os.getenv("MINIO_API_PORT", "9000")
        console_port = os.getenv("MINIO_CONSOLE_PORT", "9001")
        return {
            "container_name": "opencode-minio",
            "port": api_port,
            "console_port": console_port,
            "image": self.registry.get_recommended_image("minio"),
            "volume_path": r"D:\DockerData\minio-data",
            "access_key": os.getenv("MINIO_ACCESS_KEY", "minioadmin"),
            "secret_key": os.getenv("MINIO_SECRET_KEY", "minioadmin"),
            "url": f"http://localhost:{api_port}",
            "console_url": f"http://localhost:{console_port}"
        }

    def build_docker_cmd(self, cfg):
        return [
            "docker", "run", "-d",
            "--name", cfg["container_name"],
            "--network", "opencode-network",
            "-p", f"{cfg['port']}:9000",
            "-p", f"{cfg['console_port']}:9001",
            "-v", f"{cfg['volume_path']}:/data",
            "-e", f"MINIO_ROOT_USER={cfg['access_key']}",
            "-e", f"MINIO_ROOT_PASSWORD={cfg['secret_key']}",
            "--restart", "unless-stopped",
            cfg["image"],
            "server", "/data", "--console-address", ":9001"
        ]

def deploy_minio():
    MinIODeployer().run()

if __name__ == "__main__":
    deploy_minio()