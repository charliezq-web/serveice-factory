import os
import sys
import subprocess
import requests
import re

def check_connectivity():
    """只检查核心依赖：GitHub 和 Docker Hub"""
    print("🌍 正在检测核心网络连通性...")
    
    # 1. GitHub (必须通)
    github_ok = False
    try:
        r = requests.get("https://github.com", timeout=5)
        if r.status_code == 200:
            print("   ✅ GitHub: 连通正常")
            github_ok = True
        else:
            print(f"   ⚠️  GitHub: 响应异常 ({r.status_code})")
    except Exception:
        print("   ❌ GitHub: 无法连接 (请检查代理或 DNS)")

    # 2. Docker Hub (DNS 解析成功即可)
    docker_ok = False
    try:
        proc = subprocess.Popen(["nslookup", "registry-1.docker.io"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        out_bytes, _ = proc.communicate(timeout=5)
        try:
            output = out_bytes.decode('gbk', errors='ignore')
        except:
            output = out_bytes.decode('utf-8', errors='ignore')
        
        if "Non-existent domain" not in output and "NXDOMAIN" not in output:
            print("   ✅ Docker Hub: 域名解析正常")
            docker_ok = True
        else:
            print("   ⚠️  Docker Hub: 域名解析失败")
    except Exception:
        print("   ℹ️  Docker Hub: 检测跳过 (通常不影响)")
        docker_ok = True # 默认通过，避免误报

    return github_ok, docker_ok

def check_git_proxy():
    """检查 Git 配置"""
    print("\n🔧 正在检查 Git 环境...")
    try:
        subprocess.run(["git", "--version"], capture_output=True, check=True)
        print("   ✅ Git 已安装")
    except Exception:
        print("   ❌ 未检测到 Git，请先安装 Git。")
        return False

    try:
        http_proxy = subprocess.check_output(["git", "config", "--global", "http.proxy"], text=True, stderr=subprocess.DEVNULL).strip()
        if http_proxy:
            print(f"   ℹ️  已配置代理：{http_proxy}")
        else:
            print("   ℹ️  未配置 Git 代理 (若 GitHub 连接失败，需配置)")
    except Exception:
        pass

def check_docker_mirrors():
    """检查 Docker 加速器"""
    print("\n🐳 正在检查 Docker 配置...")
    try:
        res = subprocess.run(["docker", "info"], capture_output=True, text=True, timeout=10)
        if res.returncode != 0:
            print("   ❌ Docker 未启动。")
            return False
        
        match = re.search(r"Registry Mirrors:\n?(.?)(?:ns*n|nw)", res.stdout, re.DOTALL)
        if match:
            urls = re.findall(r"https?://[^s]+", match.group(1))
            if urls:
                print(f"   ✅ 检测到 {len(urls)} 个镜像加速器")
                return True
        
        print("   ⚠️  未配置镜像加速器 (拉取镜像可能极慢)")
        return False
    except Exception:
        print("   ❌ 无法连接 Docker。")
        return False

def generate_network_sop(root_dir):
    """生成通用的网络配置 SOP (仅在不存在时生成)"""
    sop_folder = os.path.join(root_dir, "docs", "sops")
    sop_path = os.path.join(sop_folder, "network-setup-sop.md")
    
    # 如果文件已存在，直接跳过
    if os.path.exists(sop_path):
        print("\nℹ️  SOP 文档已存在，跳过生成。")
        print("   💡 如需更新，请手动删除该文件后重新运行。")
        return
    
    print("\n📝 正在生成通用网络配置 SOP...")
    
    # 通用版 SOP，不依赖 Vultr，包含多种方案
    sop_content = """# 🌐 网络环境配置指南 (通用版)

核心问题
国内访问 GitHub 和 Docker Hub 常遇超时。本指南提供多种解决方案。

解决方案 A: 代理软件 (推荐)
使用 V2RayN, Clash 等工具。
模式: 选择 Rule (规则模式/绕过大陆)。
Git 配置: 
  bash
  git config --global http.proxy http://127.0.0.1:7890
  git config --global https.proxy http://127.0.0.1:7890
  取消代理:
  bash
  git config --global --unset http.proxy
  git config --global --unset https.proxy
  
解决方案 B: Git 国内加速 (无需代理)
如果只需克隆代码，可使用国内镜像：
方法: 将 github.com 替换为国内镜像源 (如 gitclone.com 或 Gitee 同步仓库)。
示例: 
  bash
  git clone https://gitclone.com/github.com/用户名/仓库名.git
   (注：push 操作仍需代理或 SSH)

解决方案 C: Docker 镜像加速
编辑 Docker Desktop -> Settings -> Docker Engine:
json
{
  "registry-mirrors": [
    "https://docker.m.daocloud.io",
    "https://huecker.io",
    "https://docker.1panel.live"
  ]
}保存并重启 Docker

故障排查
GitHub 不通: 检查代理软件是否运行，或尝试修改 hosts。
Docker 拉取慢: 确认加速器已生效 (docker info 查看)。
DNS 污染: 尝试修改 DNS 为 8.8.8.8 或 1.1.1.1。
"""
    
    os.makedirs(sop_folder, exist_ok=True)
    with open(sop_path, 'w', encoding='utf-8') as f:
        f.write(sop_content)
    
    print(f"   ✅ SOP 文档已生成：{sop_path}")

def setup_network():
    """主入口"""
    print("🛠️  OpenCode Factory - 网络诊断")
    print("="*40)
    
    github_ok, docker_ok = check_connectivity()
    check_git_proxy()
    docker_mirror_ok = check_docker_mirrors()
    
    # 动态获取根目录
    current_file = os.path.abspath(__file__)
    root_dir = os.path.dirname(os.path.dirname(os.path.dirname(current_file)))
    
    generate_network_sop(root_dir)
    
    print("n" + "="*40)
    if github_ok and docker_mirror_ok:
        print("🎉 环境就绪！可以开始部署。")
    else:
        print("⚠️  检测到网络问题，请查看上方提示或参考 SOP 文档。")
        if not github_ok:
            print("   💡 GitHub 不通：请开启代理 或 使用 Git 国内镜像。")
        if not docker_mirror_ok:
            print("   💡 Docker 慢：请配置镜像加速器。")

if __name__ == "__main__`":
    setup_network()