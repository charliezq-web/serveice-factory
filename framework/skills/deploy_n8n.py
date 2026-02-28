import os
import sys
import subprocess
import json
from dotenv import load_dotenv

from framework.roles.devops_engineer import DevOpsEngineer
from framework.core.doc_generator import generate_service_doc
from framework.core.registry import ServiceRegistry

def deploy_n8n():
    print("🚀 正在初始化 DevOps 工程师角色...")
    try:
        engineer = DevOpsEngineer()
    except Exception as e:
        print(f"⚠️ 角色初始化警告：{e}")
        engineer = None

    current_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.abspath(os.path.join(current_dir, "..", ".."))
    
    registry = ServiceRegistry(root_dir)
    env_path = os.path.join(root_dir, "config", "global.env")
    
    if not os.path.exists(env_path):
        print(f"❌ 未找到全局配置文件：{env_path}")
        return
    load_dotenv(env_path)

    # 1. 获取配置
    n8n_port = os.getenv("N8N_PORT", "5678")
    container_name = "opencode-n8n"
    host_volume_path = r"D:\DockerData\n8n" 
    
    recommended_image = registry.get_recommended_image("n8n")
    print(f"📦 框架推荐使用镜像：{recommended_image}")

    os.makedirs(host_volume_path, exist_ok=True)
    print(f"📂 数据持久化路径：{host_volume_path}")

    # ==========================================
    # 安全预检
    # ==========================================
    print("🛡️ 正在执行安全预检...")
    ok, msg = registry.check_port_conflict(n8n_port, "n8n")
    if not ok and "其他进程" in msg:
        print(msg)
    
    # 2. 生成文档
    print("📝 正在生成服务操作手册...")
    config_info = {
        "container_name": container_name,
        "port": n8n_port,
        "volume_path": host_volume_path,
        "image": recommended_image,
        "url": f"http://localhost:{n8n_port}"
    }
    try:
        generate_service_doc("n8n", config_info)
    except Exception as e:
        print(f"⚠️ 文档生成失败：{e}")

    # 3. 清理旧容器
    print("🔍 查找并清理旧 n8n 容器...")
    old_container_id = None
    try:
        res = subprocess.run(["docker", "ps", "-a", "-q", "-f", f"name={container_name}"], capture_output=True, text=True)
        if res.stdout.strip():
            old_container_id = res.stdout.strip()
    except: pass
    
    if not old_container_id:
        try:
            res = subprocess.run(["docker", "ps", "-a", "-q", "-f", "name=n8n"], capture_output=True, text=True)
            if res.stdout.strip():
                ids = res.stdout.strip().split('\n')
                for cid in ids:
                    name_res = subprocess.run(["docker", "inspect", cid, "--format", "{{.Name}}"], capture_output=True, text=True)
                    if "n8n" in name_res.stdout and "opencode-n8n" not in name_res.stdout:
                         print(f"   发现旧容器：{name_res.stdout.strip()} ({cid})")
                         old_container_id = cid
                         break
        except: pass

    if old_container_id:
        print(f"⚠️ 发现旧容器，正在停止并移除...")
        subprocess.run(["docker", "stop", old_container_id], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["docker", "rm", old_container_id], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("   ✅ 旧容器已清理。")
    else:
        print("   ✅ 未发现冲突的旧容器。")

    # ==========================================
    # 【新增】4. 智能依赖检测与配置注入
    # ==========================================
    print("🔗 正在智能检测并关联依赖服务...")
    
    state_path = os.path.join(root_dir, "config", "state.json")
    services_state = {}
    if os.path.exists(state_path):
        with open(state_path, 'r', encoding='utf-8') as f:
            state_data = json.load(f)
            services_state = state_data.get("services", {})
    
    env_vars = [
        "-e", "N8N_BASIC_AUTH_ACTIVE=true",
        "-e", "N8N_BASIC_AUTH_USER=admin",
        "-e", f"N8N_BASIC_AUTH_PASSWORD={os.getenv('N8N_PASSWORD', 'admin')}",
        "--add-host", "host.docker.internal:host-gateway"
    ]

    # 1. 关联 PostgreSQL (核心依赖)
    if "postgres" in services_state:
        pg = services_state["postgres"]
        pg_host = pg.get("container_name", "opencode-postgres-global")
        pg_user = os.getenv("DB_USER", "postgres")
        pg_pass = os.getenv("DB_PASSWORD") or os.getenv("POSTGRES_PASSWORD", "postgres")
        pg_db = os.getenv("DB_NAME", "n8n_db") # 默认改为 n8n_db
        
        # --- 自动确保数据库存在 ---
        print(f"   🔍 检查并确保数据库 '{pg_db}' 存在...")
        try:
            # 连接到默认的 'postgres' 库来执行创建命令
            create_sql = f"SELECT 1 FROM pg_database WHERE datname = '{pg_db}';"
            check_cmd = [
                "docker", "exec", "-i", "opencode-postgres-global", "psql",
                "-U", pg_user, "-d", "postgres", "-c", create_sql
            ]
            # 尝试创建 (IF NOT EXISTS 兼容性好)
            create_cmd = [
                "docker", "exec", "-i", "opencode-postgres-global", "psql",
                "-U", pg_user, "-d", "postgres", "-c", 
                f"CREATE DATABASE {pg_db} OWNER {pg_user};",
                "-c", f"GRANT ALL PRIVILEGES ON DATABASE {pg_db} TO {pg_user};"
            ]
            
            res = subprocess.run(create_cmd, capture_output=True, text=True)
            if "already exists" in res.stderr:
                print(f"   ℹ️ 数据库 '{pg_db}' 已存在，跳过创建。")
            elif res.returncode == 0:
                print(f"   ✅ 数据库 '{pg_db}' 创建成功！")
            else:
                # 忽略一些非致命错误，或者打印警告
                if "already exists" not in res.stderr:
                    print(f"   ⚠️ 创建数据库时收到响应：{res.stderr.strip()[:50]}... (通常可忽略)")
        except Exception as e:
            print(f"   ⚠️ 自动建库失败：{e} (请手动确认数据库是否存在)")
        # --- 【新增核心逻辑】结束 ---

        env_vars.extend([
            "-e", "DB_TYPE=postgresdb",
            "-e", f"DB_POSTGRESDB_HOST={pg_host}",
            "-e", "DB_POSTGRESDB_PORT=5432",
            "-e", f"DB_POSTGRESDB_USER={pg_user}",
            "-e", f"DB_POSTGRESDB_PASSWORD={pg_pass}",
            "-e", f"DB_POSTGRESDB_DATABASE={pg_db}" # 使用动态库名
        ])
        print(f"   ✅ 已自动关联 PostgreSQL: {pg_host}:5432/{pg_db}")
    else:
        print("   ⚠️ 未检测到 PostgreSQL，n8n 将使用 SQLite 模式")

    # 2. 关联 ChromaDB (可选)
    if "chromadb" in services_state:
        chroma = services_state["chromadb"]
        chroma_host = chroma.get("container_name", "opencode-chromadb")
        chroma_port = chroma.get("port", "8000")
        env_vars.extend([
            "-e", f"N8N_VECTOR_STORE_PROVIDER=chroma",
            "-e", f"N8N_VECTOR_STORE_CHROMA_URL=http://{chroma_host}:{chroma_port}"
        ])
        print(f"   ✅ 已自动关联 ChromaDB: http://{chroma_host}:{chroma_port}")

    # 3. 关联 MinIO (可选)
    if "minio" in services_state:
        minio_svc = services_state["minio"]
        minio_host = minio_svc.get("container_name", "opencode-minio")
        access_key = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
        secret_key = os.getenv("MINIO_SECRET_KEY", "minioadmin")
        env_vars.extend([
            "-e", f"S3_ENDPOINT=http://{minio_host}:9000",
            "-e", f"S3_ACCESS_KEY_ID={access_key}",
            "-e", f"S3_SECRET_ACCESS_KEY={secret_key}",
            "-e", "S3_BUCKET=n8n-data"
        ])
        print(f"   ✅ 已自动关联 MinIO: http://{minio_host}:9000")

    # 4. 关联 Redis (可选)
    if "redis" in services_state:
        redis_svc = services_state["redis"]
        redis_host = redis_svc.get("container_name", "opencode-redis")
        redis_pass = os.getenv("REDIS_PASSWORD", "")
        env_vars.extend([
            "-e", "N8N_QUEUE_MODE=redis",
            "-e", f"N8N_REDIS_HOST={redis_host}",
            "-e", "N8N_REDIS_PORT=6379"
        ])
        if redis_pass:
            env_vars.extend(["-e", f"N8N_REDIS_PASSWORD={redis_pass}"])
        print(f"   ✅ 已自动关联 Redis: {redis_host}:6379")

    # 5. 关联本地 Ollama
    env_vars.extend(["-e", "OLLAMA_HOST=http://host.docker.internal:11434"])
    print("   ✅ 已预设本地 Ollama 连接地址")

    # ==========================================
    # 6. 构建并执行启动命令
    # ==========================================
    
    # 确保统一网络存在
    print("🌐 正在检查并创建统一网络 (opencode-network)...")
    try:
        subprocess.run(
            ["docker", "network", "inspect", "opencode-network"], 
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
        )
        print("   ℹ️ 网络 opencode-network 已存在。")
    except subprocess.CalledProcessError:
        print("   🆕 网络不存在，正在创建...")
        subprocess.run(
            ["docker", "network", "create", "opencode-network"], 
            check=True
        )
        print("   ✅ 网络创建成功。")

    # 构建最终启动命令
    docker_cmd = [
        "docker", "run", "-d",
        "--name", container_name,
        "--network", "opencode-network",
        "-p", f"{n8n_port}:5678",
        "-v", f"{host_volume_path}:/home/node/.n8n",
        *env_vars, 
        "--restart", "unless-stopped",
        recommended_image
    ]
    
    print(f"🐳 正在启动 n8n ({recommended_image}) ...")
    try:
        subprocess.run(docker_cmd, check=True)
        print("✅ n8n 部署成功！")
        
        registry.register_service("n8n", config_info)
        
        print(f"💡 访问地址：http://localhost:{n8n_port}")
        print(f"💡 提示：登录后可在设置中验证数据库连接，或直接使用 Chroma/S3 节点。")
        
        registry.suggest_obsolete_images("n8n", recommended_image)
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 部署失败：{e}")

if __name__ == "__main__":
    deploy_n8n()