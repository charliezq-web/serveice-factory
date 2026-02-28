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
    def __init__(self, service_name):
        self.service_name = service_name
        # 计算根目录 (假设此文件在 framework/core/, skills 在 framework/skills/)
        # 这里的逻辑需要根据实际调用路径动态调整，或者由子类传入 root_dir
        # 简单处理：默认当前文件的上两级是根目录
        current_file = os.path.abspath(__file__)
        self.root_dir = os.path.abspath(os.path.join(current_file, "..", "..", "..")) 
        
        self.registry = ServiceRegistry(self.root_dir)
        
        # 加载配置
        env_path = os.path.join(self.root_dir, "config", "global.env")
        if os.path.exists(env_path):
            load_dotenv(env_path)
        else:
            print(f"⚠️ 未找到全局配置：{env_path}")

    def run(self):
        """主流程模板：所有服务都遵循这个步骤"""
        print(f"🚀 正在部署 {self.service_name} ...")
        
        # 1. 获取特有配置 (由子类实现)
        try:
            config = self.get_service_config()
        except Exception as e:
            print(f"❌ 获取配置失败：{e}")
            return

        container_name = config.get('container_name', f"opencode-{self.service_name}")
        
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
                # 这里可以根据需要选择 return 阻断，或者仅警告

    def _generate_docs(self, config):
        """统一生成文档逻辑"""
        print("📝 正在生成服务操作手册...")
        try:
            # 构造适合文档生成的 config_info
            doc_config = {
                "container_name": config.get('container_name'),
                "port": config.get('port'),
                "volume_path": config.get('volume_path'),
                "image": config.get('image'),
                "url": f"http://localhost:{config.get('port')}" if config.get('port') else "N/A"
            }
            # 合并其他额外字段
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