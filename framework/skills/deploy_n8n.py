# framework/skills/deploy_n8n.py
import os
import sys
import subprocess
import json
from dotenv import load_dotenv

# 继承基类以复用部分逻辑，但 n8n 需要高度自定义
from framework.core.base_deployer import BaseDeployer
from framework.core.registry import ServiceRegistry

class N8NDeployer(BaseDeployer):
    def __init__(self):
        super().__init__("n8n")
        # n8n 需要额外加载 state.json 来检测依赖
        self.state_path = os.path.join(self.root_dir, "config", "state.json")

    def get_service_config(self):
        return {
            "container_name": "opencode-n8n-global",
            "port": os.getenv("N8N_PORT", "5678"),
            "image": self.image, # 使用动态解析的镜像
            "volume_path": os.getenv("N8N_DATA_PATH", r"D:\DockerData\n8n"),
            "basic_auth_user": os.getenv("N8N_BASIC_AUTH_USER", "admin"),
            "basic_auth_password": os.getenv("N8N_PASSWORD", "admin"),
            "db_type": os.getenv("DB_TYPE", "postgresdb"),
            "db_name": os.getenv("DB_NAME", "n8n_db"),
            "db_user": os.getenv("DB_USER", "postgres"),
            "db_password": os.getenv("DB_PASSWORD") or os.getenv("POSTGRES_PASSWORD", "postgres")
        }

    def _ensure_database_exists(self, cfg):
        """特化逻辑：确保 Postgres 数据库存在"""
        if cfg.get('db_type') != 'postgresdb':
            return
            
        pg_container = "opencode-postgres-global"
        db_name = cfg['db_name']
        db_user = cfg['db_user']
        
        print(f"   🔍 检查并确保数据库 '{db_name}' 存在...")
        try:
            # 尝试创建数据库 (IF NOT EXISTS 语法更安全)
            create_sql = f"CREATE DATABASE {db_name} OWNER {db_user};"
            cmd = [
                "docker", "exec", "-i", pg_container, "psql",
                "-U", db_user, "-d", "postgres", "-c", create_sql
            ]
            res = subprocess.run(cmd, capture_output=True, text=True)
            
            if "already exists" in res.stderr or "already exists" in res.stdout:
                print(f"   ℹ️ 数据库 '{db_name}' 已存在。")
            elif res.returncode == 0:
                print(f"   ✅ 数据库 '{db_name}' 创建成功！")
            else:
                # 忽略非致命错误
                if "already exists" not in res.stderr:
                    print(f"   ⚠️ 建库响应：{res.stderr.strip()[:50]}...")
        except Exception as e:
            print(f"   ⚠️ 自动建库失败：{e} (请手动检查)")

    def build_docker_cmd(self, cfg):
        """构建复杂的 n8n 启动命令，包含智能依赖注入"""
        
        # 1. 基础环境变量
        env_vars = [
            "-e", "N8N_BASIC_AUTH_ACTIVE=true",
            "-e", f"N8N_BASIC_AUTH_USER={cfg['basic_auth_user']}",
            "-e", f"N8N_BASIC_AUTH_PASSWORD={cfg['basic_auth_password']}",
            "--add-host", "host.docker.internal:host-gateway",
            "-e", "OLLAMA_HOST=http://host.docker.internal:11434", # 预设 Ollama
            "-e", "N8N_DIAGRAMS_ENABLED=true",
            "-e", "N8N_USER_FOLDER=/home/node/.n8n"
        ]

        # 2. 智能检测依赖 (读取 state.json)
        services_state = {}
        if os.path.exists(self.state_path):
            with open(self.state_path, 'r', encoding='utf-8') as f:
                state_data = json.load(f)
                services_state = state_data.get("services", {})

        # -- 关联 PostgreSQL --
        if "postgres" in services_state:
            pg = services_state["postgres"]
            pg_host = pg.get("container_name", "opencode-postgres-global")
            
            # 先确保库存在
            self._ensure_database_exists(cfg)
            
            env_vars.extend([
                "-e", "DB_TYPE=postgresdb",
                "-e", f"DB_POSTGRESDB_HOST={pg_host}",
                "-e", "DB_POSTGRESDB_PORT=5432",
                "-e", f"DB_POSTGRESDB_USER={cfg['db_user']}",
                "-e", f"DB_POSTGRESDB_PASSWORD={cfg['db_password']}",
                "-e", f"DB_POSTGRESDB_DATABASE={cfg['db_name']}"
            ])
            print(f"   ✅ 已关联 PostgreSQL: {pg_host}/{cfg['db_name']}")
        else:
            print("   ⚠️ 未检测到 PostgreSQL，将使用 SQLite 模式 (数据保存在卷内)")

        # -- 关联 ChromaDB --
        if "chromadb" in services_state:
            chroma = services_state["chromadb"]
            c_host = chroma.get("container_name", "opencode-chromadb-global")
            c_port = chroma.get("port", "8000")
            env_vars.extend([
                "-e", "N8N_VECTOR_STORE_PROVIDER=chroma",
                "-e", f"N8N_VECTOR_STORE_CHROMA_URL=http://{c_host}:{c_port}"
            ])
            print(f"   ✅ 已关联 ChromaDB: http://{c_host}:{c_port}")

        # -- 关联 MinIO --
        if "minio" in services_state:
            minio = services_state["minio"]
            m_host = minio.get("container_name", "opencode-minio-global")
            env_vars.extend([
                "-e", "N8N_STORAGE_TYPE=s3",
                "-e", f"N8N_S3_ENDPOINT=http://{m_host}:9000",
                "-e", f"N8N_S3_ACCESS_KEY_ID={os.getenv('MINIO_ACCESS_KEY', 'minioadmin')}",
                "-e", f"N8N_S3_SECRET_ACCESS_KEY={os.getenv('MINIO_SECRET_KEY', 'minioadmin')}",
                "-e", "N8N_S3_BUCKET=n8n-data",
                "-e", "N8N_S3_REGION=us-east-1" # MinIO 默认区域
            ])
            print(f"   ✅ 已关联 MinIO: http://{m_host}:9000")

        # -- 关联 Redis --
        if "redis" in services_state:
            redis = services_state["redis"]
            r_host = redis.get("container_name", "opencode-redis-global")
            r_pass = os.getenv("REDIS_PASSWORD", "")
            env_vars.extend([
                "-e", "N8N_QUEUE_MODE=redis",
                "-e", f"N8N_REDIS_HOST={r_host}",
                "-e", "N8N_REDIS_PORT=6379"
            ])
            if r_pass:
                env_vars.extend(["-e", f"N8N_REDIS_PASSWORD={r_pass}"])
            print(f"   ✅ 已关联 Redis: {r_host}:6379")

        # 3. 组装最终命令
        cmd = [
            "docker", "run", "-d",
            "--name", cfg["container_name"],
            "--network", "opencode-network",
            "-p", f"{cfg['port']}:5678",
            "-v", f"{cfg['volume_path']}:/home/node/.n8n",
            *env_vars,
            "--restart", "unless-stopped",
            cfg["image"]
        ]
        return cmd

    def run(self):
        """重写 run 方法，插入特有的建库逻辑顺序"""
        print(f"🚀 正在部署 n8n (智能工作流引擎)...")
        
        # 1. 获取配置
        try:
            config = self.get_service_config()
            config['image'] = self.image # 强制注入动态镜像
        except Exception as e:
            print(f"❌ 获取配置失败：{e}")
            return

        # 2. 预检 (端口、卷)
        self._run_safety_checks(config)
        
        # 3. 生成文档
        self._generate_docs(config)
        
        # 4. 清理旧容器
        self._cleanup_old_container(config['container_name'])
        
        # 5. 确保网络
        self._ensure_network()
        
        # 6. 启动 (build_docker_cmd 内部会自动处理依赖检测和建库)
        try:
            docker_cmd = self.build_docker_cmd(config)
            self._start_container(docker_cmd, config)
            
            # 7. 注册
            self.registry.register_service("n8n", config)
            print(f"✅ n8n 部署完成！访问地址：http://localhost:{config['port']}")
            
            self.registry.suggest_obsolete_images("n8n", config['image'])
        except Exception as e:
            print(f"❌ 启动失败：{e}")

def deploy_n8n():
    N8NDeployer().run()

if __name__ == "__main__":
    deploy_n8n()