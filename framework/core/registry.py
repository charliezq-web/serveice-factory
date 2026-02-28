import os
import json
import socket
from datetime import datetime
from dotenv import load_dotenv

# 定义推荐版本白名单 (框架的“记忆”)
# 这里存储经过验证的、稳定的版本。未来可以通过 AI 联网更新这个列表。
RECOMMENDED_VERSIONS = {
    "postgres": "postgres:16.1-alpine",
    "n8n": "n8nio/n8n:latest", 
    "redis": "redis:7.2-alpine",
    "open-webui": "ghcr.io/open-webui/open-webui:main",
    "mysql": "mysql:8.0.35",
    "minio": "minio/minio:RELEASE.2023-12-20T01-00-02Z",
    "chromadb": "chromadb/chroma:0.5.20",
    "nginx-proxy-manager": "jc21/nginx-proxy-manager:latest", 

}

STATE_FILE = "config/state.json"

class ServiceRegistry:
    def __init__(self, root_dir):
        self.root_dir = root_dir
        self.env_path = os.path.join(root_dir, "config", "global.env")
        self.state_path = os.path.join(root_dir, STATE_FILE)
        self.state = self._load_state()
        load_dotenv(self.env_path)

    def _load_state(self):
        """加载历史状态记录"""
        if os.path.exists(self.state_path):
            with open(self.state_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"services": {}}

    def save_state(self):
        """保存当前状态到文件"""
        os.makedirs(os.path.dirname(self.state_path), exist_ok=True)
        with open(self.state_path, 'w', encoding='utf-8') as f:
            json.dump(self.state, f, indent=4, ensure_ascii=False)

    def get_recommended_image(self, service_name):
        """获取推荐的安全镜像版本"""
        return RECOMMENDED_VERSIONS.get(service_name, f"{service_name}:latest")

    def check_port_conflict(self, port, service_name):
        """检查端口是否被占用"""
        # 1. 检查 global.env 中是否有其他服务占用了该端口
        for svc, info in self.state.get("services", {}).items():
            if svc != service_name and str(info.get("port")) == str(port):
                return False, f"❌ 端口冲突：服务 '{svc}' 已经占用了端口 {port}"
        
        # 2. 检查操作系统层面端口是否被占用
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        try:
            result = sock.connect_ex(('127.0.0.1', int(port)))
            if result == 0:
                # 端口被占用，但可能是我们自己之前的容器（还没删），这种情况允许
                # 这里简化处理，只要被占用就报警，具体由部署脚本判断是否是自身
                return False, f"⚠️ 系统端口警告：端口 {port} 已被其他进程占用"
        except Exception:
            pass
        finally:
            sock.close()
        
        return True, "OK"

    def check_data_volume_conflict(self, volume_path, service_name):
        """检查数据目录是否被其他服务挂载"""
        for svc, info in self.state.get("services", {}).items():
            if svc != service_name and info.get("volume_path") == volume_path:
                return False, f"❌ 数据目录冲突：服务 '{svc}' 正在使用目录 {volume_path}"
        return True, "OK"

    def check_version_compatibility(self, service_name, volume_path):
        """
        【高级功能】检查版本兼容性
        如果数据目录存在，但新版本跨度太大，发出警告
        (简化版：仅记录当前版本，复杂检测需读取数据文件头，此处预留接口)
        """
        if os.path.exists(volume_path):
            # 如果目录下有文件，说明是旧数据
            files = os.listdir(volume_path)
            if files:
                last_version = self.state.get("services", {}).get(service_name, {}).get("image_version")
                current_rec = self.get_recommended_image(service_name)
                
                if last_version and last_version != current_rec:
                    # 简单字符串比较，实际应解析语义化版本
                    if "postgres" in service_name:
                        # 针对 Postgres 的特殊逻辑示例
                        old_ver = last_version.split(":")[1].split("-")[0] # e.g., 15.2
                        new_ver = current_rec.split(":")[1].split("-")[0] # e.g., 16.1
                        
                        old_major = old_ver.split(".")[0]
                        new_major = new_ver.split(".")[0]
                        
                        if old_major != new_major:
                            return False, f"🚨 严重警告：检测到跨大版本升级 ({old_ver} -> {new_ver})！PostgreSQL 不支持直接挂载升级，可能导致数据损坏。请先备份数据或查阅迁移手册。"
        
        return True, "OK"

    def register_service(self, service_name, config_info):
        """部署成功后，注册服务信息"""
        if "services" not in self.state:
            self.state["services"] = {}
        
        self.state["services"][service_name] = {
            "name": service_name,
            "image_version": config_info.get("image"),
            "port": config_info.get("port"),
            "volume_path": config_info.get("volume_path"),
            "container_name": config_info.get("container_name"),
            "last_updated": datetime.now().isoformat(),
            "status": "running"
        }
        self.save_state()
        print(f"📝 服务信息已注册到 {self.state_path}")

    def suggest_obsolete_images(self, service_name, current_image):
        """
        检测并建议删除该服务过时的镜像
        """
        import subprocess
        import json
        
        # 1. 解析当前镜像名 (例如从 'redis:7.2-alpine' 提取 'redis')
        repo_name = current_image.split(':')[0]
        
        print(f"\n🧹 正在检查 {service_name} 的过时镜像...")
        
        try:
            # 2. 获取本地所有该仓库的镜像详情
            # 使用 docker images --format json 获取结构化数据
            cmd = ["docker", "images", repo_name, "--format", "{{.Repository}}:{{.Tag}}\t{{.ID}}\t{{.Size}}"]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            
            if not result.stdout.strip():
                print("   ✅ 未发现其他版本镜像。")
                return []

            obsolete_list = []
            lines = result.stdout.strip().split('\n')
            
            for line in lines:
                parts = line.split('\t')
                if len(parts) < 3:
                    continue
                img_tag, img_id, img_size = parts[0], parts[1], parts[2]
                
                # 3. 判断逻辑
                # 如果标签完全一致，跳过（这是刚下的新版）
                if img_tag == current_image:
                    continue
                
                # 检查该镜像是否被任何容器（包括停止的）使用
                check_cmd = ["docker", "ps", "-a", "-q", "-f", f"ancestor={img_id}"]
                container_check = subprocess.run(check_cmd, capture_output=True, text=True)
                
                if not container_check.stdout.strip():
                    # 没有被任何容器使用 -> 是孤儿/旧版本
                    obsolete_list.append({"tag": img_tag, "id": img_id, "size": img_size})
            
            # 4. 输出建议
            if obsolete_list:
                print(f"   ⚠️ 发现 {len(obsolete_list)} 个过时/未使用的镜像:")
                for item in obsolete_list:
                    print(f"      - {item['tag']} (ID: {item['id'][:12]}, 大小: {item['size']})")
                
                print(f"   💡 建议运行以下命令清理 (可释放空间):")
                ids_to_rm = " ".join([item['id'] for item in obsolete_list])
                print(f"      docker rmi {ids_to_rm}")
                return obsolete_list
            else:
                print("   ✅ 所有本地镜像均为当前使用版本或被其他容器占用，无需清理。")
                return []

        except Exception as e:
            print(f"   ⚠️ 检查镜像时出错: {e}")
            return []    

    def unregister_service(self, service_name):
        """服务移除时，更新状态"""
        if service_name in self.state.get("services", {}):
            self.state["services"][service_name]["status"] = "stopped"
            self.state["services"][service_name]["last_updated"] = datetime.now().isoformat()
            self.save_state()