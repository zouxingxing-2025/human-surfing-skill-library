"""
人类上网行为模拟系统 - 主入口
"""

import asyncio
import sys
from pathlib import Path

from skill_library import (
    MouseController,
    KeyboardController,
    VisionController,
    SystemController,
    FileSystemController,
    BrowserSkill,
    FileSkill,
    SystemSkill,
    DataSkill,
    FormSkill,
    Agent,
    Memory,
    Gateway,
    Environment,
)
from skill_library.utils.config import Config, get_config, set_config
from skill_library.utils.logger import init_logging, get_logger
from skill_library.utils.types import Region, Position


def main():
    config = Config.from_env(Path.cwd())
    config.ensure_dirs()
    set_config(config)
    
    init_logging()
    logger = get_logger()
    
    print("=" * 60)
    print("  人类上网行为模拟系统 - Human Surfing Skill Library")
    print("  版本: 0.1.0")
    print("=" * 60)
    print()
    
    gateway = Gateway()
    
    try:
        gateway.run_cli()
    except KeyboardInterrupt:
        print("\n程序已退出")
    finally:
        gateway.close()


def quick_start():
    """
    快速开始示例
    """
    print("=== 快速开始示例 ===\n")
    
    mouse = MouseController()
    keyboard = KeyboardController()
    vision = VisionController()
    system = SystemController()
    
    print("1. 获取鼠标位置:")
    pos = mouse.get_position()
    print(f"   当前位置: ({pos.x}, {pos.y})")
    
    print("\n2. 获取屏幕尺寸:")
    size = vision.screen_size()
    print(f"   屏幕尺寸: {size[0]}x{size[1]}")
    
    print("\n3. 截图:")
    result = vision.capture_and_save("demo_screenshot.png")
    if result.success:
        print(f"   截图保存到: {result.data['path']}")
    
    print("\n4. 获取剪贴板内容:")
    result = system.get_clipboard()
    if result.success:
        print(f"   剪贴板: {result.data['text'][:50]}...")
    
    print("\n5. 系统信息:")
    result = system.get_system_info()
    if result.success:
        print(f"   系统: {result.data['system']} {result.data['release']}")
    
    print("\n完成！")


def demo_browser():
    """
    浏览器操作示例
    """
    print("=== 浏览器操作示例 ===\n")
    
    async def run_demo():
        browser = BrowserSkill()
        
        print("1. 启动浏览器...")
        result = await browser.open_browser(url="https://www.baidu.com")
        print(f"   结果: {result.message}")
        
        if result.success:
            await asyncio.sleep(2)
            
            print("\n2. 搜索...")
            result = await browser.type_text("#kw", "Python教程")
            print(f"   输入搜索词: {result.message}")
            
            result = await browser.click("#su")
            print(f"   点击搜索: {result.message}")
            
            await asyncio.sleep(2)
            
            print("\n3. 截图...")
            result = await browser.screenshot("search_result.png")
            print(f"   截图保存: {result.message}")
            
            print("\n4. 关闭浏览器...")
            result = await browser.close_browser()
            print(f"   结果: {result.message}")
    
    asyncio.run(run_demo())


def demo_form():
    """
    表单操作示例
    """
    print("=== 表单操作示例 ===\n")
    
    form = FormSkill()
    
    print("模拟表单填充:")
    print("  form.fill_field(region, '张三')")
    print("  form.fill_field(region, 'zhangsan@example.com')")
    print("  form.click_button('提交')")
    print("\n注意: 需要实际窗口才能执行")


def demo_memory():
    """
    记忆模块示例
    """
    print("=== 记忆模块示例 ===\n")
    
    memory = Memory()
    
    print("1. 短期记忆:")
    memory.remember("current_task", "搜索Python教程")
    memory.remember("user_name", "张三")
    
    print(f"   当前任务: {memory.recall('current_task')}")
    print(f"   用户名: {memory.recall('user_name')}")
    
    print("\n2. 长期记忆:")
    memory.remember("favorite_color", "蓝色", long_term=True, tags=["preference"])
    memory.remember("favorite_food", "火锅", long_term=True, tags=["preference"])
    
    print(f"   喜欢的颜色: {memory.recall('favorite_color')}")
    
    print("\n3. 用户偏好:")
    memory.set_user_preference("language", "中文")
    memory.set_user_preference("theme", "dark")
    
    print(f"   语言: {memory.get_user_preference('language')}")
    print(f"   主题: {memory.get_user_preference('theme')}")
    
    print("\n4. 对话历史:")
    memory.add_message("user", "你好")
    memory.add_message("assistant", "你好！有什么可以帮助你的？")
    
    history = memory.get_conversation()
    for msg in history:
        print(f"   [{msg['role']}]: {msg['content']}")
    
    memory.close()
    print("\n完成！")


def demo_agent():
    """
    Agent智能体示例
    """
    print("=== Agent智能体示例 ===\n")
    
    agent = Agent()
    
    print("1. 可用技能:")
    skills = agent.get_available_skills()
    for skill in skills:
        print(f"   - {skill}")
    
    print("\n2. 意图理解:")
    intent = agent.understand_intent("帮我打开百度搜索Python教程")
    print(f"   意图: {intent['intent']}")
    print(f"   置信度: {intent['confidence']}")
    
    print("\n3. 任务规划:")
    plan = agent.create_plan("打开记事本并写入Hello World")
    print(f"   目标: {plan.goal}")
    print(f"   步骤数: {len(plan.steps)}")
    for step in plan.steps:
        print(f"   - 步骤{step.id}: {step.description}")
    
    print("\n4. 对话:")
    reply = agent.chat("你好，请介绍一下你自己")
    print(f"   回复: {reply[:200]}...")
    
    print("\n完成！")


def demo_environment():
    """
    环境管理示例
    """
    print("=== 环境管理示例 ===\n")
    
    env = Environment()
    
    print("1. 环境状态:")
    state = env.get_state()
    print(f"   操作系统: {state.os_name}")
    print(f"   屏幕尺寸: {state.screen_width}x{state.screen_height}")
    print(f"   鼠标位置: ({state.mouse_x}, {state.mouse_y})")
    
    print("\n2. 权限管理:")
    print(f"   鼠标操作: {env.check_permission('mouse')}")
    print(f"   键盘操作: {env.check_permission('keyboard')}")
    print(f"   文件读取: {env.check_permission('file_read')}")
    
    print("\n3. 系统信息:")
    info = env.get_system_info()
    print(f"   处理器: {info.get('processor', 'N/A')}")
    print(f"   Python版本: {info.get('python_version', 'N/A')}")
    
    print("\n4. 创建快照:")
    snapshot = env.create_snapshot()
    print(f"   时间戳: {snapshot['timestamp']}")
    print(f"   状态: {snapshot['state']}")
    
    print("\n完成！")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "demo":
            if len(sys.argv) > 2:
                demo_name = sys.argv[2]
                if demo_name == "browser":
                    demo_browser()
                elif demo_name == "form":
                    demo_form()
                elif demo_name == "memory":
                    demo_memory()
                elif demo_name == "agent":
                    demo_agent()
                elif demo_name == "environment":
                    demo_environment()
                else:
                    print(f"未知示例: {demo_name}")
                    print("可用示例: browser, form, memory, agent, environment")
            else:
                quick_start()
        elif command == "cli":
            main()
        else:
            print(f"未知命令: {command}")
            print("可用命令: demo, cli")
    else:
        main()
