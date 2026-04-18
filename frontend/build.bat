@echo off
chcp 65001 >nul
title 车辆人口驾证分析系统 - 前端打包工具

echo ================================================
echo   前端打包工具
echo ================================================
echo.

REM 检查 Node.js 是否安装
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Node.js，请先安装 Node.js
    echo 下载地址：https://nodejs.org/
    pause
    exit /b 1
)

echo [1/3] 检查 Node.js 环境... OK
echo.

REM 检查依赖是否安装
echo [2/3] 检查依赖包...
if not exist "node_modules" (
    echo 正在安装依赖包...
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

REM 执行打包
echo [3/3] 开始打包前端...
echo.
call npm run build

if errorlevel 1 (
    echo.
    echo [错误] 打包失败
    pause
    exit /b 1
)

echo.
echo ================================================
echo   打包完成！
echo   输出目录：dist/
echo ================================================
echo.
echo 下一步：
echo 1. 将 dist/ 文件夹复制到 backend/ 目录
echo 2. 重命名为 frontend_dist
echo 3. 运行后端的 package.bat 打包成 EXE
echo.

pause
