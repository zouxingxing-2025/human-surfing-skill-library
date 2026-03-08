#!/bin/bash

# OpenClaw 集成安装脚本
# 用于在 WSL2 中设置人类上网行为模拟技能

set -e

echo "========================================"
echo "  OpenClaw 集成安装脚本"
echo "  人类上网行为模拟系统"
echo "========================================"
echo

# 检查 WSL2 环境
echo "检查 WSL2 环境..."
if [ ! -d "/mnt/c" ]; then
    echo "错误: 未检测到 WSL2 环境"
    exit 1
fi
echo "WSL2 环境检查通过!"
echo

# 检查 Windows 项目路径
echo "检查人类上网行为模拟系统..."
WINDOWS_PATH="/mnt/c/Users/Administrator/Desktop/人类冲浪动作技能库"
if [ ! -d "$WINDOWS_PATH" ]; then
    echo "错误: 未找到人类上网行为模拟系统"
    echo "请确保系统安装在: C:\Users\Administrator\Desktop\人类冲浪动作技能库"
    exit 1
fi
echo "人类上网行为模拟系统检查通过!"
echo

# 创建 OpenClaw 技能目录
echo "创建 OpenClaw 技能目录..."
SKILL_DIR="~/.openclaw/skills/human_surfing"
mkdir -p "$SKILL_DIR"
echo "技能目录创建成功!"
echo

# 创建技能文件
echo "创建技能文件..."

# 创建 __init__.py
cat > "$SKILL_DIR/__init__.py" << 'EOF'
"""
人类上网行为模拟技能
"""

from .skill import HumanSurfingSkill

__all__ = ["HumanSurfingSkill"]
EOF

# 创建 skill.py
cat > "$SKILL_DIR/skill.py" << 'EOF'
"""
人类上网行为模拟技能 - OpenClaw 集成
"""

import sys
import os

# 添加 Windows 桌面路径到 Python 路径
windows_path = "/mnt/c/Users/Administrator/Desktop/人类冲浪动作技能库"
if windows_path not in sys.path:
    sys.path.append(windows_path)

from openclaw.core.skill import Skill
from skill_library import Gateway, Agent, Memory

class HumanSurfingSkill(Skill):
    """
    人类上网行为模拟技能
    """
    
    def __init__(self):
        super().__init__()
        self.name = "human_surfing"
        self.description = "人类上网行为模拟系统，支持浏览器操作、记忆系统和智能决策"
        self.gateway = None
        self.agent = None
    
    def setup(self):
        """初始化技能"""
        self.memory = Memory()
        self.agent = Agent(memory=self.memory)
        self.gateway = Gateway(agent=self.agent)
        self.logger.info("人类上网行为技能初始化完成")
    
    def run(self, task: str, **kwargs):
        """执行任务"""
        self.logger.info(f"执行任务: {task}")
        result = self.agent.run(task)
        return {
            "success": result.success,
            "message": result.message,
            "data": result.data
        }
    
    def chat(self, message: str):
        """对话模式"""
        return self.agent.chat(message)
    
    def get_memory(self):
        """获取记忆"""
        return self.memory.export_memories()
    
    def set_preference(self, key: str, value):
        """设置用户偏好"""
        self.memory.set_user_preference(key, value)
        return f"已设置偏好: {key} = {value}"
    
    def close(self):
        """关闭技能"""
        if self.gateway:
            self.gateway.close()
        self.logger.info("人类上网行为技能已关闭")
EOF

# 创建 config.json
cat > "$SKILL_DIR/config.json" << 'EOF'
{
    "name": "human_surfing",
    "version": "0.1.0",
    "description": "人类上网行为模拟系统",
    "author": "Human Surfing Team",
    "requires": [],
    "entry_point": "skill.py:HumanSurfingSkill",
    "parameters": {
        "safe_mode": true,
        "require_confirmation": true
    }
}
EOF
echo "技能文件创建成功!"
echo

# 安装系统依赖
echo "安装系统依赖..."
sudo apt-get update
sudo apt-get install -y libglib2.0-0 libnss3 libnspr4 libatk1.0-0 libatk-bridge2.0-0 libcups2 libxkbcommon0 libxcomposite1 libxrandr2 libgbm1 libpango-1.0-0 libcairo2
sudo apt-get install -y tesseract-ocr
echo "系统依赖安装完成!"
echo

# 安装 Python 依赖
echo "安装 Python 依赖..."
pip install pyautogui pyperclip pillow mss opencv-python pytesseract easyocr playwright pywin32 langchain langchain-openai chromadb pydantic aiohttp python-dotenv
echo "Python 依赖安装完成!"
echo

# 安装 Playwright 浏览器
echo "安装 Playwright 浏览器..."
playwright install
echo "Playwright 浏览器安装完成!"
echo

# 配置环境变量
echo "配置环境变量..."
if [ ! -f "~/.bashrc" ]; then
    touch "~/.bashrc"
fi

# 检查是否已设置环境变量
if ! grep -q "OPENAI_API_KEY" "~/.bashrc"; then
    echo 'export OPENAI_API_KEY="your_api_key_here"' >> "~/.bashrc"
    echo 'export OPENAI_API_BASE="https://api.openai.com/v1"' >> "~/.bashrc"
    echo 'export MODEL_NAME="gpt-4"' >> "~/.bashrc"
    echo "环境变量已添加到 ~/.bashrc"
else
    echo "环境变量已存在"
fi
source "~/.bashrc"
echo "环境变量配置完成!"
echo

# 测试导入
echo "测试技能导入..."
python -c "import sys; sys.path.append('/mnt/c/Users/Administrator/Desktop/人类冲浪动作技能库'); from skill_library import Agent; print('✓ 导入成功')"
echo "技能导入测试通过!"
echo

# 显示使用说明
echo "========================================"
echo "安装完成!"
echo "========================================"
echo
echo "使用方法:"
echo "1. 在 OpenClaw 中加载技能:"
echo "   from openclaw.core.agent import Agent"
echo "   agent = Agent()"
echo "   skill = agent.load_skill('human_surfing')"
echo
echo "2. 执行任务:"
echo "   result = skill.run('打开百度搜索Python教程')"
echo "   print(result['message'])"
echo
echo "3. 对话模式:"
echo "   reply = skill.chat('你好，请帮我订一张机票')"
echo "   print(reply)"
echo
echo "4. 设置偏好:"
echo "   skill.set_preference('language', '中文')"
echo
echo "注意: 请在 Windows 端的 .env 文件中设置 OPENAI_API_KEY"
echo "========================================"
