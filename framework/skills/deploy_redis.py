import os
from framework.core.base_deployer import BaseDeployer

class RedisDeployer(BaseDeployer):
    def __init__(self):
        super().__init__("redis")

    def get_service_config(self):
        return {
            "container_name": "opencode-redis",
            "port": os.getenv("REDIS_PORT", "6379"),
            "image": self.registry.get_recommended_image("redis"),
            "volume_path": r"D:\DockerData\redis-data",
            "password": os.getenv("REDIS_PASSWORD", "")
        }

    def build_docker_cmd(self, cfg):
        cmd = [
            "docker", "run", "-d",
            "--name", cfg["container_name"],
            "--network", "opencode-network", # 基类保证了网络存在，这里直接用
            "-p", f"{cfg['port']}:6379",
            "-v", f"{cfg['volume_path']}:/data",
            "--restart", "unless-stopped",
            cfg["image"],
            "redis-server", "--appendonly", "yes"
        ]
        if cfg["password"]:
            cmd.append(f"--requirepass={cfg['password']}")
        return cmd
    
def deploy_redis():
    RedisDeployer().run()

if __name__ == "__main__":
    RedisDeployer().run()