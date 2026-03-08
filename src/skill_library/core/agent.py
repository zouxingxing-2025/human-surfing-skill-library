"""
Agent智能体 - 核心组件
基于LLM的推理引擎，负责规划、决策和调用技能
"""

import json
import re
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Any, Dict, List, Callable, Union

from skill_library.core.memory import Memory
from skill_library.skills import (
    BrowserSkill,
    FileSkill,
    SystemSkill,
    DataSkill,
    FormSkill,
)
from skill_library.utils.types import SkillResult, TaskContext
from skill_library.utils.config import get_config
from skill_library.utils.logger import get_logger

logger = get_logger(__name__)


class AgentState(Enum):
    IDLE = "idle"
    PLANNING = "planning"
    EXECUTING = "executing"
    WAITING = "waiting"
    ERROR = "error"
    COMPLETED = "completed"


@dataclass
class Step:
    id: int
    description: str
    skill: Optional[str] = None
    params: Dict[str, Any] = field(default_factory=dict)
    status: str = "pending"
    result: Optional[SkillResult] = None
    retry_count: int = 0
    max_retries: int = 3


@dataclass
class Plan:
    goal: str
    steps: List[Step] = field(default_factory=list)
    current_step: int = 0
    context: Dict[str, Any] = field(default_factory=dict)


