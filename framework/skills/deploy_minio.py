# framework/skills/deploy_minio.py
import os
from framework.core.base_deployer import BaseDeployer

class MinIODeployer(BaseDeployer):
    def __init__(self):
        # 初始化父类，父类会自动解析 self.image (支持环境变量 MINIO_IMAGE)
        super().__init__("minio")

    def get_service_config(self):
        api_port = os.getenv("MINIO_API_PORT", "9000")
        console_port = os.getenv("MINIO_CONSOLE_PORT", "9001")
        
        # 从环境变量读取数据路径，如果没有则使用默认值
        # 建议在 global.env 中增加 MINIO_DATA_PATH
        default_vol = r"D:\DockerData\minio-data"
        vol_path = os.getenv("MINIO_DATA_PATH", default_vol)

        return {
            "container_name": "opencode-minio-global", # 统一命名规范
            "port": api_port,
            "console_port": console_port,
            # 使用父类解析好的动态镜像版本
            "image": self.image, 
            "volume_path": vol_path,
            "access_key": os.getenv("MINIO_ACCESS_KEY", "minioadmin"),
            "secret_key": os.getenv("MINIO_SECRET_KEY", "minioadmin"),
            "url": f"http://localhost:{api_port}",
            "console_url": f"http://localhost:{console_port}"
        }

    def build_docker_cmd(self, cfg):
        cmd = [
            "docker", "run", "-d",
            "--name", cfg["container_name"],
            "--network", "opencode-network",
            "-p", f"{cfg['port']}:9000",
            "-p", f"{cfg['console_port']}:9001",
            "-v", f"{cfg['volume_path']}:/data",
            "-e", f"MINIO_ROOT_USER={cfg['access_key']}",
            "-e", f"MINIO_ROOT_PASSWORD={cfg['secret_key']}",
            "--restart", "unless-stopped",
            cfg["image"], # 使用动态解析的镜像
            "server", "/data", "--console-address", ":9001"
        ]
        return cmd

def deploy_minio():
    MinIODeployer().run()

if __name__ == "__main__":
    deploy_minio()