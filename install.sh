#!/bin/bash

# 人类上网行为模拟系统安装脚本

set -e

echo "========================================"
echo "  人类上网行为模拟系统 - 安装脚本"
echo "========================================"
echo

# 检查 Python 版本
echo "检查 Python 版本..."
python --version
if ! python --version | grep -q "Python 3\.1[0-9]\|Python 3\.2[0-9]"; then
    echo "错误: 需要 Python 3.10 或更高版本"
    exit 1
fi

echo "Python 版本检查通过!"
echo

# 创建虚拟环境（可选）
read -p "是否创建虚拟环境？(y/n) " create_venv
if [ "$create_venv" = "y" ]; then
    echo "创建虚拟环境..."
    python -m venv venv
    
    # 激活虚拟环境
    if [ "$OSTYPE" = "msys" ] || [ "$OSTYPE" = "win32" ]; then
        source venv/Scripts/activate
    else
        source venv/bin/activate
    fi
    
    echo "虚拟环境激活成功!"
echo
fi

# 安装基础依赖
echo "安装基础依赖..."
pip install -e .
echo "基础依赖安装完成!"
echo

# 安装 Playwright 浏览器
echo "安装 Playwright 浏览器..."
playwright install
echo "Playwright 浏览器安装完成!"
echo

# 安装 Tesseract OCR
echo "检查 Tesseract OCR..."
if command -v tesseract &> /dev/null; then
    echo "Tesseract OCR 已安装"
else
    echo "Tesseract OCR 未安装"
    echo "请手动安装 Tesseract OCR:"
    echo "  - Windows: 下载安装 https://github.com/UB-Mannheim/tesseract/wiki"
    echo "  - macOS: brew install tesseract"
    echo "  - Linux: sudo apt-get install tesseract-ocr"
    echo
fi

# 配置环境变量
echo "配置环境变量..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "已创建 .env 文件，请编辑设置 OPENAI_API_KEY"
else
    echo ".env 文件已存在"
fi
echo

# 测试安装
echo "测试安装..."
python -c "from skill_library import MouseController; print('✓ 导入成功')"
echo "安装测试通过!"
echo

# 显示帮助信息
echo "========================================"
echo "安装完成!"
echo "========================================"
echo

echo "可用命令:"
echo "  python -m skill_library          # 启动交互式终端"
echo "  python -m skill_library demo     # 运行快速开始演示"
echo "  python examples.py <演示名称>     # 运行示例演示"
echo "    演示名称: flight, search, agent, form, memory"
echo
echo "请编辑 .env 文件设置 OPENAI_API_KEY 以启用 LLM 功能"
echo "========================================"
