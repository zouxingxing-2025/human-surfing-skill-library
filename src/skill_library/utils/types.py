"""
基础类型定义
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional
import time


@dataclass
class Position:
    x: int
    y: int
    
    def to_tuple(self) -> tuple[int, int]:
        return (self.x, self.y)
    
    @classmethod
    def from_tuple(cls, pos: tuple[int, int]) -> "Position":
        return cls(x=pos[0], y=pos[1])


@dataclass
class Region:
    x: int
    y: int
    width: int
    height: int
    
    @property
    def center(self) -> Position:
        return Position(
            x=self.x + self.width // 2,
            y=self.y + self.height // 2
        )
    
    @property
    def top_left(self) -> Position:
        return Position(x=self.x, y=self.y)
    
    @property
    def bottom_right(self) -> Position:
        return Position(
            x=self.x + self.width,
            y=self.y + self.height
        )
    
    def to_tuple(self) -> tuple[int, int, int, int]:
        return (self.x, self.y, self.width, self.height)
    
    def contains(self, pos: Position) -> bool:
        return (
            self.x <= pos.x <= self.x + self.width and
            self.y <= pos.y <= self.y + self.height
        )


class ActionStatus(Enum):
    SUCCESS = "success"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"
    PENDING = "pending"


@dataclass
class ActionResult:
    status: ActionStatus
    message: str = ""
    data: Any = None
    error: Optional[Exception] = None
    timestamp: float = field(default_factory=time.time)
    
    @property
    def success(self) -> bool:
        return self.status == ActionStatus.SUCCESS
    
    @classmethod
    def ok(cls, message: str = "", data: Any = None) -> "ActionResult":
        return cls(status=ActionStatus.SUCCESS, message=message, data=data)
    
    @classmethod
    def fail(cls, message: str, error: Optional[Exception] = None) -> "ActionResult":
        return cls(status=ActionStatus.FAILED, message=message, error=error)
    
    @classmethod
    def timeout(cls, message: str = "操作超时") -> "ActionResult":
        return cls(status=ActionStatus.TIMEOUT, message=message)


@dataclass
class SkillResult:
    success: bool
    message: str = ""
    data: Any = None
    actions: list[ActionResult] = field(default_factory=list)
    
    def add_action(self, result: ActionResult) -> None:
        self.actions.append(result)
    
    @classmethod
    def ok(cls, message: str = "", data: Any = None) -> "SkillResult":
        return cls(success=True, message=message, data=data)
    
    @classmethod
    def fail(cls, message: str, data: Any = None) -> "SkillResult":
        return cls(success=False, message=message, data=data)


@dataclass
class TaskContext:
    task_id: str
    intent: str
    current_step: int = 0
    total_steps: int = 0
    variables: dict[str, Any] = field(default_factory=dict)
    history: list[dict[str, Any]] = field(default_factory=list)
    
    def set_variable(self, key: str, value: Any) -> None:
        self.variables[key] = value
    
    def get_variable(self, key: str, default: Any = None) -> Any:
        return self.variables.get(key, default)
    
    def add_history(self, action: str, result: Any) -> None:
        self.history.append({
            "step": self.current_step,
            "action": action,
            "result": result,
            "timestamp": time.time()
        })


class MouseButton(Enum):
    LEFT = "left"
    RIGHT = "right"
    MIDDLE = "middle"


class ScrollDirection(Enum):
    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"


class KeyModifier(Enum):
    CTRL = "ctrl"
    ALT = "alt"
    SHIFT = "shift"
    WIN = "win"
