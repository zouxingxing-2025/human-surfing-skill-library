# 人类上网行为模拟系统

Human Surfing Action Skill Library - 人类上网行为拆解与模拟通用框架

## 📋 项目简介

本项目实现了一个完整的人类上网行为模拟系统，基于五层模型设计：

- **L5 意图层**：用户最终目标（自然语言）
- **L4 任务层**：实现意图的逻辑步骤
- **L3 操作层**：具体交互操作（可复用技能）
- **L2 原子动作层**：最小物理/感知单元
- **L1 认知层**：智能决策、规划、学习

## 🚀 快速开始

### 环境要求
- Python 3.10+
- Windows/macOS/Linux
- 网络连接（用于安装依赖和访问LLM）

### 安装步骤

1. **克隆项目**
```bash
git clone <项目地址>
cd 人类冲浪动作技能库
```

2. **安装依赖**
```bash
# 基础依赖
pip install -e .

# 开发依赖（可选）
pip install -e .[dev]

# 安装 Playwright 浏览器
playwright install
```

3. **安装系统依赖**

#### Windows
- 无需额外安装

#### macOS
- 安装 Xcode Command Line Tools
```bash
xcode-select --install
```

#### Linux
- 安装必要的系统库
```bash
# Ubuntu/Debian
sudo apt-get install -y libglib2.0-0 libnss3 libnspr4 libatk1.0-0 libatk-bridge2.0-0 libcups2 libxkbcommon0 libxcomposite1 libxrandr2 libgbm1 libpango-1.0-0 libcairo2
```

