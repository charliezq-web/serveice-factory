import os
import sys
import argparse
import socket
import requests
from dotenv import load_dotenv

# --- 颜色定义 (让输出更清晰) ---
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_status(service, status, message=""):
    """打印状态行"""
    icon = "✅" if status else "❌"
    color = Colors.GREEN if status else Colors.RED
    result_text = "正常" if status else "异常"
    print(f"{color}{icon} [{service}] {result_text}{Colors.END}", end="")
    if message:
        # 截断过长的错误信息，保持美观
        short_msg = message[:60] + "..." if len(message) > 60 else message
        print(f" - {short_msg}")
    else:
        print()

def check_port(host, port, timeout=3):
    """通用 TCP 端口检查"""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True, ""
    except Exception as e:
        return False, str(e)

def check_http(url, timeout=5):
    """通用 HTTP 接口检查"""
    try:
        # 禁用 SSL 验证以防本地自签名证书报错
        resp = requests.get(url, timeout=timeout, verify=False)
        if resp.status_code < 500:
            return True, f"Status: {resp.status_code}"
        return False, f"Status: {resp.status_code}"
    except Exception as e:
        return False, str(e)

def check_postgres(host, port, user, password, dbname, timeout=5):
    """PostgreSQL 连接检查"""
    try:
        import psycopg2
        # 尝试连接
        conn = psycopg2.connect(
            host=host, 
            port=port, 
            user=user, 
            password=password, 
            database=dbname, 
            connect_timeout=timeout
        )
        conn.close()
        return True, ""
    except ImportError:
        return False, "缺少库: 请运行 'pip install psycopg2-binary'"
    except Exception as e:
        return False, str(e)

def check_redis(host, port, password="", timeout=5):
    """Redis 连接检查"""
    try:
        import redis
        r = redis.Redis(host=host, port=port, password=password if password else None, socket_timeout=timeout)
        r.ping()
        return True, ""
    except ImportError:
        return False, "缺少库: 请运行 'pip install redis'"
    except Exception as e:
        return False, str(e)

def check_minio(endpoint, access_key, secret_key, timeout=5):
    """MinIO 连接检查"""
    try:
        from minio import Minio
        client = Minio(
            endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=False # 本地通常不用 HTTPS
        )
        client.list_buckets()
        return True, ""
    except ImportError:
        return False, "缺少库: 请运行 'pip install minio'"
    except Exception as e:
        return False, str(e)

def main():
    # 1. 定位并加载环境变量
    # 脚本路径: framework/utils/health_check.py
    # 目标路径: config/global.env (在根目录下)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.abspath(os.path.join(script_dir, "..", ".."))
    env_file = os.path.join(root_dir, "config", "global.env")
    
    if not os.path.exists(env_file):
        print(f"{Colors.RED}❌ 错误：找不到配置文件 {env_file}{Colors.END}")
        print("请确保 config/global.env 存在。")
        sys.exit(1)
    
    load_dotenv(env_file)

    # 2. 解析命令行参数
    parser = argparse.ArgumentParser(description="OpenCode Factory 服务健康检查工具")
    parser.add_argument('--services', type=str, default=None, 
                        help="逗号分隔的服务列表 (例如: postgres,redis,ollama)。不填则检查所有已知服务。")
    args = parser.parse_args()

    # 3. 定义所有可用检查器 (从 global.env 读取配置)
    # 注意：DB_HOST 在容器网络中可能是容器名，但在本机运行脚本时，通常需映射为 localhost
    # 如果 global.env 中 DB_HOST 写的是 'opencode-postgres-global'，我们需要智能替换为 'localhost'
    db_host_raw = os.getenv('DB_HOST', 'localhost')
    db_host = 'localhost' if db_host_raw not in ['127.0.0.1', 'localhost'] else db_host_raw

    all_services = {
        'postgres': lambda: check_postgres(
            db_host, 
            int(os.getenv('DB_PORT', 5432)), 
            os.getenv('POSTGRES_USER', 'postgres'), 
            os.getenv('POSTGRES_PASSWORD', ''), 
            os.getenv('POSTGRES_DB', 'postgres')
        ),
        'redis': lambda: check_redis(
            'localhost', 
            int(os.getenv('REDIS_PORT', 6379)), 
            os.getenv('REDIS_PASSWORD', '')
        ),
        'ollama': lambda: check_http(f"http://localhost:{os.getenv('OLLAMA_PORT', 11434)}/api/tags"),
        'chromadb': lambda: check_http(f"http://localhost:{os.getenv('CHROMA_PORT', 8000)}/api/v1"),
        'minio': lambda: check_minio(
            f"localhost:{os.getenv('MINIO_API_PORT', 9000)}",
            os.getenv('MINIO_ACCESS_KEY', 'minioadmin'),
            os.getenv('MINIO_SECRET_KEY', 'minioadmin')
        ),
        'n8n': lambda: check_http(f"http://localhost:{os.getenv('N8N_URL', 'http://localhost:5678').split(':')[-1].split('/')[0]}/healthz"),
        'webui': lambda: check_http(f"http://localhost:{os.getenv('OPEN_WEBUI_PORT', 3000)}"),
        'npm': lambda: check_http(f"http://localhost:{os.getenv('NPM_ADMIN_PORT', 81)}")
    }

    # 4. 确定要检查的服务列表
    if args.services:
        target_services = [s.strip().lower() for s in args.services.split(',')]
        valid_services = {k: v for k, v in all_services.items() if k in target_services}
        invalid_services = set(target_services) - set(valid_services.keys())
        if invalid_services:
            print(f"{Colors.YELLOW}⚠️ 警告：未知服务名称 {invalid_services} (可选: {list(all_services.keys())}){Colors.END}")
    else:
        valid_services = all_services

    if not valid_services:
        print("没有要检查的有效服务。")
        sys.exit(0)

    # 5. 执行检查
    print(f"\n{Colors.BLUE}🏭 OpenCode Factory - 服务健康检查{Colors.END}")
    print(f"配置文件：{env_file}")
    print(f"检查目标：{', '.join(valid_services.keys())}")
    print("-" * 50)

    failed_count = 0
    for name, check_func in valid_services.items():
        success, msg = check_func()
        print_status(name.upper(), success, msg)
        if not success:
            failed_count += 1

    print("-" * 50)
    if failed_count == 0:
        print(f"{Colors.GREEN}🎉 所有检查通过！({len(valid_services)} 个服务){Colors.END}")
        sys.exit(0)
    else:
        print(f"{Colors.RED}⚠️ 部分服务异常：{failed_count}/{len(valid_services)}{Colors.END}")
        print("提示：请检查 Docker 容器是否运行，或端口是否冲突。")
        sys.exit(1)

if __name__ == "__main__":
    main()