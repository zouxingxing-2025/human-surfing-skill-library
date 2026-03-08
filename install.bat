@echo off

REM 人类上网行为模拟系统安装脚本

setlocal EnableDelayedExpansion

echo ========================================
echo   人类上网行为模拟系统 - 安装脚本
 echo ========================================
echo.

REM 检查 Python 版本
echo 检查 Python 版本...
python --version
python -c "import sys; exit(0 if sys.version_info >= (3, 10) else 1)"
if %errorlevel% neq 0 (
    echo 错误: 需要 Python 3.10 或更高版本
    pause
    exit /b 1
)

echo Python 版本检查通过!
echo.

REM 创建虚拟环境（可选）
set /p create_venv=是否创建虚拟环境？(y/n) 
if "%create_venv%"=="y" (
    echo 创建虚拟环境...
    python -m venv venv
    
    REM 激活虚拟环境
    call venv\Scripts\activate.bat
    
    echo 虚拟环境激活成功!
echo.
)

REM 安装基础依赖
echo 安装基础依赖...
pip install -e .
echo 基础依赖安装完成!
echo.

REM 安装 Playwright 浏览器
echo 安装 Playwright 浏览器...
playwright install
echo Playwright 浏览器安装完成!
echo.

REM 检查 Tesseract OCR
echo 检查 Tesseract OCR...
tesseract --version >nul 2>&1
if %errorlevel% equ 0 (
    echo Tesseract OCR 已安装
) else (
    echo Tesseract OCR 未安装
    echo 请手动安装 Tesseract OCR:
    echo   1. 下载: https://github.com/UB-Mannheim/tesseract/wiki
    echo   2. 安装时勾选 'Add to PATH'
    echo   3. 重启命令提示符
    echo.
)

REM 配置环境变量
echo 配置环境变量...
if not exist ".env" (
    copy .env.example .env
    echo 已创建 .env 文件，请编辑设置 OPENAI_API_KEY
) else (
    echo .env 文件已存在
)
echo.

REM 测试安装
echo 测试安装...
python -c "from skill_library import MouseController; print('✓ 导入成功')"
echo 安装测试通过!
echo.

REM 显示帮助信息
echo ========================================
echo 安装完成!
echo ========================================
echo.

echo 可用命令:
echo   python -m skill_library          # 启动交互式终端
echo   python -m skill_library demo     # 运行快速开始演示
echo   python examples.py ^<演示名称^>     # 运行示例演示
echo     演示名称: flight, search, agent, form, memory
echo.
echo 请编辑 .env 文件设置 OPENAI_API_KEY 以启用 LLM 功能
echo ========================================

pause
