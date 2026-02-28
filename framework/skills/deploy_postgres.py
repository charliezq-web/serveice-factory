# skills/deploy_postgres.py
import os
from framework.core.base_deployer import BaseDeployer

class PostgresDeployer(BaseDeployer):
    def __init__(self):
        super().__init__("postgres")

    def get_service_config(self):
        return {
            "container_name": "opencode-postgres-global",
            "port": os.getenv("POSTGRES_PORT", "5432"),
            "image": self.registry.get_recommended_image("postgres"),
            "volume_path": r"D:\DockerData\postgres-global",
            "password": os.getenv("POSTGRES_PASSWORD", "opencode_factory_dev"),
            "user": "postgres",
            "db_name": os.getenv("POSTGRES_DB", "postgres")
        }

    def _run_safety_checks(self, config):
        """重写预检：增加 PostgreSQL 特有的版本兼容性检查"""
        # 1. 调用父类的通用检查 (端口、卷)
        super()._run_safety_checks(config)
        
        # 2. 特有检查：版本兼容性
        print("🔍 正在检查数据库版本兼容性...")
        ok, msg = self.registry.check_version_compatibility("postgres", config['volume_path'])
        if not ok:
            print(f"⚠️ {msg}")
            confirm = input("⚠️ 确认要强制继续吗？(y/N): ")
            if confirm.lower() != 'y':
                print("❌ 操作已取消。请先备份数据。")
                # 这里可以通过抛异常或设置标志位来阻止后续运行
                # 简单起见，我们抛出一个异常中断 run() 流程
                raise Exception("用户取消了版本不兼容的部署")

    def build_docker_cmd(self, cfg):
        cmd = [
            "docker", "run", "-d",
            "--name", cfg["container_name"],
            "--network", "opencode-network",
            "-e", f"POSTGRES_PASSWORD={cfg['password']}",
            "-e", f"POSTGRES_USER={cfg['user']}",
            "-e", f"POSTGRES_DB={cfg['db_name']}",
            "-p", f"{cfg['port']}:5432",
            "-v", f"{cfg['volume_path']}:/var/lib/postgresql/data",
            "--restart", "unless-stopped",
            cfg["image"]
        ]
        return cmd

def deploy_postgres():
    PostgresDeployer().run()

if __name__ == "__main__":
    deploy_postgres()