class Agent:
    """
    Agent智能体
    基于LLM的推理引擎，实现ReAct框架
    """
    
    def __init__(
        self,
        memory: Optional[Memory] = None,
        skills: Optional[Dict[str, Any]] = None,
    ):
        self.config = get_config()
        self.memory = memory or Memory()
        self.state = AgentState.IDLE
        self.current_plan: Optional[Plan] = None
        
        self._llm = None
        self._skills = skills or {}
        self._register_default_skills()
        
        self._max_iterations = 20
        self._timeout = 300.0
    
    def _register_default_skills(self) -> None:
        if "browser" not in self._skills:
            self._skills["browser"] = BrowserSkill()
        if "file" not in self._skills:
            self._skills["file"] = FileSkill()
        if "system" not in self._skills:
            self._skills["system"] = SystemSkill()
        if "data" not in self._skills:
            self._skills["data"] = DataSkill()
        if "form" not in self._skills:
            self._skills["form"] = FormSkill()
    
    def _get_llm(self):
        if self._llm is None:
            try:
                from langchain_openai import ChatOpenAI
                self._llm = ChatOpenAI(
                    model=self.config.model_name,
                    api_key=self.config.openai_api_key,
                    base_url=self.config.openai_api_base,
                    temperature=0,
                )
            except Exception as e:
                logger.warning(f"LLM初始化失败: {e}")
        return self._llm
    
    def register_skill(self, name: str, skill: Any) -> None:
        self._skills[name] = skill
        logger.info(f"注册技能: {name}")
    
    def get_available_skills(self) -> List[str]:
        return list(self._skills.keys())
    
    def get_skill_methods(self, skill_name: str) -> List[str]:
        if skill_name not in self._skills:
            return []
        
        skill = self._skills[skill_name]
        methods = []
        
        for name in dir(skill):
            if not name.startswith("_") and callable(getattr(skill, name)):
                methods.append(name)
        
        return methods
    
    def understand_intent(self, user_input: str) -> Dict[str, Any]:
        llm = self._get_llm()
        if llm is None:
            return {
                "intent": user_input,
                "entities": {},
                "confidence": 0.0
            }
        
        prompt = f"""分析用户输入，提取意图和关键实体。

用户输入：{user_input}

请以JSON格式返回分析结果：
{{
    "intent": "用户的主要意图",
    "entities": {{
        "目标": "具体目标",
        "参数": "相关参数"
    }},
    "confidence": 0.0-1.0的置信度
}}

只返回JSON，不要其他内容。"""
        
        try:
            response = llm.invoke(prompt)
            content = response.content
            
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                return json.loads(json_match.group())
        except Exception as e:
            logger.error(f"意图理解失败: {e}")
        
        return {
            "intent": user_input,
            "entities": {},
            "confidence": 0.0
        }
    
    def create_plan(self, goal: str) -> Plan:
        llm = self._get_llm()
        
        if llm is None:
            return self._create_simple_plan(goal)
        
        skills_desc = self._get_skills_description()
        
        prompt = f"""你是一个任务规划专家。请为以下目标创建执行计划。

目标：{goal}

可用技能：
{skills_desc}

请创建详细的执行步骤，每步使用JSON格式：
{{
    "steps": [
        {{
            "id": 1,
            "description": "步骤描述",
            "skill": "技能名称",
            "params": {{参数}}
        }}
    ]
}}

只返回JSON，不要其他内容。"""
        
        try:
            response = llm.invoke(prompt)
            content = response.content
            
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                plan_data = json.loads(json_match.group())
                
                steps = []
                for i, step_data in enumerate(plan_data.get("steps", [])):
                    steps.append(Step(
                        id=i + 1,
                        description=step_data.get("description", ""),
                        skill=step_data.get("skill"),
                        params=step_data.get("params", {}),
                    ))
                
                return Plan(goal=goal, steps=steps)
        except Exception as e:
            logger.error(f"规划失败: {e}")
        
        return self._create_simple_plan(goal)
    
    def _create_simple_plan(self, goal: str) -> Plan:
        return Plan(
            goal=goal,
            steps=[
                Step(
                    id=1,
                    description=f"执行任务: {goal}",
                    skill=None,
                    params={}
                )
            ]
        )
    
    def _get_skills_description(self) -> str:
        descriptions = []
        
        for skill_name, skill in self._skills.items():
            methods = self.get_skill_methods(skill_name)
            method_list = ", ".join(methods[:10])
            descriptions.append(f"- {skill_name}: {method_list}")
        
        return "\n".join(descriptions)
    
    def execute_step(self, step: Step) -> SkillResult:
        if step.skill is None:
            return SkillResult.fail("步骤未指定技能")
        
        parts = step.skill.split(".")
        if len(parts) != 2:
            return SkillResult.fail(f"无效的技能格式: {step.skill}")
        
        skill_name, method_name = parts
        
        if skill_name not in self._skills:
            return SkillResult.fail(f"未知技能: {skill_name}")
        
        skill = self._skills[skill_name]
        method = getattr(skill, method_name, None)
        
        if method is None or not callable(method):
            return SkillResult.fail(f"未知方法: {method_name}")
        
        try:
            logger.info(f"执行步骤 {step.id}: {step.description}")
            
            result = method(**step.params)
            
            if isinstance(result, SkillResult):
                return result
            else:
                return SkillResult.ok(data={"result": result})
        except Exception as e:
            logger.error(f"执行步骤失败: {e}")
            return SkillResult.fail(f"执行失败: {e}")
    
    def execute_plan(self, plan: Plan) -> SkillResult:
        self.current_plan = plan
        self.state = AgentState.EXECUTING
        
        results = []
        
        for i, step in enumerate(plan.steps):
            plan.current_step = i
            step.status = "executing"
            
            result = self.execute_step(step)
            step.result = result
            
            if result.success:
                step.status = "completed"
                results.append({
                    "step": step.id,
                    "description": step.description,
                    "success": True,
                })
                
                if result.data:
                    plan.context.update(result.data)
            else:
                step.status = "failed"
                step.retry_count += 1
                
                if step.retry_count < step.max_retries:
                    logger.info(f"重试步骤 {step.id}")
                    result = self.execute_step(step)
                    step.result = result
                    
                    if result.success:
                        step.status = "completed"
                        results.append({
                            "step": step.id,
                            "description": step.description,
                            "success": True,
                        })
                        continue
                
                results.append({
                    "step": step.id,
                    "description": step.description,
                    "success": False,
                    "error": result.message,
                })
                
                adjust_result = self._adjust_plan(plan, step, result)
                if not adjust_result.success:
                    self.state = AgentState.ERROR
                    return SkillResult.fail(
                        f"步骤 {step.id} 失败: {result.message}",
                        data={"results": results}
                    )
        
        self.state = AgentState.COMPLETED
        return SkillResult.ok(
            message="计划执行完成",
            data={"results": results, "context": plan.context}
        )
    
    def _adjust_plan(self, plan: Plan, failed_step: Step, error: SkillResult) -> SkillResult:
        llm = self._get_llm()
        if llm is None:
            return SkillResult.fail("无法调整计划")
        
        prompt = f"""执行计划时遇到错误，请分析并调整计划。

目标：{plan.goal}
失败步骤：{failed_step.description}
错误信息：{error.message}

已完成步骤：
{json.dumps([s.description for s in plan.steps[:plan.current_step]], ensure_ascii=False)}

剩余步骤：
{json.dumps([s.description for s in plan.steps[plan.current_step + 1:]], ensure_ascii=False)}

请提供调整建议：
{{
    "action": "skip/retry/abort/modify",
    "reason": "原因",
    "new_steps": []
}}"""
        
        try:
            response = llm.invoke(prompt)
            content = response.content
            
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                adjustment = json.loads(json_match.group())
                
                action = adjustment.get("action", "abort")
                
                if action == "skip":
                    return SkillResult.ok(message="跳过失败步骤")
                elif action == "abort":
                    return SkillResult.fail("计划终止")
                elif action == "modify":
                    new_steps = adjustment.get("new_steps", [])
                    for i, step_data in enumerate(new_steps):
                        new_step = Step(
                            id=len(plan.steps) + i + 1,
                            description=step_data.get("description", ""),
                            skill=step_data.get("skill"),
                            params=step_data.get("params", {}),
                        )
                        plan.steps.append(new_step)
                    
                    return SkillResult.ok(message="计划已调整")
        except Exception as e:
            logger.error(f"调整计划失败: {e}")
        
        return SkillResult.fail("无法调整计划")
    
    def run(self, goal: str) -> SkillResult:
        logger.info(f"开始执行任务: {goal}")
        
        self.memory.add_message("user", goal)
        
        self.state = AgentState.PLANNING
        plan = self.create_plan(goal)
        
        self.memory.remember(
            f"plan:{time.time()}",
            {"goal": goal, "steps": [s.description for s in plan.steps]},
            long_term=True,
            tags=["plan"]
        )
        
        result = self.execute_plan(plan)
        
        self.memory.add_message(
            "assistant",
            result.message,
            metadata={"success": result.success, "data": result.data}
        )
        
        return result
    
    def chat(self, message: str) -> str:
        llm = self._get_llm()
        if llm is None:
            return "LLM未初始化，请配置OPENAI_API_KEY"
        
        self.memory.add_message("user", message)
        
        conversation = self.memory.get_conversation(limit=10)
        context = self._build_context()
        
        messages = []
        for msg in conversation:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        if context:
            messages.insert(0, {
                "role": "system",
                "content": f"当前上下文：\n{context}"
            })
        
        try:
            response = llm.invoke(messages)
            reply = response.content
            
            self.memory.add_message("assistant", reply)
            
            return reply
        except Exception as e:
            logger.error(f"对话失败: {e}")
            return f"对话失败: {e}"
    
    def _build_context(self) -> str:
        context_parts = []
        
        if self.current_plan:
            context_parts.append(f"当前目标: {self.current_plan.goal}")
            context_parts.append(f"当前步骤: {self.current_plan.current_step + 1}/{len(self.current_plan.steps)}")
        
        recent_memories = self.memory.get_recent_memories(limit=5)
        if recent_memories:
            memory_items = [f"- {m.key}: {str(m.value)[:50]}" for m in recent_memories]
            context_parts.append(f"最近记忆:\n" + "\n".join(memory_items))
        
        return "\n\n".join(context_parts)
    
    def stop(self) -> None:
        self.state = AgentState.IDLE
        if self.current_plan:
            logger.info(f"任务已停止: {self.current_plan.goal}")
    
    def get_status(self) -> Dict[str, Any]:
        return {
            "state": self.state.value,
            "current_plan": {
                "goal": self.current_plan.goal if self.current_plan else None,
                "current_step": self.current_plan.current_step if self.current_plan else 0,
                "total_steps": len(self.current_plan.steps) if self.current_plan else 0,
            },
            "available_skills": self.get_available_skills(),
        }
    
    def learn(self, key: str, value: Any, tags: Optional[List[str]] = None) -> bool:
        return self.memory.remember(key, value, long_term=True, tags=tags)
    
    def recall(self, key: str, default: Any = None) -> Any:
        return self.memory.recall(key, default)
    
    def set_preference(self, key: str, value: Any) -> bool:
        return self.memory.set_user_preference(key, value)
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        return self.memory.get_user_preference(key, default)
