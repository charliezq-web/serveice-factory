import os
import sys
import json
import subprocess
import time
from collections import deque

class Orchestrator:
    def __init__(self, root_dir):
        self.root_dir = root_dir
        self.manifest_path = os.path.join(root_dir, "framework", "core", "manifest.json")
        self.state_path = os.path.join(root_dir, "config", "state.json")
        
        self.manifest = self._load_json(self.manifest_path)
        self.state = self._load_json(self.state_path)
        self.installed_services = set(self.state.get("services", {}).keys())
        
        # 特殊处理：Ollama 是本地服务，视为“已安装”如果端口通
        if self._check_ollama_local():
            self.installed_services.add("ollama-local")

    def _load_json(self, path):
        if not os.path.exists(path):
            return {}
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _check_ollama_local(self):
        """检查本地 Ollama 是否可用"""
        try:
            subprocess.run(["curl", "-f", "http://localhost:11434/api/tags"], 
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            return True
        except:
            return False

    def get_required_services(self, target_service):
        """
        递归计算启动 target_service 所需的所有依赖服务 (包括可选依赖如果已安装)
        返回一个有序列表 (拓扑排序后)
        """
        if target_service not in self.manifest.get("services", {}):
            raise ValueError(f"未知服务：{target_service}")
        
        required = set()
        queue = deque([target_service])
        visited = set()
        
        # 1. 收集所有需要的服务 (BFS)
        while queue:
            current = queue.popleft()
            if current in visited:
                continue
            visited.add(current)
            
            # 如果是外部依赖 (如 ollama-local)，只检查不加入启动队列 (因为它不用 docker start)
            if current == "ollama-local":
                continue
                
            required.add(current)
            
            svc_config = self.manifest["services"].get(current, {})
            
            # 添加强依赖
            for dep in svc_config.get("dependencies", []):
                if dep in self.manifest.get("services", {}):
                    queue.append(dep)
            
            # 添加已安装的可选依赖
            for opt_dep in svc_config.get("optional_dependencies", []):
                if opt_dep in self.installed_services and opt_dep in self.manifest.get("services", {}):
                    queue.append(opt_dep)
        
        # 2. 拓扑排序 (决定启动顺序)
        return self._topological_sort(list(required))

    def _topological_sort(self, services):
        """
        对服务列表进行拓扑排序，返回分组列表，每组内的服务可以并行启动
        例如：[['postgres', 'redis'], ['n8n']]
        """
        # 构建子图
        in_degree = {s: 0 for s in services}
        graph = {s: [] for s in services}
        
        for s in services:
            deps = self.manifest["services"][s].get("dependencies", [])
            # 只考虑在 services 列表中的依赖
            valid_deps = [d for d in deps if d in services]
            in_degree[s] = len(valid_deps)
            for d in valid_deps:
                graph[d].append(s)
            
            # 处理可选依赖 (如果也在列表中)
            opt_deps = self.manifest["services"][s].get("optional_dependencies", [])
            valid_opt_deps = [d for d in opt_deps if d in services]
            # 可选依赖也增加入度，确保它们先启动
            in_degree[s] += len(valid_opt_deps)
            for d in valid_opt_deps:
                graph[d].append(s)

        # Kahn's Algorithm
        sorted_groups = []
        zero_in_degree = [s for s in services if in_degree[s] == 0]
        
        while zero_in_degree:
            # 当前组可以并行启动
            sorted_groups.append(zero_in_degree)
            
            next_zero = []
            for s in zero_in_degree:
                for neighbor in graph[s]:
                    in_degree[neighbor] -= 1
                    if in_degree[neighbor] == 0:
                        next_zero.append(neighbor)
            zero_in_degree = next_zero
            
        if len(sum(sorted_groups, [])) != len(services):
            raise Exception("检测到循环依赖！无法启动。")
            
        return sorted_groups

    def run_health_check(self, service_name):
        """执行健康检查，直到成功或超时"""
        cmd = self.manifest["services"][service_name].get("health_check")
        if not cmd:
            return True # 无检查命令视为成功
            
        print(f"   ⏳ 等待 {service_name} 就绪...", end="", flush=True)
        timeout = 60 # 60秒超时
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                # 处理 docker exec 和 curl 的不同执行方式
                if cmd.startswith("docker exec"):
                    parts = cmd.split()
                    subprocess.run(parts, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                elif cmd.startswith("curl"):
                    subprocess.run(cmd, shell=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    subprocess.run(cmd, shell=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
                print(" ✅")
                return True
            except:
                time.sleep(2)
                print(".", end="", flush=True)
        
        print(" ❌ (超时)")
        return False

    def start_service(self, service_name):
        """调用 deploy 脚本启动单个服务"""
        print(f"🚀 正在启动服务：{service_name} ...")
        
        # 特殊处理本地服务
        if service_name == "ollama-local":
            if self._check_ollama_local():
                print("   ✅ Ollama 本地服务已运行")
                return True
            else:
                print("   ❌ Ollama 本地服务未运行，请先启动 Ollama 桌面应用")
                return False
        
        # 调用现有的 deploy 逻辑
        # 注意：这里我们直接导入对应的 deploy 模块并运行函数
        # 为了避免重复初始化，我们模拟命令行调用或直接调用函数
        try:
            module_name = f"framework.skills.deploy_{service_name.replace('-', '_')}"
            func_name = f"deploy_{service_name.replace('-', '_')}"
            
            module = __import__(module_name, fromlist=[''])
            if hasattr(module, func_name):
                getattr(module, func_name)()
                # 部署函数内部通常包含健康检查或启动等待，这里我们再确认一次
                return self.run_health_check(service_name)
            else:
                print(f"   ❌ 未找到启动函数 {func_name}")
                return False
        except Exception as e:
            print(f"   ❌ 启动失败：{e}")
            return False

    def smart_start(self, target_service):
        """模式一：按需启动"""
        print(f"🧠 智能编排：计算 {target_service} 的依赖链...")
        try:
            groups = self.get_required_services(target_service)
            print(f"📋 启动计划 (共 {len(groups)} 批次):")
            for i, group in enumerate(groups):
                print(f"   批次 {i+1}: {', '.join(group)}")
            
            for group in groups:
                print(f"\n🔄 并行启动批次：{', '.join(group)}")
                results = []
                for svc in group:
                    # 简单并行：在实际生产中可用 threading，这里为了日志清晰顺序执行但逻辑上是批处理
                    # 如果追求极致速度，可引入 concurrent.futures
                    success = self.start_service(svc)
                    results.append((svc, success))
                
                # 检查批次结果
                if not all(r[1] for r in results):
                    failed = [r[0] for r in results if not r[1]]
                    print(f"❌ 批次中部分服务启动失败：{failed}。中止后续启动。")
                    return False
                    
            print(f"\n🎉 {target_service} 及其依赖服务全部启动成功！")
            return True
            
        except Exception as e:
            print(f"❌ 编排错误：{e}")
            return False

    def full_start(self):
        """模式二：全量启动"""
        print("🧠 智能编排：计算所有已安装服务的启动顺序...")
        all_services = list(self.installed_services - {"ollama-local"}) # 排除本地服务标记
        if not all_services:
            print("⚠️ 未发现已安装的 Docker 服务。")
            return
            
        try:
            groups = self._topological_sort(all_services)
            # ... (逻辑同 smart_start，只是目标列表不同)
            for i, group in enumerate(groups):
                print(f"\n🔄 并行启动批次 {i+1}: {', '.join(group)}")
                for svc in group:
                    self.start_service(svc)
            print("\n🎉 所有服务启动完成！")
        except Exception as e:
            print(f"❌ 错误：{e}")

# 测试入口
if __name__ == "__main__":
    # 简单测试
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    orch = Orchestrator(root)
    # orch.smart_start("n8n")