# scripts/git_proxy_toggle.ps1
# Git 代理一键开关脚本 (Toggle Git Proxy)

# ================= 配置区 =================
# 请根据你的代理软件实际端口修改 (Clash默认7890, V2RayN默认10809)
$PROXY_PORT = "7890" 
$PROXY_HOST = "127.0.0.1"
$PROXY_URL = "http://${PROXY_HOST}:${PROXY_PORT}"
# =========================================

Write-Host "🔍 正在检查 Git 代理配置..." -ForegroundColor Cyan

# 获取当前的 HTTP 和 HTTPS 代理设置
$httpProxy = git config --global http.proxy
$httpsProxy = git config --global https.proxy

if ($httpProxy -or $httpsProxy) {
    # === 情况 A: 已配置代理 -> 执行清除 ===
    Write-Host "⚠️  检测到已配置代理：$httpProxy" -ForegroundColor Yellow
    Write-Host "🧹 正在清除 Git 全局代理配置..." -ForegroundColor Green
    
    git config --global --unset http.proxy
    git config --global --unset https.proxy
    
    Write-Host "✅ 代理已清除！现在可以直接访问 GitHub (无需开启代理软件)。" -ForegroundColor Green
    Write-Host "💡 提示：如果你正在使用代理软件，现在可以关闭它了。"
}
else {
    # === 情况 B: 未配置代理 -> 执行开启 ===
    Write-Host "ℹ️  当前未配置 Git 代理。" -ForegroundColor Gray
    Write-Host "🚀 正在开启 Git 全局代理 (端口 $PROXY_PORT)..." -ForegroundColor Green
    
    git config --global http.proxy $PROXY_URL
    git config --global https.proxy $PROXY_URL
    
    Write-Host "✅ 代理已开启！现在可以 push/pull GitHub 代码。" -ForegroundColor Green
    Write-Host "⚠️  重要：请确保你的代理软件已启动，且端口为 $PROXY_PORT。"
    Write-Host "💡 提示：下次使用前，再次运行此脚本即可自动关闭代理。"
}

Write-Host "`n按任意键退出..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")