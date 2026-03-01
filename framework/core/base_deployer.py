# framework/core/base_deployer.py
import os
import sys
import subprocess
import json
from dotenv import load_dotenv

# 确保能导入框架其他模块
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from framework.core.registry import ServiceRegistry
from framework.core.doc_generator import generate_service_doc

class BaseDeployer:
    # 默认镜像映射表 (作为环境变量未配置时的兜底)
    DEFAULT_IMAGES = {
        'postgres': 'postgres:15-alpine',
        'redis': 'redis:7-alpine',
        'n8n': 'n8n/n8n:latest',
        'chromadb': 'chromadb/chromadb:0.4.24',
        'minio': 'minio/minio:latest',
        'openwebui': 'ghcr.io/open-webui/open-webui:main',
        'npm': 'jc21/nginx-proxy-manager:latest', # 或者 djcqh/npm:latest
        'openwebui': 'ghcr.io/open-webui/open-webui:main'
    }

    def __init__(self, service_name):
        self.service_name = service_name
        
        # 1. 计算根目录
        current_file = os.path.abspath(__file__)
        self.root_dir = os.path.abspath(os.path.join(current_file, "..", "..", "..")) 
        
        # 2. 初始化注册表
        self.registry = ServiceRegistry(self.root_dir)
        
        # 3. 【关键修改】强制重新加载配置
        env_path = os.path.join(self.root_dir, "config", "global.env")
        if os.path.exists(env_path):
            # 使用 override=True 强制覆盖已存在的环境变量
            load_dotenv(env_path, override=True) 
            print(f"   ✅ 配置已强制重载：{env_path}")
            
            # 【调试】立即检查关键变量是否真的载入了
            debug_var = f"{service_name.upper()}_IMAGE"
            debug_val = os.getenv(debug_var)
            print(f"   [DEBUG INIT] 刚加载完，{debug_var} = {debug_val}")
            
        else:
            print(f"⚠️ 未找到全局配置：{env_path}，将使用默认值。")

        # 4. 解析动态镜像版本
        self.image = self._resolve_image()

    def _resolve_image(self):
        """
        解析 Docker 镜像版本。
        优先级：环境变量 (GLOBAL_ENV) > 默认映射表 (DEFAULT_IMAGES) > 服务名:latest
        """
        env_var_name = f"{self.service_name.upper()}_IMAGE"
        env_image = os.getenv(env_var_name)
        
        if env_image:
            print(f"   ℹ️ 检测到自定义镜像配置 [{env_var_name}]: {env_image}")
            return env_image
        
        default_image = self.DEFAULT_IMAGES.get(self.service_name)
        if default_image:
            print(f"   ℹ️ 使用默认镜像配置：{default_image}")
            return default_image
        
        # 终极兜底
        fallback = f"{self.service_name}:latest"
        print(f"   ⚠️ 未找到镜像配置，使用兜底值：{fallback}")
        return fallback

    def run(self):
        """主流程模板：所有服务都遵循这个步骤"""
        print(f"🚀 正在部署 {self.service_name} ...")
        
        # 1. 获取特有配置 (由子类实现)
        try:
            config = self.get_service_config()
            # 【重要】将解析好的 image 注入 config，确保子类即使没写也能用上
            if 'image' not in config:
                config['image'] = self.image
            else:
                # 如果子类硬编码了 image，这里可以选择不覆盖，或者强制覆盖为环境变量值
                # 为了贯彻“配置驱动”，我们优先使用环境变量解析出的 self.image
                config['image'] = self.image 
        except Exception as e:
            print(f"❌ 获取配置失败：{e}")
            return

        container_name = config.get('container_name', f"opencode-{self.service_name}-global")
        
        # 2. 预检
        self._run_safety_checks(config)
        
        # 3. 生成文档
        self._generate_docs(config)
        
        # 4. 清理旧容器
        self._cleanup_old_container(container_name)
        
        # 5. 确保网络存在 (统一逻辑)
        self._ensure_network()
        
        # 6. 构建并启动命令 (由子类构建特有命令)
        try:
            docker_cmd = self.build_docker_cmd(config)
            self._start_container(docker_cmd, config)
            
            # 7. 注册状态 (成功启动后注册)
            self.registry.register_service(self.service_name, config)
            print(f"✅ {self.service_name} 部署完成！")
            
            # 8. 检查镜像
            self.registry.suggest_obsolete_images(self.service_name, config.get('image'))
            
        except Exception as e:
            print(f"❌ 启动失败：{e}")

    def _run_safety_checks(self, config):
        """统一的安全预检逻辑"""
        print("🛡️ 正在执行安全预检...")
        
        # 1. 端口检查
        port = config.get('port')
        if port:
            ok, msg = self.registry.check_port_conflict(str(port), self.service_name)
            if not ok and "其他进程" in msg:
                print(f"⚠️ {msg}")
        
        # 2. 数据卷检查 (如果配置了 volume_path)
        vol_path = config.get('volume_path')
        if vol_path:
            ok, msg = self.registry.check_data_volume_conflict(vol_path, self.service_name)
            if not ok:
                print(f"⚠️ {msg}")

    def _generate_docs(self, config):
        """统一生成文档逻辑"""
        print("📝 正在生成服务操作手册...")
        try:
            # 构造适合文档生成的 config_info
            doc_config = {
                "container_name": config.get('container_name'),
                "port": config.get('port'),
                "volume_path": config.get('volume_path'),
                "image": config.get('image'), # 确保包含动态版本信息
                "url": f"http://localhost:{config.get('port')}" if config.get('port') else "N/A"
            }
            # 合并其他额外字段 (如 user, password 等)
            doc_config.update({k:v for k,v in config.items() if k not in doc_config})
            
            generate_service_doc(self.service_name, doc_config)
            print(f"   ✅ 文档已生成。")
        except Exception as e:
            print(f"   ⚠️ 文档生成失败：{e}")

    def _cleanup_old_container(self, name):
        """统一清理旧容器逻辑"""
        print(f"🔍 清理旧容器 {name} ...")
        try:
            # 检查是否存在
            res = subprocess.run(
                ["docker", "ps", "-a", "-q", "-f", f"name={name}"], 
                capture_output=True, text=True
            )
            if res.stdout.strip():
                subprocess.run(["docker", "stop", name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                subprocess.run(["docker", "rm", name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                print("   ✅ 旧容器已清理。")
            else:
                print("   ✅ 未发现旧容器。")
        except Exception as e:
            print(f"   ⚠️ 清理过程出错：{e}")

    def _ensure_network(self):
        """统一的网络管理逻辑"""
        print("🌐 检查网络 opencode-network...")
        try:
            subprocess.run(
                ["docker", "network", "inspect", "opencode-network"], 
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
            )
            print("   ℹ️ 网络已存在。")
        except subprocess.CalledProcessError:
            print("   🆕 网络不存在，正在创建...")
            subprocess.run(["docker", "network", "create", "opencode-network"], check=True)
            print("   ✅ 网络创建成功。")

    def _start_container(self, cmd, config):
        """统一启动容器逻辑"""
        image = config.get('image', 'unknown')
        print(f"🐳 正在启动 {self.service_name} ({image}) ...")
        subprocess.run(cmd, check=True)

    # --- 子类必须实现的抽象方法 ---
    def get_service_config(self):
        """返回该服务的特有配置 (端口，卷，镜像等)"""
        raise NotImplementedError("子类必须实现 get_service_config()")

    def build_docker_cmd(self, config):
        """返回该服务的特有 docker run 命令列表"""
        raise NotImplementedError("子类必须实现 build_docker_cmd()")