import os
import sys
import argparse
from dotenv import load_dotenv

# 注意：这里不要直接 from framework 导入，因为此时路径还没修正
# 所有的 framework 导入都应该在 main() 函数内部进行

def main():
    # ==========================================
    # 1. 确定根目录 (唯一逻辑入口)
    # ==========================================
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 如果脚本在 framework 目录下，根目录就是它的父目录
    if os.path.basename(script_dir) == "framework":
        ROOT_DIR = os.path.dirname(script_dir)
    else:
        ROOT_DIR = script_dir
    
    print(f"🏭 OpenCode Factory 启动中...")
    print(f"📂 根目录识别为：{ROOT_DIR}")

    # ==========================================
    # 2. 将根目录加入系统路径 (关键步骤)
    # ==========================================
    if ROOT_DIR not in sys.path:
        sys.path.insert(0, ROOT_DIR)
    
    # ==========================================
    # 3. 加载全局配置
    # ==========================================
    global_env_path = os.path.join(ROOT_DIR, "config", "global.env")
    if os.path.exists(global_env_path):
        load_dotenv(global_env_path)
        print("✅ 全局配置已加载 (config/global.env)")
    else:
        print("⚠️ 未找到全局配置文件，将使用默认值。")

    # ==========================================
    # 4. 解析命令行参数
    # ==========================================
    parser = argparse.ArgumentParser(description="OpenCode Factory CLI")
    # 确保这里包含了 "ollama"
    parser.add_argument("command", choices=["new", "deploy", "connect", "docs", "ollama", "start", "start-all"], help="要执行的命令")
    parser.add_argument("target", nargs="?", help="目标对象 (项目名称或服务名称)")
    
    args = parser.parse_args()
    command = args.command
    target = args.target

    # ==========================================
    # 5. 执行命令 (在此处导入框架模块)
    # ==========================================
    try:
        if command == "deploy":
            # 1. 检查是否提供了目标名称
            if not target:
                print("❌ 错误：deploy 命令需要指定服务名称 (例如：deploy postgres)")
                return # ✅ 这里 return 是对的，因为没名字没法部署
            
            # 2. 【关键优化】自动将服务名中的中划线转换为下划线
            # 用户输入：nginx-proxy-manager  ->  safe_target: nginx_proxy_manager
            # 用户输入：postgres             ->  safe_target: postgres
            safe_target = target.replace("-", "_")
            
            # 3. 动态构建模块名和函数名
            module_name = f"framework.skills.deploy_{safe_target}"
            func_name = f"deploy_{safe_target}"
            
            try:
                # 4. 尝试导入并执行
                module = __import__(module_name, fromlist=[''])
                
                if hasattr(module, func_name):
                    getattr(module, func_name)()
                else:
                    print(f"❌ 错误：模块 {module_name} 中未找到函数 '{func_name}'")
                    print(f"   请检查文件内是否定义了 def {func_name}():")
                    
            except ModuleNotFoundError:
                print(f"❌ 错误：找不到服务技能模块 '{module_name}'")
                print(f"   请检查文件是否存在：{os.path.join(ROOT_DIR, 'framework', 'skills', f'deploy_{safe_target}.py')}")
                print(f"   💡 提示：Python 文件名不支持中划线 '-'，请使用下划线 '_' (如 deploy_nginx_proxy_manager.py)")

        elif command == "connect":
            # 这里可以复用你之前的 connect 逻辑
            print(f"🔌 正在尝试连接服务：{target} ...")
            # ... (此处填入你之前的 connect 逻辑)
            # 简单示例：
            if target:
                from framework.core.registry import ServiceRegistry
                registry = ServiceRegistry(ROOT_DIR)
                state = registry.state.get("services", {}).get(target, {})
                if state:
                    port = state.get("port")
                    print(f"✅ 服务运行在 localhost:{port}")
                else:
                    print(f"⚠️ 未在 state.json 中找到服务 {target}")
            else:
                print("❌ 错误：connect 命令需要指定服务名称")

        elif command == "ollama":
            print("🤖 正在调用 Ollama 状态检测工具...")
            # 在这里导入，确保 sys.path 已经修正
            from framework.skills.check_ollama import check_ollama
            check_ollama()

        elif command == "docs":
            print("📚 文档管理功能待实现...")
        
        elif command == "new":
            print("🆕 项目创建功能待实现...")
        
        elif command == "start":
            if not target:
                print("❌ 错误：start 命令需要指定主服务名称 (例如：start n8n)")
                return
            from framework.core.orchestrator import Orchestrator
            orch = Orchestrator(ROOT_DIR)
            orch.smart_start(target)

        elif command == "start-all":
            from framework.core.orchestrator import Orchestrator
            orch = Orchestrator(ROOT_DIR)
            orch.full_start()        

        else:
            print(f"⚠️ 未知命令：{command}")

    except Exception as e:
        print(f"❌ 执行过程中发生错误：{e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()