"""
Gateway网关 - 核心组件
用户交互入口/出口，支持多通道交互
"""

import asyncio
import json
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Any, Dict, List, Callable, Union
from datetime import datetime

from skill_library.core.agent import Agent
from skill_library.core.memory import Memory
from skill_library.utils.types import SkillResult
from skill_library.utils.config import get_config
from skill_library.utils.logger import get_logger

logger = get_logger(__name__)


class ChannelType(Enum):
    CLI = "cli"
    WEB = "web"
    API = "api"
    CHAT = "chat"


@dataclass
class Message:
    id: str
    channel: ChannelType
    sender: str
    content: str
    timestamp: float = field(default_factory=lambda: datetime.now().timestamp())
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "channel": self.channel.value,
            "sender": self.sender,
            "content": self.content,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
        }


@dataclass
class Response:
    message: Message
    reply: str
    success: bool = True
    data: Optional[Dict[str, Any]] = None
    actions: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "message": self.message.to_dict(),
            "reply": self.reply,
            "success": self.success,
            "data": self.data,
            "actions": self.actions,
        }


class Gateway:
    """
    Gateway网关
    用户交互入口/出口，支持多通道交互
    """
    
    def __init__(
        self,
        agent: Optional[Agent] = None,
        memory: Optional[Memory] = None,
    ):
        self.config = get_config()
        self.agent = agent or Agent(memory=memory)
        self.memory = self.agent.memory
        
        self._message_handlers: Dict[ChannelType, List[Callable]] = {
            ChannelType.CLI: [],
            ChannelType.WEB: [],
            ChannelType.API: [],
            ChannelType.CHAT: [],
        }
        
        self._message_history: List[Message] = []
        self._response_history: List[Response] = []
        
        self._message_counter = 0
        self._running = False
    
    def _generate_message_id(self) -> str:
        self._message_counter += 1
        return f"msg_{self._message_counter}_{int(datetime.now().timestamp())}"
    
    def register_handler(
        self,
        channel: ChannelType,
        handler: Callable[[Message], Response],
    ) -> None:
        self._message_handlers[channel].append(handler)
        logger.info(f"注册消息处理器: {channel.value}")
    
    def process_message(
        self,
        content: str,
        channel: ChannelType = ChannelType.CLI,
        sender: str = "user",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Response:
        message = Message(
            id=self._generate_message_id(),
            channel=channel,
            sender=sender,
            content=content,
            metadata=metadata or {},
        )
        
        self._message_history.append(message)
        self.memory.add_message(sender, content, metadata)
        
        for handler in self._message_handlers[channel]:
            try:
                response = handler(message)
                if response:
                    self._response_history.append(response)
                    return response
            except Exception as e:
                logger.error(f"消息处理器异常: {e}")
        
        is_command = content.startswith("/")
        
        if is_command:
            response = self._handle_command(message)
        else:
            response = self._handle_chat(message)
        
        self._response_history.append(response)
        return response
    
    def _handle_command(self, message: Message) -> Response:
        content = message.content.strip()
        parts = content.split(maxsplit=1)
        command = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""
        
        if command == "/help":
            reply = self._get_help_text()
            return Response(message=message, reply=reply)
        
        elif command == "/run":
            if not args:
                return Response(
                    message=message,
                    reply="请提供要执行的任务描述",
                    success=False
                )
            
            result = self.agent.run(args)
            return Response(
                message=message,
                reply=result.message,
                success=result.success,
                data=result.data
            )
        
        elif command == "/chat":
            if not args:
                return Response(
                    message=message,
                    reply="请提供对话内容",
                    success=False
                )
            
            reply = self.agent.chat(args)
            return Response(message=message, reply=reply)
        
        elif command == "/status":
            status = self.agent.get_status()
            reply = json.dumps(status, indent=2, ensure_ascii=False)
            return Response(message=message, reply=reply)
        
        elif command == "/skills":
            skills = self.agent.get_available_skills()
            reply = "可用技能:\n" + "\n".join(f"- {s}" for s in skills)
            return Response(message=message, reply=reply)
        
        elif command == "/memory":
            memories = self.memory.get_recent_memories(limit=10)
            if memories:
                lines = [f"- {m.key}: {str(m.value)[:50]}" for m in memories]
                reply = "最近记忆:\n" + "\n".join(lines)
            else:
                reply = "暂无记忆"
            return Response(message=message, reply=reply)
        
        elif command == "/forget":
            if args:
                success = self.memory.forget(args)
                reply = f"已遗忘: {args}" if success else f"未找到: {args}"
            else:
                self.memory.clear_all()
                reply = "已清空所有记忆"
            return Response(message=message, reply=reply)
        
        elif command == "/prefer":
            if not args:
                prefs = {}
                for key in self.memory.long_term.get_all_keys():
                    if key.startswith("user_pref:"):
                        prefs[key[10:]] = self.memory.recall(key)
                reply = "用户偏好:\n" + json.dumps(prefs, indent=2, ensure_ascii=False)
            else:
                parts = args.split(maxsplit=1)
                if len(parts) == 2:
                    key, value = parts
                    self.agent.set_preference(key, value)
                    reply = f"已设置偏好: {key} = {value}"
                else:
                    value = self.agent.get_preference(parts[0])
                    reply = f"{parts[0]} = {value}"
            return Response(message=message, reply=reply)
        
        elif command == "/stop":
            self.agent.stop()
            return Response(message=message, reply="任务已停止")
        
        elif command == "/export":
            data = self.memory.export_memories()
            reply = json.dumps(data, indent=2, ensure_ascii=False)
            return Response(message=message, reply=reply)
        
        else:
            return Response(
                message=message,
                reply=f"未知命令: {command}\n输入 /help 查看可用命令",
                success=False
            )
    
    def _handle_chat(self, message: Message) -> Response:
        reply = self.agent.chat(message.content)
        return Response(message=message, reply=reply)
    
    def _get_help_text(self) -> str:
        return """
可用命令:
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

示例:
  /run 打开百度搜索Python教程
  /chat 你好，请介绍一下自己
  /prefer language 中文
"""
    
    def run_cli(self) -> None:
        print("=" * 50)
        print("人类上网行为模拟系统 - 交互式终端")
        print("输入 /help 查看可用命令")
        print("=" * 50)
        
        self._running = True
        
        while self._running:
            try:
                content = input("\n> ").strip()
                
                if not content:
                    continue
                
                if content.lower() in ["exit", "quit", "退出"]:
                    print("再见！")
                    break
                
                response = self.process_message(content, ChannelType.CLI)
                
                print(f"\n{response.reply}")
                
                if response.data:
                    print(f"\n数据: {json.dumps(response.data, indent=2, ensure_ascii=False)[:500]}")
            
            except KeyboardInterrupt:
                print("\n\n已中断")
                break
            except EOFError:
                break
        
        self._running = False
    
    async def process_websocket(
        self,
        websocket: Any,
        path: str = "/",
    ) -> None:
        self._running = True
        
        while self._running:
            try:
                data = await websocket.recv()
                message_data = json.loads(data)
                
                response = self.process_message(
                    content=message_data.get("content", ""),
                    channel=ChannelType.WEB,
                    sender=message_data.get("sender", "user"),
                    metadata=message_data.get("metadata"),
                )
                
                await websocket.send(json.dumps(response.to_dict(), ensure_ascii=False))
            
            except Exception as e:
                logger.error(f"WebSocket错误: {e}")
                break
        
        self._running = False
    
    def handle_api_request(
        self,
        content: str,
        sender: str = "api",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        response = self.process_message(
            content=content,
            channel=ChannelType.API,
            sender=sender,
            metadata=metadata,
        )
        
        return response.to_dict()
    
    def get_history(
        self,
        limit: int = 100,
        channel: Optional[ChannelType] = None,
    ) -> List[Dict[str, Any]]:
        messages = self._message_history[-limit:]
        
        if channel:
            messages = [m for m in messages if m.channel == channel]
        
        return [m.to_dict() for m in messages]
    
    def get_responses(
        self,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        return [r.to_dict() for r in self._response_history[-limit:]]
    
    def broadcast(
        self,
        content: str,
        channels: Optional[List[ChannelType]] = None,
    ) -> None:
        target_channels = channels or list(ChannelType)
        
        for channel in target_channels:
            message = Message(
                id=self._generate_message_id(),
                channel=channel,
                sender="system",
                content=content,
            )
            
            self._message_history.append(message)
            
            for handler in self._message_handlers[channel]:
                try:
                    handler(message)
                except Exception as e:
                    logger.error(f"广播处理器异常: {e}")
    
    def stop(self) -> None:
        self._running = False
        self.agent.stop()
    
    def close(self) -> None:
        self.stop()
        self.memory.close()
