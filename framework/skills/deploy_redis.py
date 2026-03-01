import os
from framework.core.base_deployer import BaseDeployer

class RedisDeployer(BaseDeployer):
    def __init__(self):
        # 初始化父类，自动解析 REDIS_IMAGE 环境变量
        super().__init__("redis")

    def get_service_config(self):
        return {
            "container_name": "opencode-redis-global", # 统一命名规范
            "port": os.getenv("REDIS_PORT", "6379"),
            # 使用父类解析好的动态镜像版本
            "image": self.image, 
            # 从环境变量读取路径，支持自定义
            "volume_path": os.getenv("REDIS_DATA_PATH", r"D:\DockerData\redis-data"),
            "password": os.getenv("REDIS_PASSWORD", "") # 空密码表示无需认证
        }

    def build_docker_cmd(self, cfg):
        # 基础命令
        cmd = [
            "docker", "run", "-d",
            "--name", cfg["container_name"],
            "--network", "opencode-network",
            "-p", f"{cfg['port']}:6379",
            "-v", f"{cfg['volume_path']}:/data",
            "--restart", "unless-stopped",
            cfg["image"],
            # 开启 AOF 持久化，确保数据不丢失
            "redis-server", 
            "--appendonly", "yes",
            "--maxmemory-policy", "allkeys-lru" # 推荐：内存满时自动淘汰旧数据
        ]
        
        # 如果配置了密码，追加认证参数
        if cfg["password"]:
            cmd.append(f"--requirepass={cfg['password']}")
            
        return cmd

def deploy_redis():
    RedisDeployer().run()

if __name__ == "__main__":
    deploy_redis()