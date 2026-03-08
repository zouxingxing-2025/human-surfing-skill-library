"""
Environment环境 - 核心组件
运行环境管理，包括OS、浏览器、文件系统等
"""

import os
import platform
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Any, Dict, List

from skill_library.atoms import (
    MouseController,
    KeyboardController,
    VisionController,
    SystemController,
    FileSystemController,
)
from skill_library.utils.types import Region
from skill_library.utils.config import get_config
from skill_library.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class EnvironmentState:
    os_name: str = ""
    os_version: str = ""
    screen_width: int = 0
    screen_height: int = 0
    active_window: str = ""
    mouse_x: int = 0
    mouse_y: int = 0
    clipboard: str = ""
    running_apps: List[str] = field(default_factory=list)


class Environment:
    """
    Environment环境
    运行环境管理，提供沙箱和权限控制
    """
    
    def __init__(
        self,
        sandbox_mode: Optional[bool] = None,
        require_confirmation: Optional[bool] = None,
    ):
        self.config = get_config()
        self.sandbox_mode = sandbox_mode if sandbox_mode is not None else self.config.safe_mode
        self.require_confirmation = require_confirmation if require_confirmation is not None else self.config.require_confirmation
        
        self.mouse = MouseController()
        self.keyboard = KeyboardController()
        self.vision = VisionController()
        self.system = SystemController()
        self.fs = FileSystemController()
        
        self._state = EnvironmentState()
        self._permissions: Dict[str, bool] = {
            "mouse": True,
            "keyboard": True,
            "screenshot": True,
            "clipboard": True,
            "file_read": True,
            "file_write": True,
            "process": True,
            "network": True,
        }
        
        self._restricted_paths: List[str] = []
        self._restricted_apps: List[str] = []
        
        self._init_environment()
    
    def _init_environment(self) -> None:
        self._state.os_name = platform.system()
        self._state.os_version = platform.version()
        
        screen_size = self.vision.screen_size()
        self._state.screen_width = screen_size[0]
        self._state.screen_height = screen_size[1]
        
        logger.info(f"环境初始化: {self._state.os_name} {self._state.screen_width}x{self._state.screen_height}")
    
    def get_state(self) -> EnvironmentState:
        self._update_state()
        return self._state
    
    def _update_state(self) -> None:
        pos = self.mouse.get_position()
        self._state.mouse_x = pos.x
        self._state.mouse_y = pos.y
        
        if os.name == "nt":
            result = self.system.get_active_window()
            if result.success:
                self._state.active_window = result.data.get("title", "")
        
        result = self.system.get_clipboard()
        if result.success:
            self._state.clipboard = result.data.get("text", "")[:100]
    
    def check_permission(self, action: str) -> bool:
        return self._permissions.get(action, False)
    
    def set_permission(self, action: str, allowed: bool) -> None:
        self._permissions[action] = allowed
        logger.info(f"权限设置: {action} = {allowed}")
    
    def add_restricted_path(self, path: str) -> None:
        self._restricted_paths.append(str(Path(path).resolve()))
    
    def add_restricted_app(self, app_name: str) -> None:
        self._restricted_apps.append(app_name.lower())
    
    def is_path_allowed(self, path: str) -> bool:
        resolved = str(Path(path).resolve())
        for restricted in self._restricted_paths:
            if resolved.startswith(restricted):
                return False
        return True
    
    def is_app_allowed(self, app_name: str) -> bool:
        return app_name.lower() not in self._restricted_apps
    
    def request_confirmation(self, action: str, details: str) -> bool:
        if not self.require_confirmation:
            return True
        
        print(f"\n[确认请求] {action}")
        print(f"详情: {details}")
        
        while True:
            response = input("是否允许? (y/n/a=总是): ").strip().lower()
            
            if response == "y":
                return True
            elif response == "n":
                return False
            elif response == "a":
                self.require_confirmation = False
                return True
    
    def safe_execute(
        self,
        action: str,
        func: callable,
        *args,
        **kwargs
    ) -> Any:
        if not self.check_permission(action):
            raise PermissionError(f"操作被禁止: {action}")
        
        if self.sandbox_mode:
            logger.info(f"[沙箱模式] 执行: {action}")
        
        return func(*args, **kwargs)
    
    def capture_screen(self, region: Optional[Region] = None) -> Any:
        if not self.check_permission("screenshot"):
            raise PermissionError("截图操作被禁止")
        
        return self.vision.capture_screen(region=region)
    
    def click(
        self,
        x: int,
        y: int,
        button: str = "left",
    ) -> Any:
        if not self.check_permission("mouse"):
            raise PermissionError("鼠标操作被禁止")
        
        return self.mouse.click(x, y, button=button)
    
    def type_text(self, text: str) -> Any:
        if not self.check_permission("keyboard"):
            raise PermissionError("键盘操作被禁止")
        
        return self.keyboard.type_text(text)
    
    def read_file(self, path: str) -> Any:
        if not self.check_permission("file_read"):
            raise PermissionError("文件读取被禁止")
        
        if not self.is_path_allowed(path):
            raise PermissionError(f"路径被限制: {path}")
        
        return self.fs.read_file(path)
    
    def write_file(self, path: str, content: str) -> Any:
        if not self.check_permission("file_write"):
            raise PermissionError("文件写入被禁止")
        
        if not self.is_path_allowed(path):
            raise PermissionError(f"路径被限制: {path}")
        
        if self.require_confirmation:
            if not self.request_confirmation("写入文件", f"路径: {path}"):
                raise PermissionError("用户拒绝写入")
        
        return self.fs.write_file(path, content)
    
    def launch_app(self, app_name: str) -> Any:
        if not self.check_permission("process"):
            raise PermissionError("进程操作被禁止")
        
        if not self.is_app_allowed(app_name):
            raise PermissionError(f"应用被限制: {app_name}")
        
        if self.require_confirmation:
            if not self.request_confirmation("启动应用", f"应用: {app_name}"):
                raise PermissionError("用户拒绝启动")
        
        return self.system.start_app(app_name)
    
    def open_url(self, url: str) -> Any:
        if not self.check_permission("network"):
            raise PermissionError("网络操作被禁止")
        
        if self.require_confirmation:
            if not self.request_confirmation("打开URL", f"URL: {url}"):
                raise PermissionError("用户拒绝打开")
        
        return self.system.open_url(url)
    
    def get_clipboard(self) -> str:
        if not self.check_permission("clipboard"):
            raise PermissionError("剪贴板操作被禁止")
        
        result = self.system.get_clipboard()
        return result.data.get("text", "") if result.success else ""
    
    def set_clipboard(self, text: str) -> None:
        if not self.check_permission("clipboard"):
            raise PermissionError("剪贴板操作被禁止")
        
        self.system.set_clipboard(text)
    
    def list_running_apps(self) -> List[Dict[str, Any]]:
        result = self.system.list_processes()
        if result.success:
            return result.data.get("processes", [])
        return []
    
    def get_active_window(self) -> Dict[str, Any]:
        result = self.system.get_active_window()
        if result.success:
            return result.data
        return {}
    
    def get_mouse_position(self) -> tuple[int, int]:
        pos = self.mouse.get_position()
        return (pos.x, pos.y)
    
    def get_screen_size(self) -> tuple[int, int]:
        return (self._state.screen_width, self._state.screen_height)
    
    def take_screenshot(self, save_path: Optional[str] = None) -> str:
        result = self.vision.capture_and_save(save_path=save_path)
        if result.success:
            return result.data.get("path", "")
        return ""
    
    def find_on_screen(self, template_path: str) -> Optional[Region]:
        result = self.vision.find_template(template_path)
        if result.success:
            return result.data.get("region")
        return None
    
    def wait_for_image(
        self,
        template_path: str,
        timeout: float = 30.0,
    ) -> Optional[Region]:
        result = self.vision.wait_for_image(template_path, timeout=timeout)
        if result.success:
            return result.data.get("region")
        return None
    
    def ocr_read(self, region: Optional[Region] = None) -> str:
        result = self.vision.ocr_read(region=region)
        if result.success:
            return result.data.get("text", "")
        return ""
    
    def get_system_info(self) -> Dict[str, Any]:
        result = self.system.get_system_info()
        if result.success:
            return result.data
        return {}
    
    def create_snapshot(self) -> Dict[str, Any]:
        self._update_state()
        
        return {
            "timestamp": time.time(),
            "state": {
                "os": self._state.os_name,
                "screen": f"{self._state.screen_width}x{self._state.screen_height}",
                "mouse": (self._state.mouse_x, self._state.mouse_y),
                "active_window": self._state.active_window,
                "clipboard": self._state.clipboard[:50],
            },
            "permissions": self._permissions.copy(),
        }
    
    def restore_snapshot(self, snapshot: Dict[str, Any]) -> None:
        permissions = snapshot.get("permissions", {})
        for key, value in permissions.items():
            self._permissions[key] = value
        
        logger.info("环境快照已恢复")
    
    def reset(self) -> None:
        self._permissions = {
            "mouse": True,
            "keyboard": True,
            "screenshot": True,
            "clipboard": True,
            "file_read": True,
            "file_write": True,
            "process": True,
            "network": True,
        }
        
        self._restricted_paths.clear()
        self._restricted_apps.clear()
        
        self.require_confirmation = self.config.require_confirmation
        self.sandbox_mode = self.config.safe_mode
        
        logger.info("环境已重置")
    
    def enable_sandbox(self) -> None:
        self.sandbox_mode = True
        self.require_confirmation = True
        
        self._permissions["file_write"] = False
        self._permissions["process"] = False
        
        logger.info("沙箱模式已启用")
    
    def disable_sandbox(self) -> None:
        self.sandbox_mode = False
        self.require_confirmation = False
        
        self._permissions["file_write"] = True
        self._permissions["process"] = True
        
        logger.info("沙箱模式已禁用")
