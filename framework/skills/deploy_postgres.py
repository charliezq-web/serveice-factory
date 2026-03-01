# framework/skills/deploy_postgres.py
import os
from framework.core.base_deployer import BaseDeployer

class PostgresDeployer(BaseDeployer):
    def __init__(self):
        # 初始化父类，父类会自动解析 self.image (支持环境变量 POSTGRES_IMAGE)
        super().__init__("postgres")

    def get_service_config(self):
        # 优先从环境变量读取数据路径，如果没有则使用默认值
        # 建议在 global.env 中增加 POSTGRES_DATA_PATH 变量
        default_vol = r"D:\DockerData\postgres-global"
        vol_path = os.getenv("POSTGRES_DATA_PATH", default_vol)
        
        return {
            "container_name": "opencode-postgres-global",
            "port": os.getenv("DB_PORT", "5432"), # 使用 DB_PORT 或 POSTGRES_PORT
            # 不再需要手动获取 image，父类已解析好并会在 run() 中注入
            # 但为了 config 完整性，可以显式写上 self.image
            "image": self.image, 
            "volume_path": vol_path,
            "password": os.getenv("POSTGRES_PASSWORD", "admin123"),
            "user": os.getenv("POSTGRES_USER", "postgres"),
            "db_name": os.getenv("POSTGRES_DB", "opencode_db")
        }

    def _run_safety_checks(self, config):
        """重写预检：增加 PostgreSQL 特有的版本兼容性检查"""
        # 1. 调用父类的通用检查 (端口、卷)
        super()._run_safety_checks(config)
        
        # 2. 特有检查：版本兼容性
        print("🔍 正在检查数据库版本兼容性...")
        # 注意：确保 registry 中有 check_version_compatibility 方法
        # 如果没有，这段代码会报错，请确认 registry.py 已实现该方法
        if hasattr(self.registry, 'check_version_compatibility'):
            ok, msg = self.registry.check_version_compatibility("postgres", config['volume_path'])
            if not ok:
                print(f"⚠️ {msg}")
                confirm = input("⚠️ 确认要强制继续吗？(y/N): ")
                if confirm.lower() != 'y':
                    print("❌ 操作已取消。请先备份数据或升级现有容器。")
                    raise Exception("用户取消了版本不兼容的部署")
        else:
            print("   ℹ️ 跳过版本兼容性检查 (方法未定义)。")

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
            cfg["image"] # 使用动态解析的镜像版本
        ]
        return cmd

def deploy_postgres():
    PostgresDeployer().run()

if __name__ == "__main__":
    deploy_postgres()