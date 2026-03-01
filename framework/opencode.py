import os
import sys
import argparse
from dotenv import load_dotenv
def main():
    # ==========================================
    # 1. 确定根目录 (唯一逻辑入口)
    # ==========================================
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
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
    # 确保这里包含了 "check-network"
    parser.add_argument("command", choices=["new", "deploy", "connect", "docs", "ollama", "check-network", "start", "start-all"], help="要执行的命令")
    parser.add_argument("target", nargs="?", help="目标对象 (项目名称或服务名称)")
    
    args = parser.parse_args()
    command = args.command
    target = args.target

    # ==========================================
    # 5. 执行命令 (在此处导入框架模块)
    # ==========================================
    try:
        # --- 新增的网络检查命令 ---
        if command == "check-network":
            print("🌐 正在启动网络环境诊断...")
            from framework.skills.setup_network import setup_network
            setup_network()

        # --- 部署命令 ---
        elif command == "deploy":
            if not target:
                print("❌ 错误：deploy 命令需要指定服务名称 (例如：deploy postgres)")
                return
            
            safe_target = target.replace("-", "_")
            module_name = f"framework.skills.deploy_{safe_target}"
            func_name = f"deploy_{safe_target}"
            
            try:
                module = __import__(module_name, fromlist=[''])
                if hasattr(module, func_name):
                    getattr(module, func_name)()
                else:
                    print(f"❌ 错误：模块 {module_name} 中未找到函数 '{func_name}'")
            except ModuleNotFoundError:
                print(f"❌ 错误：找不到服务技能模块 '{module_name}'")

        # --- Ollama 检查命令 ---
        elif command == "ollama":
            print("🤖 正在调用 Ollama 状态检测工具...")
            from framework.skills.check_ollama import check_ollama
            check_ollama()

        # --- 其他命令 (connect, docs, start 等) ---
        elif command == "connect":
            # ... (保持原有逻辑，确保导入在内部)
            if target:
                from framework.core.registry import ServiceRegistry
                registry = ServiceRegistry(ROOT_DIR)
                # ...
            else:
                print("❌ 错误：connect 命令需要指定服务名称")

        elif command == "start":
            if not target:
                print("❌ 错误：start 命令需要指定主服务名称")
                return
            from framework.core.orchestrator import Orchestrator
            orch = Orchestrator(ROOT_DIR)
            orch.smart_start(target)

        elif command == "start-all":
            from framework.core.orchestrator import Orchestrator
            orch = Orchestrator(ROOT_DIR)
            orch.full_start()

        elif command == "docs":
            print("📚 文档管理功能待实现...")
        
        elif command == "new":
            print("🆕 项目创建功能待实现...")

        else:
            print(f"⚠️ 未知命令：{command}")

    except Exception as e:
        print(f"❌ 执行过程中发生错误：{e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()