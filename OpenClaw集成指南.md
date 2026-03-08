# OpenClaw 集成指南

人类上网行为模拟系统 - OpenClaw 技能集成说明

## 📋 项目简介

本文档详细说明如何将人类上网行为模拟系统集成到 OpenClaw 中，作为一个可直接加载的技能。

## 🚀 集成方案

### 方法 1：直接导入技能（推荐）

#### 步骤 1：准备环境

1. **Windows 端**
   - 确保已安装 Python 3.10+
   - 确保人类上网行为模拟系统已安装
   - 安装路径：`C:\Users\Administrator\Desktop\人类冲浪动作技能库`

2. **WSL2 端**
   - 确保已安装 OpenClaw
   - 确保 Python 3.10+ 已安装
   - 安装必要的依赖：
     ```bash
     sudo apt-get update
     sudo apt-get install -y libglib2.0-0 libnss3 libnspr4 libatk1.0-0 libatk-bridge2.0-0 libcups2 libxkbcommon0 libxcomposite1 libxrandr2 libgbm1 libpango-1.0-0 libcairo2
     ```

#### 步骤 2：创建 OpenClaw 技能

1. **在 WSL2 中创建技能目录**：
   ```bash
   mkdir -p ~/.openclaw/skills/human_surfing
   ```

2. **创建技能文件**：

   **`~/.openclaw/skills/human_surfing/__init__.py`**
   ```python
   """
   人类上网行为模拟技能
   """
   
   from .skill import HumanSurfingSkill
   
   __all__ = ["HumanSurfingSkill"]
   ```

   **`~/.openclaw/skills/human_surfing/skill.py`**
   ```python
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
   ```

   **`~/.openclaw/skills/human_surfing/config.json`**
   ```json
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
   ```

#### 步骤 3：安装依赖

1. **在 WSL2 中安装必要的依赖**：
   ```bash
   # 安装基础依赖
   pip install pyautogui pyperclip pillow mss opencv-python pytesseract easyocr playwright pywin32 langchain langchain-openai chromadb pydantic aiohttp python-dotenv
   
   # 安装 Playwright 浏览器
   playwright install
   ```

2. **安装 Tesseract OCR**：
   ```bash
   sudo apt-get install tesseract-ocr
   ```

#### 步骤 4：配置环境变量

1. **在 WSL2 中创建环境变量文件**：
   ```bash
   echo 'export OPENAI_API_KEY="your_api_key_here"' >> ~/.bashrc
   echo 'export OPENAI_API_BASE="https://api.openai.com/v1"' >> ~/.bashrc
   echo 'export MODEL_NAME="gpt-4"' >> ~/.bashrc
   source ~/.bashrc
   ```

2. **在 Windows 端配置 `.env` 文件**：
   - 编辑 `C:\Users\Administrator\Desktop\人类冲浪动作技能库\.env` 文件
   - 设置 `OPENAI_API_KEY`

#### 步骤 5：在 OpenClaw 中使用

```python
# OpenClaw 脚本
from openclaw.core.agent import Agent

# 初始化 OpenClaw 代理
agent = Agent()

# 加载人类上网行为技能
skill = agent.load_skill("human_surfing")

# 执行任务
result = skill.run("打开百度搜索Python教程")
print(result["message"])

# 对话
reply = skill.chat("你好，请帮我订一张机票")
print(reply)

# 设置偏好
skill.set_preference("language", "中文")
```

### 方法 2：通过网络 API 调用

#### 步骤 1：启动技能服务

1. **在 Windows 端启动 API 服务**：
   ```bash
   cd C:\Users\Administrator\Desktop\人类冲浪动作技能库
   python -c "from skill_library.core.gateway import Gateway; gateway = Gateway(); gateway.run_api(port=8000)"
   ```

#### 步骤 2：在 OpenClaw 中调用

```python
# OpenClaw 脚本
import requests

# 调用 API
def run_human_surfing_task(task):
    response = requests.post('http://localhost:8000/api/run', json={'task': task})
    return response.json()

# 使用
task = "打开百度搜索Python教程"
result = run_human_surfing_task(task)
print(result['reply'])
```

## 🛠️ 故障排除

### 常见问题

1. **ModuleNotFoundError: No module named 'skill_library'**
   - 检查 Windows 路径是否正确
   - 确保 `sys.path.append` 路径正确

2. **PermissionError: [Errno 13] Permission denied**
   - 确保 WSL2 有权限访问 Windows 文件系统
   - 检查文件权限

3. **Playwright 浏览器启动失败**
   - 运行 `playwright install` 确保浏览器已安装
   - 检查网络连接

4. **Tesseract OCR 错误**
   - 确保 `tesseract` 命令可在 WSL2 中执行
   - 安装 `tesseract-ocr` 包

5. **OpenAI API 错误**
   - 检查 `OPENAI_API_KEY` 是否正确设置
   - 检查网络连接

### 调试技巧

1. **启用详细日志**：
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)
   ```

2. **检查 WSL2 到 Windows 的路径**：
   ```bash
   ls -la /mnt/c/Users/Administrator/Desktop/人类冲浪动作技能库
   ```

3. **测试 Python 导入**：
   ```bash
   python -c "import sys; sys.path.append('/mnt/c/Users/Administrator/Desktop/人类冲浪动作技能库'); from skill_library import Agent; print('导入成功')"
   ```

## 📁 目录结构

```
Windows 桌面/
└── 人类冲浪动作技能库/          # 主项目
    ├── src/skill_library/     # 核心代码
    ├── examples.py           # 示例代码
    ├── README.md             # 项目文档
    └── .env                  # 环境变量

WSL2/
└── ~/.openclaw/skills/
    └── human_surfing/        # OpenClaw 技能
        ├── __init__.py
        ├── skill.py          # 技能实现
        └── config.json       # 技能配置
```

## 🎯 功能特性

- **浏览器自动化**：支持打开网页、填写表单、点击按钮等
- **记忆系统**：短期记忆和长期记忆，支持用户偏好
- **智能决策**：基于 LLM 的 Agent 智能体
- **多通道交互**：支持命令行、API 等多种交互方式
- **安全控制**：沙箱模式和权限管理

## 📄 许可证

MIT License

## 📞 支持

如有问题，请参考项目文档或联系技术支持。
