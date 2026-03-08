"""
系统控制器 - L2原子动作层
实现进程管理、窗口控制、剪贴板操作等原子操作
"""

import os
import subprocess
import time
from typing import Optional, Union, List

import pyperclip

from skill_library.utils.types import (
    ActionResult,
    ActionStatus,
    Region,
)
from skill_library.utils.config import get_config
from skill_library.utils.logger import get_logger

logger = get_logger(__name__)

IS_WINDOWS = os.name == "nt"

if IS_WINDOWS:
    try:
        import win32gui
        import win32con
        import win32process
        import psutil
    except ImportError:
        logger.warning("pywin32或psutil未安装，部分窗口功能不可用")
        win32gui = None
        win32con = None
        win32process = None
        psutil = None


class SystemController:
    """
    系统控制器
    提供进程管理、窗口控制、剪贴板操作等原子操作
    """
    
    def __init__(self):
        self.config = get_config()
    
    def start_process(
        self,
        command: Union[str, List[str]],
        cwd: Optional[str] = None,
        wait: bool = False,
        shell: bool = True,
    ) -> ActionResult:
        try:
            if isinstance(command, list):
                cmd = command
                shell = False
            else:
                cmd = command
            
            if wait:
                result = subprocess.run(
                    cmd,
                    cwd=cwd,
                    shell=shell,
                    capture_output=True,
                    text=True
                )
                
                if result.returncode == 0:
                    logger.debug(f"进程执行完成: {command}")
                    return ActionResult.ok(
                        message="进程执行完成",
                        data={
                            "returncode": result.returncode,
                            "stdout": result.stdout,
                            "stderr": result.stderr
                        }
                    )
                else:
                    return ActionResult.fail(
                        f"进程执行失败，返回码: {result.returncode}",
                        data={"stderr": result.stderr}
                    )
            else:
                process = subprocess.Popen(
                    cmd,
                    cwd=cwd,
                    shell=shell,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                
                logger.debug(f"启动进程: {command}, PID: {process.pid}")
                return ActionResult.ok(
                    message=f"进程已启动",
                    data={"pid": process.pid, "command": command}
                )
        except Exception as e:
            logger.error(f"启动进程失败: {e}")
            return ActionResult.fail(f"启动进程失败: {e}", error=e)
    
    def start_app(
        self,
        app_name: str,
        args: Optional[str] = None,
    ) -> ActionResult:
        try:
            if IS_WINDOWS:
                if args:
                    command = f'start "" "{app_name}" {args}'
                else:
                    command = f'start "" "{app_name}"'
                return self.start_process(command, shell=True)
            else:
                if args:
                    command = f"{app_name} {args} &"
                else:
                    command = f"{app_name} &"
                return self.start_process(command, shell=True)
        except Exception as e:
            logger.error(f"启动应用失败: {e}")
            return ActionResult.fail(f"启动应用失败: {e}", error=e)
    
    def kill_process(
        self,
        pid: Optional[int] = None,
        name: Optional[str] = None,
    ) -> ActionResult:
        try:
            if pid:
                if IS_WINDOWS:
                    result = subprocess.run(
                        ["taskkill", "/F", "/PID", str(pid)],
                        capture_output=True,
                        text=True
                    )
                else:
                    result = subprocess.run(
                        ["kill", "-9", str(pid)],
                        capture_output=True,
                        text=True
                    )
                
                if result.returncode == 0:
                    logger.debug(f"已终止进程 PID: {pid}")
                    return ActionResult.ok(message=f"已终止进程 PID: {pid}")
                return ActionResult.fail(f"终止进程失败: {result.stderr}")
            
            elif name:
                if IS_WINDOWS:
                    result = subprocess.run(
                        ["taskkill", "/F", "/IM", name],
                        capture_output=True,
                        text=True
                    )
                else:
                    result = subprocess.run(
                        ["pkill", "-9", name],
                        capture_output=True,
                        text=True
                    )
                
                if result.returncode == 0:
                    logger.debug(f"已终止进程: {name}")
                    return ActionResult.ok(message=f"已终止进程: {name}")
                return ActionResult.fail(f"终止进程失败: {result.stderr}")
            
            return ActionResult.fail("需要提供 pid 或 name 参数")
        except Exception as e:
            logger.error(f"终止进程失败: {e}")
            return ActionResult.fail(f"终止进程失败: {e}", error=e)
    
    def list_processes(
        self,
        name_filter: Optional[str] = None,
    ) -> ActionResult:
        try:
            processes = []
            
            if psutil:
                for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info']):
                    try:
                        proc_info = proc.info
                        if name_filter:
                            if name_filter.lower() in proc_info['name'].lower():
                                processes.append(proc_info)
                        else:
                            processes.append(proc_info)
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
            else:
                if IS_WINDOWS:
                    result = subprocess.run(
                        ["tasklist"],
                        capture_output=True,
                        text=True
                    )
                    lines = result.stdout.strip().split("\n")[3:]
                    for line in lines:
                        parts = line.split()
                        if len(parts) >= 2:
                            proc_name = parts[0]
                            if name_filter:
                                if name_filter.lower() in proc_name.lower():
                                    processes.append({"name": proc_name, "pid": int(parts[1])})
                            else:
                                processes.append({"name": proc_name, "pid": int(parts[1])})
            
            logger.debug(f"找到 {len(processes)} 个进程")
            return ActionResult.ok(
                message=f"找到 {len(processes)} 个进程",
                data={"processes": processes, "count": len(processes)}
            )
        except Exception as e:
            logger.error(f"列出进程失败: {e}")
            return ActionResult.fail(f"列出进程失败: {e}", error=e)
    
    def find_window(
        self,
        title: Optional[str] = None,
        class_name: Optional[str] = None,
    ) -> ActionResult:
        if not IS_WINDOWS or win32gui is None:
            return ActionResult.fail("窗口操作仅支持Windows")
        
        try:
            hwnd = win32gui.FindWindow(class_name, title)
            
            if hwnd:
                window_title = win32gui.GetWindowText(hwnd)
                rect = win32gui.GetWindowRect(hwnd)
                region = Region(
                    x=rect[0],
                    y=rect[1],
                    width=rect[2] - rect[0],
                    height=rect[3] - rect[1]
                )
                
                logger.debug(f"找到窗口: {window_title}, HWND: {hwnd}")
                return ActionResult.ok(
                    message=f"找到窗口",
                    data={
                        "hwnd": hwnd,
                        "title": window_title,
                        "region": region
                    }
                )
            
            return ActionResult.fail(f"未找到窗口: title={title}, class={class_name}")
        except Exception as e:
            logger.error(f"查找窗口失败: {e}")
            return ActionResult.fail(f"查找窗口失败: {e}", error=e)
    
    def find_all_windows(
        self,
        title_filter: Optional[str] = None,
    ) -> ActionResult:
        if not IS_WINDOWS or win32gui is None:
            return ActionResult.fail("窗口操作仅支持Windows")
        
        try:
            windows = []
            
            def enum_callback(hwnd, _):
                window_title = win32gui.GetWindowText(hwnd)
                if window_title:
                    if title_filter is None or title_filter.lower() in window_title.lower():
                        rect = win32gui.GetWindowRect(hwnd)
                        windows.append({
                            "hwnd": hwnd,
                            "title": window_title,
                            "region": Region(
                                x=rect[0],
                                y=rect[1],
                                width=rect[2] - rect[0],
                                height=rect[3] - rect[1]
                            )
                        })
                return True
            
            win32gui.EnumWindows(enum_callback, None)
            
            logger.debug(f"找到 {len(windows)} 个窗口")
            return ActionResult.ok(
                message=f"找到 {len(windows)} 个窗口",
                data={"windows": windows, "count": len(windows)}
            )
        except Exception as e:
            logger.error(f"枚举窗口失败: {e}")
            return ActionResult.fail(f"枚举窗口失败: {e}", error=e)
    
    def activate_window(
        self,
        hwnd: Optional[int] = None,
        title: Optional[str] = None,
    ) -> ActionResult:
        if not IS_WINDOWS or win32gui is None:
            return ActionResult.fail("窗口操作仅支持Windows")
        
        try:
            if hwnd is None:
                if title is None:
                    return ActionResult.fail("需要提供 hwnd 或 title 参数")
                
                result = self.find_window(title=title)
                if not result.success:
                    return result
                hwnd = result.data["hwnd"]
            
            win32gui.SetForegroundWindow(hwnd)
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            
            logger.debug(f"激活窗口: HWND={hwnd}")
            return ActionResult.ok(message=f"窗口已激活", data={"hwnd": hwnd})
        except Exception as e:
            logger.error(f"激活窗口失败: {e}")
            return ActionResult.fail(f"激活窗口失败: {e}", error=e)
    
    def minimize_window(
        self,
        hwnd: Optional[int] = None,
        title: Optional[str] = None,
    ) -> ActionResult:
        if not IS_WINDOWS or win32gui is None:
            return ActionResult.fail("窗口操作仅支持Windows")
        
        try:
            if hwnd is None:
                if title is None:
                    return ActionResult.fail("需要提供 hwnd 或 title 参数")
                
                result = self.find_window(title=title)
                if not result.success:
                    return result
                hwnd = result.data["hwnd"]
            
            win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
            
            logger.debug(f"最小化窗口: HWND={hwnd}")
            return ActionResult.ok(message=f"窗口已最小化", data={"hwnd": hwnd})
        except Exception as e:
            logger.error(f"最小化窗口失败: {e}")
            return ActionResult.fail(f"最小化窗口失败: {e}", error=e)
    
    def maximize_window(
        self,
        hwnd: Optional[int] = None,
        title: Optional[str] = None,
    ) -> ActionResult:
        if not IS_WINDOWS or win32gui is None:
            return ActionResult.fail("窗口操作仅支持Windows")
        
        try:
            if hwnd is None:
                if title is None:
                    return ActionResult.fail("需要提供 hwnd 或 title 参数")
                
                result = self.find_window(title=title)
                if not result.success:
                    return result
                hwnd = result.data["hwnd"]
            
            win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
            
            logger.debug(f"最大化窗口: HWND={hwnd}")
            return ActionResult.ok(message=f"窗口已最大化", data={"hwnd": hwnd})
        except Exception as e:
            logger.error(f"最大化窗口失败: {e}")
            return ActionResult.fail(f"最大化窗口失败: {e}", error=e)
    
    def close_window(
        self,
        hwnd: Optional[int] = None,
        title: Optional[str] = None,
    ) -> ActionResult:
        if not IS_WINDOWS or win32gui is None:
            return ActionResult.fail("窗口操作仅支持Windows")
        
        try:
            if hwnd is None:
                if title is None:
                    return ActionResult.fail("需要提供 hwnd 或 title 参数")
                
                result = self.find_window(title=title)
                if not result.success:
                    return result
                hwnd = result.data["hwnd"]
            
            win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
            
            logger.debug(f"关闭窗口: HWND={hwnd}")
            return ActionResult.ok(message=f"窗口已关闭", data={"hwnd": hwnd})
        except Exception as e:
            logger.error(f"关闭窗口失败: {e}")
            return ActionResult.fail(f"关闭窗口失败: {e}", error=e)
    
    def move_window(
        self,
        x: int,
        y: int,
        width: Optional[int] = None,
        height: Optional[int] = None,
        hwnd: Optional[int] = None,
        title: Optional[str] = None,
    ) -> ActionResult:
        if not IS_WINDOWS or win32gui is None:
            return ActionResult.fail("窗口操作仅支持Windows")
        
        try:
            if hwnd is None:
                if title is None:
                    return ActionResult.fail("需要提供 hwnd 或 title 参数")
                
                result = self.find_window(title=title)
                if not result.success:
                    return result
                hwnd = result.data["hwnd"]
            
            if width is None or height is None:
                rect = win32gui.GetWindowRect(hwnd)
                if width is None:
                    width = rect[2] - rect[0]
                if height is None:
                    height = rect[3] - rect[1]
            
            win32gui.SetWindowPos(hwnd, None, x, y, width, height, 0)
            
            logger.debug(f"移动窗口: HWND={hwnd} 到 ({x}, {y})")
            return ActionResult.ok(
                message=f"窗口已移动",
                data={"hwnd": hwnd, "x": x, "y": y, "width": width, "height": height}
            )
        except Exception as e:
            logger.error(f"移动窗口失败: {e}")
            return ActionResult.fail(f"移动窗口失败: {e}", error=e)
    
    def get_active_window(self) -> ActionResult:
        if not IS_WINDOWS or win32gui is None:
            return ActionResult.fail("窗口操作仅支持Windows")
        
        try:
            hwnd = win32gui.GetForegroundWindow()
            title = win32gui.GetWindowText(hwnd)
            rect = win32gui.GetWindowRect(hwnd)
            region = Region(
                x=rect[0],
                y=rect[1],
                width=rect[2] - rect[0],
                height=rect[3] - rect[1]
            )
            
            return ActionResult.ok(
                message="获取活动窗口",
                data={"hwnd": hwnd, "title": title, "region": region}
            )
        except Exception as e:
            logger.error(f"获取活动窗口失败: {e}")
            return ActionResult.fail(f"获取活动窗口失败: {e}", error=e)
    
    def get_clipboard(self) -> ActionResult:
        try:
            text = pyperclip.paste()
            
            logger.debug(f"获取剪贴板内容: {text[:50]}...")
            return ActionResult.ok(
                message="获取剪贴板内容",
                data={"text": text}
            )
        except Exception as e:
            logger.error(f"获取剪贴板失败: {e}")
            return ActionResult.fail(f"获取剪贴板失败: {e}", error=e)
    
    def set_clipboard(self, text: str) -> ActionResult:
        try:
            pyperclip.copy(text)
            
            logger.debug(f"设置剪贴板内容: {text[:50]}...")
            return ActionResult.ok(
                message="设置剪贴板内容",
                data={"text": text}
            )
        except Exception as e:
            logger.error(f"设置剪贴板失败: {e}")
            return ActionResult.fail(f"设置剪贴板失败: {e}", error=e)
    
    def clear_clipboard(self) -> ActionResult:
        try:
            pyperclip.copy("")
            return ActionResult.ok(message="剪贴板已清空")
        except Exception as e:
            logger.error(f"清空剪贴板失败: {e}")
            return ActionResult.fail(f"清空剪贴板失败: {e}", error=e)
    
    def open_url(self, url: str, browser: Optional[str] = None) -> ActionResult:
        try:
            import webbrowser
            
            if browser:
                webbrowser.get(browser).open(url)
            else:
                webbrowser.open(url)
            
            logger.debug(f"打开URL: {url}")
            return ActionResult.ok(message=f"已打开URL", data={"url": url})
        except Exception as e:
            logger.error(f"打开URL失败: {e}")
            return ActionResult.fail(f"打开URL失败: {e}", error=e)
    
    def open_file(self, file_path: str) -> ActionResult:
        try:
            if IS_WINDOWS:
                os.startfile(file_path)
            else:
                import subprocess
                subprocess.call(["xdg-open", file_path])
            
            logger.debug(f"打开文件: {file_path}")
            return ActionResult.ok(message=f"已打开文件", data={"path": file_path})
        except Exception as e:
            logger.error(f"打开文件失败: {e}")
            return ActionResult.fail(f"打开文件失败: {e}", error=e)
    
    def get_system_info(self) -> ActionResult:
        try:
            import platform
            
            info = {
                "system": platform.system(),
                "node": platform.node(),
                "release": platform.release(),
                "version": platform.version(),
                "machine": platform.machine(),
                "processor": platform.processor(),
                "python_version": platform.python_version(),
            }
            
            if psutil:
                info["cpu_count"] = psutil.cpu_count()
                info["memory_total"] = psutil.virtual_memory().total
                info["memory_available"] = psutil.virtual_memory().available
            
            return ActionResult.ok(
                message="获取系统信息",
                data=info
            )
        except Exception as e:
            logger.error(f"获取系统信息失败: {e}")
            return ActionResult.fail(f"获取系统信息失败: {e}", error=e)
    
    def sleep(self, seconds: float) -> ActionResult:
        try:
            time.sleep(seconds)
            return ActionResult.ok(message=f"等待 {seconds} 秒")
        except Exception as e:
            return ActionResult.fail(f"等待失败: {e}", error=e)
