"""
示例：订机票任务演示
展示如何使用技能库完成复杂任务
"""

import asyncio
from pathlib import Path

from skill_library import (
    BrowserSkill,
    FormSkill,
    SystemSkill,
    Agent,
    Memory,
    Gateway,
)
from skill_library.utils.types import Region


async def book_flight_demo():
    """
    订机票任务演示
    """
    print("=" * 60)
    print("  订机票任务演示")
    print("=" * 60)
    print()
    
    browser = BrowserSkill()
    form = FormSkill()
    
    print("步骤1: 打开携程网站...")
    result = await browser.open_browser(url="https://flights.ctrip.com")
    if not result.success:
        print(f"  失败: {result.message}")
        return
    print("  成功打开网站")
    
    await asyncio.sleep(3)
    
    print("\n步骤2: 选择出发城市...")
    result = await browser.click('[data-flight="fromCity"]')
    if result.success:
        await browser.type_text('input[placeholder*="出发"]', "北京")
        await asyncio.sleep(1)
        await browser.press_key("Enter")
    print("  已选择北京")
    
    print("\n步骤3: 选择目的城市...")
    result = await browser.click('[data-flight="toCity"]')
    if result.success:
        await browser.type_text('input[placeholder*="到达"]', "上海")
        await asyncio.sleep(1)
        await browser.press_key("Enter")
    print("  已选择上海")
    
    print("\n步骤4: 选择日期...")
    result = await browser.click('[data-flight="date"]')
    if result.success:
        await asyncio.sleep(1)
        await browser.click('[data-date="next-week"]')
    print("  已选择下周")
    
    print("\n步骤5: 点击搜索...")
    result = await browser.click('[data-flight="search"]')
    print("  正在搜索航班...")
    
    await asyncio.sleep(5)
    
    print("\n步骤6: 截图保存结果...")
    result = await browser.screenshot("flight_results.png")
    if result.success:
        print(f"  截图保存到: {result.data['path']}")
    
    print("\n步骤7: 关闭浏览器...")
    await browser.close_browser()
    
    print("\n任务演示完成！")


async def search_and_summarize():
    """
    搜索并总结信息演示
    """
    print("=" * 60)
    print("  搜索并总结信息演示")
    print("=" * 60)
    print()
    
    from skill_library import DataSkill
    
    browser = BrowserSkill()
    data = DataSkill()
    
    print("步骤1: 打开搜索引擎...")
    await browser.open_browser(url="https://www.baidu.com")
    await asyncio.sleep(2)
    
    print("\n步骤2: 搜索关键词...")
    await browser.type_text("#kw", "Python异步编程最佳实践")
    await browser.click("#su")
    await asyncio.sleep(3)
    
    print("\n步骤3: 获取搜索结果文本...")
    result = await browser.get_text("#content_left")
    if result.success:
        text = result.data.get("text", "")
        print(f"  获取到 {len(text)} 个字符")
    
    print("\n步骤4: 总结内容...")
    if text:
        summary = data.summarize(text, max_length=200)
        if summary.success:
            print(f"  总结: {summary.data.get('summary', '')[:200]}...")
    
    print("\n步骤5: 关闭浏览器...")
    await browser.close_browser()
    
    print("\n任务完成！")


def agent_task_demo():
    """
    Agent自动任务演示
    """
    print("=" * 60)
    print("  Agent自动任务演示")
    print("=" * 60)
    print()
    
    memory = Memory()
    agent = Agent(memory=memory)
    
    print("设置用户偏好...")
    agent.set_preference("preferred_browser", "chrome")
    agent.set_preference("language", "中文")
    
    print("\n可用技能:")
    for skill in agent.get_available_skills():
        print(f"  - {skill}")
    
    print("\n创建任务计划...")
    plan = agent.create_plan("打开记事本，写入'Hello World'，然后保存")
    
    print(f"\n目标: {plan.goal}")
    print("步骤:")
    for step in plan.steps:
        print(f"  {step.id}. {step.description}")
        if step.skill:
            print(f"     技能: {step.skill}")
    
    print("\n对话演示:")
    reply = agent.chat("你好，请告诉我你能做什么？")
    print(f"  Agent: {reply[:300]}...")
    
    memory.close()
    print("\n演示完成！")


