"""
鼠标控制器 - L2原子动作层
实现鼠标移动、点击、滚动等原子操作
"""

import random
import time
from typing import Optional, Union

import pyautogui

from skill_library.utils.types import (
    ActionResult,
    ActionStatus,
    MouseButton,
    Position,
    Region,
    ScrollDirection,
)
from skill_library.utils.config import get_config
from skill_library.utils.logger import get_logger

logger = get_logger(__name__)


class MouseController:
    """
    鼠标控制器
    提供鼠标移动、点击、滚动等原子操作
    """
    
    def __init__(
        self,
        click_delay: Optional[float] = None,
        move_duration: float = 0.3,
        random_offset: int = 3,
    ):
        self.config = get_config()
        self.click_delay = click_delay or self.config.click_delay
        self.move_duration = move_duration
        self.random_offset = random_offset
        
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.01
    
    def get_position(self) -> Position:
        x, y = pyautogui.position()
        return Position(x=x, y=y)
    
    def move(
        self,
        x: int,
        y: int,
        duration: Optional[float] = None,
        randomize: bool = True,
    ) -> ActionResult:
        try:
            target_x = x
            target_y = y
            
            if randomize and self.random_offset > 0:
                target_x += random.randint(-self.random_offset, self.random_offset)
                target_y += random.randint(-self.random_offset, self.random_offset)
            
            move_duration = duration if duration is not None else self.move_duration
            
            pyautogui.moveTo(
                target_x,
                target_y,
                duration=move_duration,
            )
            
            logger.debug(f"鼠标移动到 ({target_x}, {target_y})")
            return ActionResult.ok(
                message=f"鼠标移动到 ({target_x}, {target_y})",
                data=Position(x=target_x, y=target_y)
            )
        except Exception as e:
            logger.error(f"鼠标移动失败: {e}")
            return ActionResult.fail(f"鼠标移动失败: {e}", error=e)
    
    def move_to_position(
        self,
        position: Position,
        duration: Optional[float] = None,
        randomize: bool = True,
    ) -> ActionResult:
        return self.move(position.x, position.y, duration, randomize)
    
    def move_to_region_center(
        self,
        region: Region,
        duration: Optional[float] = None,
        randomize: bool = True,
    ) -> ActionResult:
        center = region.center
        return self.move(center.x, center.y, duration, randomize)
    
    def move_relative(
        self,
        dx: int,
        dy: int,
        duration: Optional[float] = None,
    ) -> ActionResult:
        try:
            current = self.get_position()
            return self.move(
                current.x + dx,
                current.y + dy,
                duration,
                randomize=False
            )
        except Exception as e:
            logger.error(f"相对移动失败: {e}")
            return ActionResult.fail(f"相对移动失败: {e}", error=e)
    
    def click(
        self,
        x: Optional[int] = None,
        y: Optional[int] = None,
        button: Union[MouseButton, str] = MouseButton.LEFT,
        clicks: int = 1,
        delay: Optional[float] = None,
    ) -> ActionResult:
        try:
            btn = button.value if isinstance(button, MouseButton) else button
            click_delay = delay if delay is not None else self.click_delay
            
            if x is not None and y is not None:
                self.move(x, y, randomize=True)
                time.sleep(click_delay)
            
            pyautogui.click(button=btn, clicks=clicks)
            
            pos = self.get_position()
            logger.debug(f"鼠标点击 ({pos.x}, {pos.y}), 按钮: {btn}, 次数: {clicks}")
            return ActionResult.ok(
                message=f"鼠标点击 ({pos.x}, {pos.y})",
                data={"position": pos, "button": btn, "clicks": clicks}
            )
        except Exception as e:
            logger.error(f"鼠标点击失败: {e}")
            return ActionResult.fail(f"鼠标点击失败: {e}", error=e)
    
    def click_position(
        self,
        position: Position,
        button: Union[MouseButton, str] = MouseButton.LEFT,
        clicks: int = 1,
        delay: Optional[float] = None,
    ) -> ActionResult:
        return self.click(position.x, position.y, button, clicks, delay)
    
    def click_region(
        self,
        region: Region,
        button: Union[MouseButton, str] = MouseButton.LEFT,
        clicks: int = 1,
        delay: Optional[float] = None,
    ) -> ActionResult:
        center = region.center
        return self.click(center.x, center.y, button, clicks, delay)
    
    def double_click(
        self,
        x: Optional[int] = None,
        y: Optional[int] = None,
        delay: Optional[float] = None,
    ) -> ActionResult:
        return self.click(x, y, MouseButton.LEFT, clicks=2, delay=delay)
    
    def right_click(
        self,
        x: Optional[int] = None,
        y: Optional[int] = None,
        delay: Optional[float] = None,
    ) -> ActionResult:
        return self.click(x, y, MouseButton.RIGHT, clicks=1, delay=delay)
    
    def middle_click(
        self,
        x: Optional[int] = None,
        y: Optional[int] = None,
        delay: Optional[float] = None,
    ) -> ActionResult:
        return self.click(x, y, MouseButton.MIDDLE, clicks=1, delay=delay)
    
    def drag(
        self,
        start_x: int,
        start_y: int,
        end_x: int,
        end_y: int,
        duration: float = 0.5,
        button: Union[MouseButton, str] = MouseButton.LEFT,
    ) -> ActionResult:
        try:
            btn = button.value if isinstance(button, MouseButton) else button
            
            pyautogui.moveTo(start_x, start_y)
            time.sleep(0.1)
            pyautogui.drag(
                end_x - start_x,
                end_y - start_y,
                duration=duration,
                button=btn
            )
            
            logger.debug(f"鼠标拖拽从 ({start_x}, {start_y}) 到 ({end_x}, {end_y})")
            return ActionResult.ok(
                message=f"鼠标拖拽完成",
                data={
                    "start": Position(x=start_x, y=start_y),
                    "end": Position(x=end_x, y=end_y)
                }
            )
        except Exception as e:
            logger.error(f"鼠标拖拽失败: {e}")
            return ActionResult.fail(f"鼠标拖拽失败: {e}", error=e)
    
    def drag_positions(
        self,
        start: Position,
        end: Position,
        duration: float = 0.5,
        button: Union[MouseButton, str] = MouseButton.LEFT,
    ) -> ActionResult:
        return self.drag(start.x, start.y, end.x, end.y, duration, button)
    
    def scroll(
        self,
        amount: int,
        direction: Union[ScrollDirection, str] = ScrollDirection.DOWN,
        x: Optional[int] = None,
        y: Optional[int] = None,
    ) -> ActionResult:
        try:
            if x is not None and y is not None:
                self.move(x, y)
            
            dir_value = direction.value if isinstance(direction, ScrollDirection) else direction
            
            if dir_value in (ScrollDirection.UP.value, ScrollDirection.RIGHT.value):
                scroll_amount = amount
            else:
                scroll_amount = -amount
            
            pyautogui.scroll(scroll_amount)
            
            logger.debug(f"鼠标滚动: {direction} {amount}")
            return ActionResult.ok(
                message=f"鼠标滚动 {direction.value} {amount}次",
                data={"amount": amount, "direction": dir_value}
            )
        except Exception as e:
            logger.error(f"鼠标滚动失败: {e}")
            return ActionResult.fail(f"鼠标滚动失败: {e}", error=e)
    
    def scroll_up(self, amount: Optional[int] = None) -> ActionResult:
        scroll_amount = amount or self.config.scroll_amount
        return self.scroll(scroll_amount, ScrollDirection.UP)
    
    def scroll_down(self, amount: Optional[int] = None) -> ActionResult:
        scroll_amount = amount or self.config.scroll_amount
        return self.scroll(scroll_amount, ScrollDirection.DOWN)
    
    def horizontal_scroll(
        self,
        amount: int,
        direction: Union[ScrollDirection, str] = ScrollDirection.RIGHT,
    ) -> ActionResult:
        try:
            dir_value = direction.value if isinstance(direction, ScrollDirection) else direction
            
            if dir_value == ScrollDirection.RIGHT.value:
                scroll_amount = amount
            else:
                scroll_amount = -amount
            
            pyautogui.hscroll(scroll_amount)
            
            logger.debug(f"鼠标水平滚动: {direction} {amount}")
            return ActionResult.ok(
                message=f"鼠标水平滚动 {direction.value} {amount}次",
                data={"amount": amount, "direction": dir_value}
            )
        except Exception as e:
            logger.error(f"鼠标水平滚动失败: {e}")
            return ActionResult.fail(f"鼠标水平滚动失败: {e}", error=e)
    
    def mouse_down(
        self,
        x: Optional[int] = None,
        y: Optional[int] = None,
        button: Union[MouseButton, str] = MouseButton.LEFT,
    ) -> ActionResult:
        try:
            btn = button.value if isinstance(button, MouseButton) else button
            
            if x is not None and y is not None:
                self.move(x, y)
            
            pyautogui.mouseDown(button=btn)
            
            logger.debug(f"鼠标按下: {btn}")
            return ActionResult.ok(message=f"鼠标按下 {btn}")
        except Exception as e:
            logger.error(f"鼠标按下失败: {e}")
            return ActionResult.fail(f"鼠标按下失败: {e}", error=e)
    
    def mouse_up(
        self,
        x: Optional[int] = None,
        y: Optional[int] = None,
        button: Union[MouseButton, str] = MouseButton.LEFT,
    ) -> ActionResult:
        try:
            btn = button.value if isinstance(button, MouseButton) else button
            
            if x is not None and y is not None:
                self.move(x, y)
            
            pyautogui.mouseUp(button=btn)
            
            logger.debug(f"鼠标释放: {btn}")
            return ActionResult.ok(message=f"鼠标释放 {btn}")
        except Exception as e:
            logger.error(f"鼠标释放失败: {e}")
            return ActionResult.fail(f"鼠标释放失败: {e}", error=e)
