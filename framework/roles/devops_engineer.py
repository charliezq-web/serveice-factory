# framework/roles/devops_engineer.py

class DevOpsEngineer:
    """
    角色：DevOps 工程师
    职责：负责所有 Docker 服务的部署、配置、数据持久化和网络管理。
    核心能力：
      1. 自动查找镜像默认数据路径
      2. 自动创建本地数据目录并设置权限
      3. 生成标准的 docker run 或 docker-compose 命令
      4. 处理旧数据迁移（覆盖逻辑）
    """
    
    def __init__(self):
        self.name = "DevOps Engineer"
        self.specialty = "Container Orchestration & Data Persistence"

    def analyze_requirement(self, service_name, port, data_dir_name):
        """分析部署需求"""
        print(f"🔍 [DevOps] 正在分析服务：{service_name}")
        print(f"   - 映射端口：{port}")
        print(f"   - 数据目录：D:/DockerData/{data_dir_name}")
        return {
            "service": service_name,
            "port": port,
            "volume_host": f"D:/DockerData/{data_dir_name}",
            "status": "ready"
        }

    def prepare_environment(self, volume_path):
        """准备环境：创建目录、设置权限 (模拟)"""
        import os
        import subprocess
        
        print(f"🛠️  [DevOps] 正在准备环境：{volume_path}")
        
        # 1. 创建目录
        if not os.path.exists(volume_path):
            os.makedirs(volume_path)
            print(f"   ✅ 目录已创建：{volume_path}")
        else:
            print(f"   ⚠️  目录已存在：{volume_path}")
            
        # 2. 提示权限设置 (Windows 下需手动或调用 cacls，这里做逻辑演示)
        print(f"   💡 提示：请确保该文件夹拥有 'Everyone' 完全控制权限 (Windows)")
        
        return True

    def generate_deploy_command(self, image, container_name, port, host_vol, container_vol, env_vars=None):
        """生成标准部署命令"""
        cmd = f"docker run -d --name {container_name} --restart always -p {port} "
        cmd += f"-v {host_vol}:{container_vol} "
        
        if env_vars:
            for k, v in env_vars.items():
                cmd += f"-e {k}={v} "
        
        cmd += f"{image}"
        return cmd

    def execute_deployment(self, command):
        """执行部署 (模拟)"""
        print(f"🚀 [DevOps] 执行部署命令:")
        print(f"   {command}")
        # 实际生产中这里会调用 subprocess.run(command, shell=True)
        print("   ✅ 部署指令已生成 (等待用户确认执行...)")
        return True