# scripts/vultr_power_toggle.ps1
# Vultr VPS 一键开关机脚本 (需配置 API Key)

param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("Start", "Stop")]
    [string]$Action
)

# ================= 🔒 配置区 (必须填写) =================
# 1. 去 Vultr 官网 (Account -> API) 生成 Key 并粘贴在这里
$API_KEY = "YOUR_VULTR_API_KEY_HERE" 

# 2. 去 Vultr 实例列表页找到你的服务器 ID (格式如: a1b2c3d4-...) 并粘贴在这里
$INSTANCE_ID = "YOUR_INSTANCE_ID_HERE" 
# =======================================================

if ($API_KEY -eq "YOUR_VULTR_API_KEY_HERE" -or $INSTANCE_ID -eq "YOUR_INSTANCE_ID_HERE") {
    Write-Host "❌ 错误：请先编辑此脚本，填入正确的 API_KEY 和 INSTANCE_ID！" -ForegroundColor Red
    Write-Host "💡 获取方法请参考 docs/sops/network-setup-sop.md"
    Write-Host "`n按任意键退出..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit
}

$Headers = @{
    "Authorization" = "Bearer $API_KEY"
    "Content-Type"  = "application/json"
    "User-Agent"    = "OpenCodeFactory/1.0"
}

$BaseUrl = "https://api.vultr.com/v2/instances/$INSTANCE_ID"

Write-Host "🌍 正在连接 Vultr API..." -ForegroundColor Cyan

try {
    if ($Action -eq "Start") {
        Write-Host "⚡ 正在启动 VPS ($INSTANCE_ID)..." -ForegroundColor Green
        
        Invoke-RestMethod -Uri "$BaseUrl/start" -Method POST -Headers $Headers | Out-Null
        
        Write-Host "✅ 启动指令已发送！" -ForegroundColor Green
        Write-Host "⏳ VPS 通常需要 60-90 秒 完成启动。"
        
        # 轮询检查状态
        Write-Host "🔄 正在等待 VPS 就绪..."
        do {
            Start-Sleep -Seconds 5
            $statusObj = Invoke-RestMethod -Uri $BaseUrl -Method GET -Headers $Headers
            $status = $statusObj.instance.status
            Write-Host "   当前状态：$status"
        } while ($status -ne "active")
        
        Write-Host "🎉 VPS 已就绪！可以开始使用了。" -ForegroundColor Green

    } else {
        Write-Host "🛑 正在停止 VPS ($INSTANCE_ID)..." -ForegroundColor Yellow
        
        Invoke-RestMethod -Uri "$BaseUrl/halt" -Method POST -Headers $Headers | Out-Null
        
        Write-Host "✅ 停止指令已发送！" -ForegroundColor Green
        Write-Host "💰 计算资源计费已停止，仅收取少量硬盘存储费。"
    }

} catch {
    Write-Host "❌ 操作失败：$($_.Exception.Message)" -ForegroundColor Red
    Write-Host "💡 请检查 API Key、Instance ID 是否正确，以及网络是否通畅。"
}

Write-Host "`n按任意键退出..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")