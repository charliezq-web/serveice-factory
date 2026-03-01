import os
from framework.core.base_deployer import BaseDeployer

class NginxPMDeployer(BaseDeployer):
    def __init__(self):
        # 【关键】使用短名称 "npm"，这样框架会自动查找 NPM_IMAGE 环境变量
        # 如果使用 "nginx-proxy-manager"，环境变量名会包含非法字符 '-'
        super().__init__("npm")

    def get_service_config(self):
        http_port = os.getenv("NPM_HTTP_PORT", "80")
        https_port = os.getenv("NPM_HTTPS_PORT", "443")
        admin_port = os.getenv("NPM_ADMIN_PORT", "81")
        
        return {
            "container_name": "opencode-npm-global", # 统一命名规范
            "http_port": http_port,
            "https_port": https_port,
            "admin_port": admin_port,
            # 使用父类解析好的动态镜像版本
            "image": self.image, 
            "data_volume": os.getenv("NPM_DATA_PATH", r"D:\DockerData\npm-data"),
            "le_volume": os.getenv("NPM_LETS_ENCRYPT_PATH", r"D:\DockerData\npm-le"),
            "url": f"http://localhost:{admin_port}"
        }

    def _run_safety_checks(self, config):
        """重写预检：检查 NPM 特有的三个端口"""
        print("🛡️ 正在执行安全预检 (NPM)...")
        
        # 1. 检查 HTTP 端口
        ok, msg = self.registry.check_port_conflict(str(config['http_port']), "npm-http")
        if not ok and "其他进程" in msg:
            print(f"⚠️ {msg}")
            
        # 2. 检查 HTTPS 端口
        ok, msg = self.registry.check_port_conflict(str(config['https_port']), "npm-https")
        if not ok and "其他进程" in msg:
            print(f"⚠️ {msg}")
            
        # 3. 检查 Admin 端口
        ok, msg = self.registry.check_port_conflict(str(config['admin_port']), "npm-admin")
        if not ok and "其他进程" in msg:
            print(f"⚠️ {msg}")
            
        # 4. 数据卷检查 (可选)
        vol_path = config.get('data_volume')
        if vol_path:
            ok, msg = self.registry.check_data_volume_conflict(vol_path, "npm")
            if not ok:
                print(f"⚠️ {msg}")

    def build_docker_cmd(self, cfg):
        cmd = [
            "docker", "run", "-d",
            "--name", cfg["container_name"],
            "--network", "opencode-network",
            "-p", f"{cfg['http_port']}:80",
            "-p", f"{cfg['https_port']}:443",
            "-p", f"{cfg['admin_port']}:81",
            "-v", f"{cfg['data_volume']}:/data",
            "-v", f"{cfg['le_volume']}:/etc/letsencrypt",
            "--restart", "unless-stopped",
            cfg["image"] # 使用动态解析的镜像
        ]
        return cmd

def deploy_nginx_proxy_manager():
    NginxPMDeployer().run()

if __name__ == "__main__":
    deploy_nginx_proxy_manager()