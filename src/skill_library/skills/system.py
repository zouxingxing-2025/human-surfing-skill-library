"""
系统技能 - L3技能层
封装系统操作的高级技能
"""

import time
from typing import Optional, Union, List

from skill_library.atoms import (
    MouseController,
    KeyboardController,
    VisionController,
    SystemController,
)
from skill_library.utils.types import SkillResult, Region
from skill_library.utils.config import get_config
from skill_library.utils.logger import get_logger

logger = get_logger(__name__)


class SystemSkill:
    """
    系统技能
    提供系统操作的高级封装
    """
    
    def __init__(
        self,
        mouse: Optional[MouseController] = None,
        keyboard: Optional[KeyboardController] = None,
        vision: Optional[VisionController] = None,
        system: Optional[SystemController] = None,
    ):
        self.config = get_config()
        self.mouse = mouse or MouseController()
        self.keyboard = keyboard or KeyboardController()
        self.vision = vision or VisionController()
        self.system = system or SystemController()
    
    def launch_app(
        self,
        app_name: str,
        args: Optional[str] = None,
        wait_for_window: bool = True,
        timeout: float = 10.0,
    ) -> SkillResult:
        result = self.system.start_app(app_name, args)
        
        if not result.success:
            return SkillResult.fail(result.message)
        
        if wait_for_window:
            time.sleep(1)
            window_result = self.system.find_window(title=app_name)
            if window_result.success:
                return SkillResult.ok(
                    message=f"应用已启动",
                    data={
                        "app": app_name,
                        "window": window_result.data
                    }
                )
        
        return SkillResult.ok(
            message=f"应用已启动",
            data={"app": app_name}
        )
    
    def quit_app(
        self,
        app_name: Optional[str] = None,
        pid: Optional[int] = None,
    ) -> SkillResult:
        result = self.system.kill_process(name=app_name, pid=pid)
        
        if result.success:
            return SkillResult.ok(message="应用已关闭")
        return SkillResult.fail(result.message)
    
    def focus_window(
        self,
        title: Optional[str] = None,
        hwnd: Optional[int] = None,
    ) -> SkillResult:
        result = self.system.activate_window(hwnd=hwnd, title=title)
        
        if result.success:
            return SkillResult.ok(
                message="窗口已激活",
                data={"title": title, "hwnd": hwnd}
            )
        return SkillResult.fail(result.message)
    
    def find_window(
        self,
        title: str,
    ) -> SkillResult:
        result = self.system.find_window(title=title)
        
        if result.success:
            return SkillResult.ok(
                message="找到窗口",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def list_windows(
        self,
        title_filter: Optional[str] = None,
    ) -> SkillResult:
        result = self.system.find_all_windows(title_filter=title_filter)
        
        if result.success:
            return SkillResult.ok(
                message="窗口列表",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def close_window(
        self,
        title: Optional[str] = None,
        hwnd: Optional[int] = None,
    ) -> SkillResult:
        result = self.system.close_window(hwnd=hwnd, title=title)
        
        if result.success:
            return SkillResult.ok(message="窗口已关闭")
        return SkillResult.fail(result.message)
    
    def minimize_window(
        self,
        title: Optional[str] = None,
        hwnd: Optional[int] = None,
    ) -> SkillResult:
        result = self.system.minimize_window(hwnd=hwnd, title=title)
        
        if result.success:
            return SkillResult.ok(message="窗口已最小化")
        return SkillResult.fail(result.message)
    
    def maximize_window(
        self,
        title: Optional[str] = None,
        hwnd: Optional[int] = None,
    ) -> SkillResult:
        result = self.system.maximize_window(hwnd=hwnd, title=title)
        
        if result.success:
            return SkillResult.ok(message="窗口已最大化")
        return SkillResult.fail(result.message)
    
    def move_window(
        self,
        x: int,
        y: int,
        width: Optional[int] = None,
        height: Optional[int] = None,
        title: Optional[str] = None,
        hwnd: Optional[int] = None,
    ) -> SkillResult:
        result = self.system.move_window(
            x, y, width, height,
            hwnd=hwnd, title=title
        )
        
        if result.success:
            return SkillResult.ok(
                message="窗口已移动",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def get_clipboard(self) -> SkillResult:
        result = self.system.get_clipboard()
        
        if result.success:
            return SkillResult.ok(
                message="获取剪贴板成功",
                data={"text": result.data["text"]}
            )
        return SkillResult.fail(result.message)
    
    def set_clipboard(self, text: str) -> SkillResult:
        result = self.system.set_clipboard(text)
        
        if result.success:
            return SkillResult.ok(message="设置剪贴板成功")
        return SkillResult.fail(result.message)
    
    def clear_clipboard(self) -> SkillResult:
        result = self.system.clear_clipboard()
        
        if result.success:
            return SkillResult.ok(message="剪贴板已清空")
        return SkillResult.fail(result.message)
    
    def open_url(
        self,
        url: str,
        browser: Optional[str] = None,
    ) -> SkillResult:
        result = self.system.open_url(url, browser)
        
        if result.success:
            return SkillResult.ok(
                message="URL已打开",
                data={"url": url}
            )
        return SkillResult.fail(result.message)
    
    def open_file(
        self,
        file_path: str,
    ) -> SkillResult:
        result = self.system.open_file(file_path)
        
        if result.success:
            return SkillResult.ok(
                message="文件已打开",
                data={"path": file_path}
            )
        return SkillResult.fail(result.message)
    
    def screenshot(
        self,
        region: Optional[Region] = None,
        save_path: Optional[str] = None,
    ) -> SkillResult:
        result = self.vision.capture_screen(region=region, save_path=save_path)
        
        if result.success:
            return SkillResult.ok(
                message="截图成功",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def find_on_screen(
        self,
        template_path: str,
        confidence: Optional[float] = None,
    ) -> SkillResult:
        result = self.vision.find_template(template_path, confidence=confidence)
        
        if result.success:
            return SkillResult.ok(
                message="找到匹配",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def wait_for_image(
        self,
        template_path: str,
        timeout: float = 30.0,
        confidence: Optional[float] = None,
    ) -> SkillResult:
        result = self.vision.wait_for_image(
            template_path,
            timeout=timeout,
            confidence=confidence
        )
        
        if result.success:
            return SkillResult.ok(
                message="图片已出现",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def ocr_read(
        self,
        region: Optional[Region] = None,
    ) -> SkillResult:
        result = self.vision.ocr_read(region=region)
        
        if result.success:
            return SkillResult.ok(
                message="OCR识别成功",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def find_text(
        self,
        text: str,
        region: Optional[Region] = None,
    ) -> SkillResult:
        result = self.vision.ocr_find_text(text, region=region)
        
        if result.success:
            return SkillResult.ok(
                message="找到文本",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def click_at(
        self,
        x: int,
        y: int,
        button: str = "left",
        clicks: int = 1,
    ) -> SkillResult:
        from skill_library.utils.types import MouseButton
        
        btn = MouseButton(button)
        result = self.mouse.click(x, y, button=btn, clicks=clicks)
        
        if result.success:
            return SkillResult.ok(
                message="点击成功",
                data={"x": x, "y": y}
            )
        return SkillResult.fail(result.message)
    
    def click_region(
        self,
        region: Region,
        button: str = "left",
    ) -> SkillResult:
        from skill_library.utils.types import MouseButton
        
        btn = MouseButton(button)
        result = self.mouse.click_region(region, button=btn)
        
        if result.success:
            return SkillResult.ok(
                message="点击区域成功",
                data={"region": region}
            )
        return SkillResult.fail(result.message)
    
    def double_click_at(
        self,
        x: int,
        y: int,
    ) -> SkillResult:
        result = self.mouse.double_click(x, y)
        
        if result.success:
            return SkillResult.ok(
                message="双击成功",
                data={"x": x, "y": y}
            )
        return SkillResult.fail(result.message)
    
    def right_click_at(
        self,
        x: int,
        y: int,
    ) -> SkillResult:
        result = self.mouse.right_click(x, y)
        
        if result.success:
            return SkillResult.ok(
                message="右键点击成功",
                data={"x": x, "y": y}
            )
        return SkillResult.fail(result.message)
    
    def type_text(
        self,
        text: str,
        delay: Optional[float] = None,
        human_like: bool = False,
    ) -> SkillResult:
        if human_like:
            result = self.keyboard.type_human_like(text, delay)
        else:
            result = self.keyboard.type_text(text, delay)
        
        if result.success:
            return SkillResult.ok(
                message="输入成功",
                data={"text": text}
            )
        return SkillResult.fail(result.message)
    
    def press_key(
        self,
        key: str,
    ) -> SkillResult:
        result = self.keyboard.press(key)
        
        if result.success:
            return SkillResult.ok(message=f"按键 {key}")
        return SkillResult.fail(result.message)
    
    def hotkey(
        self,
        *keys: str,
    ) -> SkillResult:
        result = self.keyboard.hotkey(*keys)
        
        if result.success:
            return SkillResult.ok(message=f"组合键 {'+'.join(keys)}")
        return SkillResult.fail(result.message)
    
    def scroll(
        self,
        direction: str = "down",
        amount: int = 3,
    ) -> SkillResult:
        from skill_library.utils.types import ScrollDirection
        
        dir_enum = ScrollDirection(direction)
        result = self.mouse.scroll(amount, dir_enum)
        
        if result.success:
            return SkillResult.ok(
                message=f"滚动 {direction}",
                data={"direction": direction, "amount": amount}
            )
        return SkillResult.fail(result.message)
    
    def drag(
        self,
        start_x: int,
        start_y: int,
        end_x: int,
        end_y: int,
    ) -> SkillResult:
        result = self.mouse.drag(start_x, start_y, end_x, end_y)
        
        if result.success:
            return SkillResult.ok(
                message="拖拽成功",
                data={
                    "start": (start_x, start_y),
                    "end": (end_x, end_y)
                }
            )
        return SkillResult.fail(result.message)
    
    def get_mouse_position(self) -> SkillResult:
        pos = self.mouse.get_position()
        
        return SkillResult.ok(
            message="获取鼠标位置",
            data={"x": pos.x, "y": pos.y}
        )
    
    def get_system_info(self) -> SkillResult:
        result = self.system.get_system_info()
        
        if result.success:
            return SkillResult.ok(
                message="获取系统信息",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def list_processes(
        self,
        name_filter: Optional[str] = None,
    ) -> SkillResult:
        result = self.system.list_processes(name_filter=name_filter)
        
        if result.success:
            return SkillResult.ok(
                message="进程列表",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def sleep(
        self,
        seconds: float,
    ) -> SkillResult:
        result = self.system.sleep(seconds)
        
        if result.success:
            return SkillResult.ok(message=f"等待 {seconds} 秒")
        return SkillResult.fail(result.message)
    
    def run_command(
        self,
        command: str,
        wait: bool = True,
    ) -> SkillResult:
        result = self.system.start_process(command, wait=wait)
        
        if result.success:
            return SkillResult.ok(
                message="命令执行成功",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def copy_selected(self) -> SkillResult:
        result = self.keyboard.copy()
        
        if result.success:
            return SkillResult.ok(message="已复制")
        return SkillResult.fail(result.message)
    
    def paste(self) -> SkillResult:
        result = self.keyboard.paste()
        
        if result.success:
            return SkillResult.ok(message="已粘贴")
        return SkillResult.fail(result.message)
    
    def select_all(self) -> SkillResult:
        result = self.keyboard.select_all()
        
        if result.success:
            return SkillResult.ok(message="已全选")
        return SkillResult.fail(result.message)
    
    def alt_tab(self) -> SkillResult:
        result = self.keyboard.alt_tab()
        
        if result.success:
            return SkillResult.ok(message="切换窗口")
        return SkillResult.fail(result.message)
    
    def take_screenshot_and_save(
        self,
        filename: Optional[str] = None,
    ) -> SkillResult:
        result = self.vision.capture_and_save(filename=filename)
        
        if result.success:
            return SkillResult.ok(
                message="截图已保存",
                data={"path": result.data["path"]}
            )
        return SkillResult.fail(result.message)