4. **安装 Tesseract OCR（用于视觉识别）**
- Windows: 下载安装 [Tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
- macOS: `brew install tesseract`
- Linux: `sudo apt-get install tesseract-ocr`

5. **配置环境变量**
```bash
# 复制环境变量示例文件
cp .env.example .env

# 编辑 .env 文件，设置 OPENAI_API_KEY
# OPENAI_API_KEY=your_api_key_here
```

## 📦 核心功能

### 1. 原子动作层 (L2)
- **MouseController**: 鼠标移动、点击、拖拽、滚动
- **KeyboardController**: 按键、输入文本、组合键
- **VisionController**: 截图、OCR、模板匹配、颜色检测
- **SystemController**: 进程管理、窗口控制、剪贴板
- **FileSystemController**: 文件读写、目录操作

### 2. 技能层 (L3)
- **BrowserSkill**: 浏览器自动化（Playwright）
- **FileSkill**: 文件操作（JSON/YAML/CSV）
- **SystemSkill**: 系统操作封装
- **DataSkill**: 文本处理、数据提取、LLM调用
- **FormSkill**: 表单自动填充

### 3. 核心组件
- **Agent**: LLM驱动的智能体，基于ReAct框架
- **Memory**: 短期/长期记忆，支持向量检索
- **Gateway**: 多通道交互入口
- **Environment**: 沙箱环境管理

## 🎯 使用示例

### 基本用法
```python
from skill_library import MouseController, KeyboardController

# 鼠标控制
mouse = MouseController()
pos = mouse.get_position()
mouse.click(100, 100)

# 键盘控制
keyboard = KeyboardController()
keyboard.type_text("Hello World")
keyboard.press("enter")
```

### 浏览器自动化
```python
from skill_library import BrowserSkill
import asyncio

async def main():
    browser = BrowserSkill()
    await browser.open_browser("https://www.baidu.com")
    await browser.type_text("#kw", "Python教程")
    await browser.click("#su")
    await browser.screenshot("search_result.png")
    await browser.close_browser()

asyncio.run(main())
```

### Agent智能体
```python
from skill_library import Agent

agent = Agent()

# 执行任务
result = agent.run("打开百度搜索Python教程")
print(result.message)

# 对话
reply = agent.chat("你好，请介绍一下自己")
print(reply)
```

### 记忆系统
```python
from skill_library import Memory

memory = Memory()

# 短期记忆
memory.remember("current_task", "搜索Python教程")

# 长期记忆
memory.remember("favorite_color", "蓝色", long_term=True)

# 用户偏好
memory.set_user_preference("language", "中文")

# 对话历史
memory.add_message("user", "你好")
memory.add_message("assistant", "你好！")
```

## 📚 示例演示

```bash
# 快速开始演示
python -m skill_library demo

# 浏览器操作演示
python examples.py flight

# 搜索并总结演示
python examples.py search

# Agent自动任务演示
python examples.py agent

# 表单填充演示
python examples.py form

# 记忆系统演示
python examples.py memory
```

## 🎮 交互式终端

```bash
python -m skill_library

# 可用命令
/help          - 显示帮助信息
/run <任务>    - 执行任务
/chat <内容>   - 对话模式
/status        - 查看状态
/skills        - 查看可用技能
/memory        - 查看记忆
/forget [key]  - 遗忘记忆
/prefer        - 查看偏好设置
/prefer <k> <v> - 设置偏好
/stop          - 停止当前任务
/export        - 导出记忆
```

## 🔧 配置选项

### 环境变量
- `OPENAI_API_KEY`: OpenAI API密钥
- `OPENAI_API_BASE`: API基础URL（默认: https://api.openai.com/v1）
- `MODEL_NAME`: LLM模型名称（默认: gpt-4）
- `SCREENSHOT_DIR`: 截图保存目录（默认: screenshots）
- `TEMP_DIR`: 临时文件目录（默认: temp）
- `DEFAULT_TIMEOUT`: 默认超时时间（默认: 30.0）
- `SAFE_MODE`: 沙箱模式（默认: true）
- `REQUIRE_CONFIRMATION`: 操作确认（默认: true）

### 配置文件
- `pyproject.toml`: 项目依赖配置
- `.env`: 环境变量配置

## 🛡️ 安全注意事项

1. **沙箱模式**：默认启用，限制危险操作
2. **权限控制**：敏感操作需要用户确认
3. **路径限制**：可设置受限路径，防止访问敏感文件
4. **应用限制**：可设置受限应用，防止启动危险程序
5. **网络安全**：外部URL访问需要确认

## 📁 项目结构

```
src/skill_library/
├── atoms/              # L2 原子动作层
│   ├── mouse.py        # 鼠标控制器
│   ├── keyboard.py     # 键盘控制器
│   ├── vision.py       # 视觉感知控制器
│   ├── system.py       # 系统控制器
│   └── filesystem.py   # 文件系统控制器
├── skills/             # L3 技能层
│   ├── browser.py      # 浏览器技能
│   ├── file.py         # 文件技能
│   ├── system.py       # 系统技能
│   ├── data.py         # 数据处理技能
│   └── form.py         # 表单技能
├── core/               # 核心组件
│   ├── agent.py        # Agent智能体
│   ├── memory.py       # 记忆模块
│   ├── gateway.py      # Gateway网关
│   └── environment.py  # 环境管理
└── utils/              # 工具模块
    ├── types.py        # 基础类型定义
    ├── config.py       # 配置管理
    └── logger.py       # 日志管理
```

## 🔍 故障排除

### 常见问题
1. **Playwright 浏览器未安装**
   ```bash
   playwright install
   ```

2. **Tesseract OCR 未安装**
   - 安装 Tesseract 并添加到系统 PATH

3. **pywin32 导入失败**（Windows）
   ```bash
   pip install pywin32
   python -m pywin32_postinstall.py -install
   ```

4. **OpenAI API 错误**
   - 检查 API 密钥是否正确
   - 检查网络连接

5. **权限错误**
   - 以管理员/root 权限运行
   - 检查文件系统权限

## 🤝 贡献

欢迎贡献代码和提出问题！

## 📄 许可证

MIT License

## 📞 支持

如有问题，请联系项目维护者。
