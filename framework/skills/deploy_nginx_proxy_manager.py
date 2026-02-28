# skills/deploy_nginx_proxy_manager.py
import os
from framework.core.base_deployer import BaseDeployer

class NginxPMDeployer(BaseDeployer):
    def __init__(self):
        super().__init__("nginx-proxy-manager")

    def get_service_config(self):
        http_port = os.getenv("NPM_HTTP_PORT", "80")
        https_port = os.getenv("NPM_HTTPS_PORT", "443")
        admin_port = os.getenv("NPM_ADMIN_PORT", "81")
        return {
            "container_name": "opencode-nginx-proxy-manager",
            "http_port": http_port,
            "https_port": https_port,
            "admin_port": admin_port,
            "image": self.registry.get_recommended_image("nginx-proxy-manager"),
            "data_volume": os.getenv("NPM_DATA_PATH", r"D:\DockerData\npm-data"),
            "le_volume": os.getenv("NPM_LETS_ENCRYPT_PATH", r"D:\DockerData\npm-le"),
            "url": f"http://localhost:{admin_port}"
        }

    def _run_safety_checks(self, config):
        # 调用父类检查（父类默认检查 'port' 键，这里我们没有传统一的 port，所以主要靠手动检查）
        print("🛡️ 正在执行安全预检...")
        # 手动检查三个端口
        for p_name, p_val in [("HTTP", config['http_port']), ("HTTPS", config['https_port']), ("Admin", config['admin_port'])]:
             ok, msg = self.registry.check_port_conflict(str(p_val), f"npm-{p_name.lower()}")
             if not ok and "其他进程" in msg:
                 print(f"⚠️ {msg}")

    def build_docker_cmd(self, cfg):
        return [
            "docker", "run", "-d",
            "--name", cfg["container_name"],
            "--network", "opencode-network",
            "-p", f"{cfg['http_port']}:80",
            "-p", f"{cfg['https_port']}:443",
            "-p", f"{cfg['admin_port']}:81",
            "-v", f"{cfg['data_volume']}:/data",
            "-v", f"{cfg['le_volume']}:/etc/letsencrypt",
            "--restart", "unless-stopped",
            cfg["image"]
        ]

def deploy_nginx_proxy_manager():
    NginxPMDeployer().run()

if __name__ == "__main__":
    deploy_nginx_proxy_manager()