def form_filling_demo():
    """
    表单自动填充演示
    """
    print("=" * 60)
    print("  表单自动填充演示")
    print("=" * 60)
    print()
    
    form = FormSkill()
    
    print("模拟注册表单填充:")
    
    fields = {
        "username": {
            "region": Region(x=100, y=100, width=200, height=30),
            "value": "testuser123",
            "clear_first": True
        },
        "email": {
            "region": Region(x=100, y=150, width=200, height=30),
            "value": "test@example.com",
            "clear_first": True
        },
        "phone": {
            "region": Region(x=100, y=200, width=200, height=30),
            "value": "13800138000",
            "clear_first": True
        },
    }
    
    print("\n字段配置:")
    for name, config in fields.items():
        print(f"  {name}: {config['value']}")
    
    print("\n注意: 实际运行需要可见窗口")
    print("使用方法: form.fill_form(fields)")
    
    print("\n演示完成！")


def memory_demo():
    """
    记忆系统演示
    """
    print("=" * 60)
    print("  记忆系统演示")
    print("=" * 60)
    print()
    
    memory = Memory()
    
    print("1. 短期记忆 (当前会话):")
    memory.remember("current_url", "https://www.example.com")
    memory.remember("login_status", True)
    memory.remember("cart_items", ["商品A", "商品B"])
    
    print(f"   当前URL: {memory.recall('current_url')}")
    print(f"   登录状态: {memory.recall('login_status')}")
    print(f"   购物车: {memory.recall('cart_items')}")
    
    print("\n2. 长期记忆 (持久化存储):")
    memory.remember(
        "user_profile",
        {"name": "张三", "age": 25, "city": "北京"},
        long_term=True,
        tags=["profile", "user"]
    )
    
    profile = memory.recall("user_profile")
    print(f"   用户资料: {profile}")
    
    print("\n3. 用户偏好:")
    memory.set_user_preference("theme", "dark")
    memory.set_user_preference("font_size", "medium")
    memory.set_user_preference("notifications", True)
    
    print(f"   主题: {memory.get_user_preference('theme')}")
    print(f"   字体大小: {memory.get_user_preference('font_size')}")
    
    print("\n4. 对话历史:")
    memory.add_message("user", "我想订一张机票")
    memory.add_message("assistant", "好的，请问您要从哪里出发？")
    memory.add_message("user", "从北京到上海")
    memory.add_message("assistant", "好的，请问您要什么时候出发？")
    
    print("   最近对话:")
    for msg in memory.get_conversation(limit=4):
        print(f"   [{msg['role']}]: {msg['content']}")
    
    print("\n5. 记忆搜索:")
    memory.remember("flight_search_history", "北京-上海 2024-01-15", long_term=True, tags=["flight"])
    memory.remember("hotel_search_history", "上海酒店 2024-01-15", long_term=True, tags=["hotel"])
    
    results = memory.search_by_tags(["flight"])
    print(f"   搜索标签 'flight': 找到 {len(results)} 条记录")
    
    memory.close()
    print("\n演示完成！")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        demo = sys.argv[1]
        
        if demo == "flight":
            asyncio.run(book_flight_demo())
        elif demo == "search":
            asyncio.run(search_and_summarize())
        elif demo == "agent":
            agent_task_demo()
        elif demo == "form":
            form_filling_demo()
        elif demo == "memory":
            memory_demo()
        else:
            print(f"未知演示: {demo}")
            print("可用演示: flight, search, agent, form, memory")
    else:
        print("人类上网行为模拟系统 - 示例演示")
        print()
        print("可用演示:")
        print("  python examples.py flight   - 订机票任务演示")
        print("  python examples.py search   - 搜索并总结演示")
        print("  python examples.py agent    - Agent自动任务演示")
        print("  python examples.py form     - 表单填充演示")
        print("  python examples.py memory   - 记忆系统演示")
