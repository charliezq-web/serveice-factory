@echo off
chcp 65001 >nul
title OpenCode Factory - 一键启动器

echo ==========================================
echo   🏭 OpenCode Factory - 智能部署向导
echo ==========================================
echo.

:: 1. 检查 Python
echo [1/4] 检查 Python 环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未检测到 Python！
    echo.
    echo 💡 请先安装 Python 3.9+ :
    echo    https://www.python.org/downloads/
    echo.
    echo ⚠️ 安装时请务必勾选 "Add Python to PATH"！
    pause
    exit /b 1
)
echo ✅ Python 已安装。

:: 2. 检查 Docker
echo [2/4] 检查 Docker 环境...
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker 未运行或未安装！
    echo.
    echo 💡 请启动 Docker Desktop，或先安装：
    echo    https://www.docker.com/products/docker-desktop/
    echo.
    pause
    exit /b 1
)
echo ✅ Docker 运行正常。

:: 3. 自动安装依赖
echo [3/4] 准备运行环境...
if not exist "requirements.txt" (
    echo ❌ 找不到 requirements.txt，文件损坏！
    pause
    exit /b 1
)

echo 💡 正在自动安装/更新依赖库 (首次运行可能需要几分钟)...
pip install -r requirements.txt -q
if %errorlevel% neq 0 (
    echo ❌ 依赖安装失败，请检查网络连接。
    pause
    exit /b 1
)
echo ✅ 环境准备就绪。

:: 4. 检查配置文件
echo [4/4] 检查配置文件...
if not exist "config\global.env" (
    if exist "config\global.env.example" (
        echo 💡 未找到配置文件，正在自动创建...
        copy "config\global.env.example" "config\global.env" >nul
        echo ✅ 已创建 config\global.env
        echo.
        echo ⚠️ 重要提示：
        echo    首次使用请编辑 config\global.env 修改默认密码！
        echo    (按任意键继续，或直接关闭修改后再运行)
        pause
    ) else (
        echo ❌ 找不到配置模板！
        pause
        exit /b 1
    )
) else (
    echo ✅ 配置文件已存在。
)

echo.
echo ==========================================
echo   🚀 部署菜单
echo ==========================================
echo.
echo 请选择要部署的服务：
echo.
echo 1. 部署全套基础服务 (Postgres, Redis, Chroma, MinIO)
echo 2. 部署 n8n (自动化工作流)
echo 3. 部署 Open WebUI (AI 聊天界面)
echo 4. 部署 Nginx Proxy Manager (域名管理)
echo 5. 单独部署 PostgreSQL
echo 6. 单独部署 Redis
echo 7. 退出
echo.
set /p choice=请输入选项 (1-7): 

if "%choice%"=="1" goto deploy_all
if "%choice%"=="2" goto deploy_n8n
if "%choice%"=="3" goto deploy_webui
if "%choice%"=="4" goto deploy_nginx
if "%choice%"=="5" goto deploy_pg
if "%choice%"=="6" goto deploy_redis
if "%choice%"=="7" goto end

echo 无效选项，请重新运行。
pause
exit /b

:deploy_all
echo.
echo 🚀 正在部署全套基础服务...
python framework/opencode.py deploy postgres
python framework/opencode.py deploy redis
python framework/opencode.py deploy chromadb
python framework/opencode.py deploy minio
echo.
echo ✅ 基础服务部署完成！
pause
goto menu

:deploy_n8n
echo.
echo 🚀 正在部署 n8n...
python framework/opencode.py deploy n8n
echo.
echo 💡 即将打开 n8n 后台...
timeout /t 2 /nobreak >nul
start http://localhost:5678
pause
goto menu

:deploy_webui
echo.
echo 🚀 正在部署 Open WebUI...
python framework/opencode.py deploy open-webui
echo.
echo 💡 即将打开 Open WebUI...
timeout /t 2 /nobreak >nul
start http://localhost:3000
pause
goto menu

:deploy_nginx
echo.
echo 🚀 正在部署 Nginx Proxy Manager...
python framework/opencode.py deploy nginx-proxy-manager
echo.
echo 💡 即将打开 NPM 后台...
timeout /t 2 /nobreak >nul
start http://localhost:81
pause
goto menu

:deploy_pg
echo.
echo 🚀 正在部署 PostgreSQL...
python framework/opencode.py deploy postgres
pause
goto menu

:deploy_redis
echo.
echo 🚀 正在部署 Redis...
python framework/opencode.py deploy redis
pause
goto menu

:menu
cls
goto start

:end
echo 再见！
pause