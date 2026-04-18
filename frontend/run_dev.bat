@echo off
chcp 65001 >nul
title 车辆人口驾证分析系统 - 前端开发服务器

echo ================================================
echo   前端开发服务器启动工具
echo ================================================
echo.

REM 检查 Node.js 是否安装
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Node.js，请先安装 Node.js
    echo 下载地址：https://nodejs.org/
    echo 建议安装 LTS（长期支持）版本
    pause
    exit /b 1
)

echo [1/3] 检查 Node.js 环境... OK
echo.

REM 检查依赖是否安装
echo [2/3] 检查依赖包...
if not exist "node_modules" (
    echo 正在安装依赖包（第一次需要几分钟）...
    call npm install
    if errorlevel 1 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
) else (
    echo 依赖包已安装
)
echo.

REM 启动开发服务器
echo [3/3] 启动前端开发服务器...
echo.
echo ================================================
echo   前端服务启动中...
echo   访问地址：http://localhost:5173
echo ================================================
echo.
echo 按 Ctrl+C 停止服务
echo.

call npm run dev

pause
