"""
人类上网行为拆解与模拟通用框架
Human Surfing Action Skill Library

五层模型:
- L5 意图层: 用户最终目标
- L4 任务层: 实现意图的逻辑步骤
- L3 操作层: 具体交互操作（可复用技能）
- L2 原子动作层: 最小物理/感知单元
- L1 认知层: 智能决策、规划、学习
"""

__version__ = "0.1.0"

from skill_library.atoms import (
    MouseController,
    KeyboardController,
    VisionController,
    SystemController,
    FileSystemController,
)
from skill_library.skills import (
    BrowserSkill,
    FileSkill,
    SystemSkill,
    DataSkill,
    FormSkill,
)
from skill_library.core import Agent, Memory, Gateway, Environment

__all__ = [
    "MouseController",
    "KeyboardController", 
    "VisionController",
    "SystemController",
    "FileSystemController",
    "BrowserSkill",
    "FileSkill",
    "SystemSkill",
    "DataSkill",
    "FormSkill",
    "Agent",
    "Memory",
    "Gateway",
    "Environment",
]
