"""
键盘控制器 - L2原子动作层
实现键盘按键、输入文本等原子操作
"""

import random
import time
from typing import Optional, Union, Sequence

import pyautogui
from pyautogui import keyboard

from skill_library.utils.types import (
    ActionResult,
    ActionStatus,
    KeyModifier,
)
from skill_library.utils.config import get_config
from skill_library.utils.logger import get_logger

logger = get_logger(__name__)


class KeyboardController:
    """
    键盘控制器
    提供键盘按键、文本输入、组合键等原子操作
    """
    
    def __init__(
        self,
        type_delay: Optional[float] = None,
        press_delay: float = 0.05,
        randomize_delay: bool = True,
    ):
        self.config = get_config()
        self.type_delay = type_delay or self.config.type_delay
        self.press_delay = press_delay
        self.randomize_delay = randomize_delay
        
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.01
    
    def _get_delay(self, base_delay: float) -> float:
        if self.randomize_delay:
            return base_delay * (0.5 + random.random())
        return base_delay
    
    def press(
        self,
        key: str,
        delay: Optional[float] = None,
    ) -> ActionResult:
        try:
            press_delay = delay if delay is not None else self.press_delay
            
            pyautogui.press(key)
            time.sleep(press_delay)
            
            logger.debug(f"按键: {key}")
            return ActionResult.ok(message=f"按键 {key}", data={"key": key})
        except Exception as e:
            logger.error(f"按键失败: {e}")
            return ActionResult.fail(f"按键失败: {e}", error=e)
    
    def press_multiple(
        self,
        keys: Sequence[str],
        delay: Optional[float] = None,
    ) -> ActionResult:
        try:
            press_delay = delay if delay is not None else self.press_delay
            
            for key in keys:
                pyautogui.press(key)
                time.sleep(self._get_delay(press_delay))
            
            logger.debug(f"按键序列: {keys}")
            return ActionResult.ok(
                message=f"按键序列完成",
                data={"keys": list(keys)}
            )
        except Exception as e:
            logger.error(f"按键序列失败: {e}")
            return ActionResult.fail(f"按键序列失败: {e}", error=e)
    
    def key_down(self, key: str) -> ActionResult:
        try:
            pyautogui.keyDown(key)
            logger.debug(f"按键按下: {key}")
            return ActionResult.ok(message=f"按键按下 {key}", data={"key": key})
        except Exception as e:
            logger.error(f"按键按下失败: {e}")
            return ActionResult.fail(f"按键按下失败: {e}", error=e)
    
    def key_up(self, key: str) -> ActionResult:
        try:
            pyautogui.keyUp(key)
            logger.debug(f"按键释放: {key}")
            return ActionResult.ok(message=f"按键释放 {key}", data={"key": key})
        except Exception as e:
            logger.error(f"按键释放失败: {e}")
            return ActionResult.fail(f"按键释放失败: {e}", error=e)
    
    def hotkey(
        self,
        *keys: str,
        delay: Optional[float] = None,
    ) -> ActionResult:
        try:
            press_delay = delay if delay is not None else self.press_delay
            
            pyautogui.hotkey(*keys)
            time.sleep(press_delay)
            
            key_combo = "+".join(keys)
            logger.debug(f"组合键: {key_combo}")
            return ActionResult.ok(
                message=f"组合键 {key_combo}",
                data={"keys": list(keys)}
            )
        except Exception as e:
            logger.error(f"组合键失败: {e}")
            return ActionResult.fail(f"组合键失败: {e}", error=e)
    
    def ctrl_key(self, key: str) -> ActionResult:
        return self.hotkey("ctrl", key)
    
    def alt_key(self, key: str) -> ActionResult:
        return self.hotkey("alt", key)
    
    def shift_key(self, key: str) -> ActionResult:
        return self.hotkey("shift", key)
    
    def win_key(self, key: str) -> ActionResult:
        return self.hotkey("win", key)
    
    def type_text(
        self,
        text: str,
        delay: Optional[float] = None,
        randomize: bool = True,
    ) -> ActionResult:
        try:
            type_delay = delay if delay is not None else self.type_delay
            
            if randomize:
                for char in text:
                    pyautogui.write(char)
                    actual_delay = self._get_delay(type_delay)
                    time.sleep(actual_delay)
            else:
                pyautogui.write(text, interval=type_delay)
            
            logger.debug(f"输入文本: {text[:50]}{'...' if len(text) > 50 else ''}")
            return ActionResult.ok(
                message=f"输入文本完成",
                data={"text": text, "length": len(text)}
            )
        except Exception as e:
            logger.error(f"输入文本失败: {e}")
            return ActionResult.fail(f"输入文本失败: {e}", error=e)
    
    def type_with_speed(
        self,
        text: str,
        chars_per_minute: int = 300,
    ) -> ActionResult:
        interval = 60.0 / chars_per_minute
        return self.type_text(text, delay=interval, randomize=False)
    
    def type_human_like(
        self,
        text: str,
        base_delay: Optional[float] = None,
        mistake_rate: float = 0.01,
    ) -> ActionResult:
        try:
            delay = base_delay or self.type_delay
            typed_chars = []
            
            for i, char in enumerate(text):
                if random.random() < mistake_rate and len(text) > i + 1:
                    next_char = text[i + 1] if i + 1 < len(text) else " "
                    pyautogui.write(next_char)
                    time.sleep(self._get_delay(delay * 2))
                    pyautogui.press("backspace")
                    time.sleep(self._get_delay(delay))
                
                pyautogui.write(char)
                typed_chars.append(char)
                
                actual_delay = self._get_delay(delay)
                if char in " ,.!?;:\n":
                    actual_delay *= random.uniform(1.5, 3.0)
                time.sleep(actual_delay)
            
            logger.debug(f"拟人输入完成: {text[:30]}...")
            return ActionResult.ok(
                message="拟人输入完成",
                data={"text": text, "typed": "".join(typed_chars)}
            )
        except Exception as e:
            logger.error(f"拟人输入失败: {e}")
            return ActionResult.fail(f"拟人输入失败: {e}", error=e)
    
    def enter(self) -> ActionResult:
        return self.press("enter")
    
    def tab(self) -> ActionResult:
        return self.press("tab")
    
    def escape(self) -> ActionResult:
        return self.press("escape")
    
    def backspace(self, count: int = 1) -> ActionResult:
        return self.press_multiple(["backspace"] * count)
    
    def delete(self, count: int = 1) -> ActionResult:
        return self.press_multiple(["delete"] * count)
    
    def arrow_up(self, count: int = 1) -> ActionResult:
        return self.press_multiple(["up"] * count)
    
    def arrow_down(self, count: int = 1) -> ActionResult:
        return self.press_multiple(["down"] * count)
    
    def arrow_left(self, count: int = 1) -> ActionResult:
        return self.press_multiple(["left"] * count)
    
    def arrow_right(self, count: int = 1) -> ActionResult:
        return self.press_multiple(["right"] * count)
    
    def home(self) -> ActionResult:
        return self.press("home")
    
    def end(self) -> ActionResult:
        return self.press("end")
    
    def page_up(self) -> ActionResult:
        return self.press("pageup")
    
    def page_down(self) -> ActionResult:
        return self.press("pagedown")
    
    def select_all(self) -> ActionResult:
        return self.ctrl_key("a")
    
    def copy(self) -> ActionResult:
        return self.ctrl_key("c")
    
    def cut(self) -> ActionResult:
        return self.ctrl_key("x")
    
    def paste(self) -> ActionResult:
        return self.ctrl_key("v")
    
    def undo(self) -> ActionResult:
        return self.ctrl_key("z")
    
    def redo(self) -> ActionResult:
        return self.ctrl_key("y")
    
    def save(self) -> ActionResult:
        return self.ctrl_key("s")
    
    def find(self) -> ActionResult:
        return self.ctrl_key("f")
    
    def new_tab(self) -> ActionResult:
        return self.ctrl_key("t")
    
    def close_tab(self) -> ActionResult:
        return self.ctrl_key("w")
    
    def switch_tab(self, direction: int = 1) -> ActionResult:
        if direction > 0:
            return self.hotkey("ctrl", "tab")
        else:
            return self.hotkey("ctrl", "shift", "tab")
    
    def alt_tab(self) -> ActionResult:
        return self.hotkey("alt", "tab")
    
    def alt_f4(self) -> ActionResult:
        return self.hotkey("alt", "f4")
    
    def ctrl_alt_delete(self) -> ActionResult:
        return self.hotkey("ctrl", "alt", "delete")
    
    def print_screen(self) -> ActionResult:
        return self.press("printscreen")
    
    def screenshot_region(self) -> ActionResult:
        return self.hotkey("win", "shift", "s")
    
    def clear_field(self) -> ActionResult:
        self.select_all()
        return self.delete()
    
    def type_in_field(
        self,
        text: str,
        clear_first: bool = True,
    ) -> ActionResult:
        results = []
        
        if clear_first:
            result = self.clear_field()
            results.append(result)
            if not result.success:
                return result
        
        result = self.type_text(text)
        results.append(result)
        
        if result.success:
            return ActionResult.ok(
                message="字段输入完成",
                data={"text": text, "cleared": clear_first}
            )
        return result
