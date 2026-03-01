# scripts/git_proxy_guide.ps1
# 极简 Git 代理诊断脚本
# 原则：正常则静默，异常则指引，仅自动清除残留故障。

$CommonPorts = @("7890", "10809", "10808", "7897", "8080")
$ProxyHost = "127.0.0.1"
$SopPath = "docs\sops\network-setup-generic-sop.md"

# 1. 扫描活跃端口
$ActivePort = $null
foreach ($port in $CommonPorts) {
    try {
        $tcpClient = New-Object System.Net.Sockets.TcpClient
        $asyncResult = $tcpClient.BeginConnect($ProxyHost, $port, $null, $null)
        $wait = $asyncResult.AsyncWaitHandle.WaitOne(500, $false)
        if ($wait -and $tcpClient.Connected) {
            $ActivePort = $port
            $tcpClient.Close()
            break
        }
        if ($tcpClient.Connected) { $tcpClient.Close() }
    } catch { }
}

# 2. 获取当前 Git 配置
$currentProxy = git config --global http.proxy 2>$null
$needsFix = $false
$message = ""

# 3. 逻辑判断
if ($ActivePort) {
    # 情况 A: 代理软件在运行
    $targetUrl = "http://${ProxyHost}:${ActivePort}"
    
    if ($currentProxy -eq $targetUrl) {
        # 配置完全匹配 -> ✅ 完美，什么都不做
        Write-Host "✅ Git 代理环境正常 (端口: $ActivePort)" -ForegroundColor Green
        exit 0
    } else {
        # 配置不匹配 (包括未配置，或配了旧端口)
        # 策略：清除旧配置，让用户依赖“系统代理”或参考文档手动配置
        if ($currentProxy) {
            git config --global --unset http.proxy
            git config --global --unset https.proxy
            Write-Host "⚠️  检测到端口不匹配，已清除旧配置 ($currentProxy)。" -ForegroundColor Yellow
        } else {
            Write-Host "ℹ️  代理软件运行中 (端口: $ActivePort)，但 Git 未配置固定代理。" -ForegroundColor Gray
            Write-Host "   💡 若 '系统代理' 已开启，通常可直接使用。若失败，请参考文档配置。" -ForegroundColor Gray
        }
        $needsFix = $true
        $message = "建议检查代理设置或参考文档。"
    }
} else {
    # 情况 B: 代理软件未运行
    if ($currentProxy) {
        # 有残留配置 -> 必须清除，否则必报错
        git config --global --unset http.proxy
        git config --global --unset https.proxy
        Write-Host "❌ 未检测到代理软件，已清除残留代理配置 ($currentProxy)。" -ForegroundColor Red
    } else {
        Write-Host "❌ 未检测到代理软件，且 Git 未配置代理。" -ForegroundColor Red
    }
    $needsFix = $true
    $message = "无法访问 GitHub，请先启动代理软件。"
}

# 4. 如果需要修复/指引，输出统一提示
if ($needsFix) {
    Write-Host "------------------------------------------------------------" -ForegroundColor DarkGray
    Write-Host "📚 请参照以下文档完成配置：" -ForegroundColor Cyan
    Write-Host "   📄 $SopPath" -ForegroundColor White
    Write-Host ""
    Write-Host "💡 核心步骤:" -ForegroundColor Cyan
    Write-Host "   1. 启动代理软件 (V2RayN / Clash) 并开启 '系统代理'。" -ForegroundColor White
    Write-Host "   2. 确保模式为 'Rule (规则/绕过大陆)'。" -ForegroundColor White
    Write-Host "   3. 再次运行本脚本或尝试 git push。" -ForegroundColor White
    Write-Host "------------------------------------------------------------" -ForegroundColor DarkGray
}

# 不暂停，直接退出，方便串联在其他脚本中
# If you want to pause, uncomment the next line:
# $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")