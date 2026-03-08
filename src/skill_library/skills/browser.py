"""
浏览器技能 - L3技能层
封装浏览器操作的高级技能
"""

import asyncio
import time
from pathlib import Path
from typing import Optional, Union, Any, Dict, List

from skill_library.atoms import (
    MouseController,
    KeyboardController,
    VisionController,
    SystemController,
)
from skill_library.utils.types import (
    ActionResult,
    SkillResult,
    Region,
    Position,
)
from skill_library.utils.config import get_config
from skill_library.utils.logger import get_logger

logger = get_logger(__name__)


class BrowserSkill:
    """
    浏览器技能
    提供浏览器操作的高级封装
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
        
        self._playwright = None
        self._browser = None
        self._page = None
    
    async def _init_playwright(self):
        if self._playwright is None:
            from playwright.async_api import async_playwright
            self._playwright = await async_playwright().start()
        return self._playwright
    
    async def open_browser(
        self,
        url: Optional[str] = None,
        browser_type: str = "chromium",
        headless: bool = False,
    ) -> SkillResult:
        try:
            playwright = await self._init_playwright()
            
            if browser_type == "firefox":
                self._browser = await playwright.firefox.launch(headless=headless)
            elif browser_type == "webkit":
                self._browser = await playwright.webkit.launch(headless=headless)
            else:
                self._browser = await playwright.chromium.launch(headless=headless)
            
            self._page = await self._browser.new_page()
            
            if url:
                await self._page.goto(url)
            
            logger.info(f"浏览器已启动: {browser_type}")
            return SkillResult.ok(
                message="浏览器已启动",
                data={"browser_type": browser_type, "url": url}
            )
        except Exception as e:
            logger.error(f"启动浏览器失败: {e}")
            return SkillResult.fail(f"启动浏览器失败: {e}")
    
    async def close_browser(self) -> SkillResult:
        try:
            if self._page:
                await self._page.close()
                self._page = None
            
            if self._browser:
                await self._browser.close()
                self._browser = None
            
            logger.info("浏览器已关闭")
            return SkillResult.ok(message="浏览器已关闭")
        except Exception as e:
            logger.error(f"关闭浏览器失败: {e}")
            return SkillResult.fail(f"关闭浏览器失败: {e}")
    
    async def navigate(self, url: str, wait_until: str = "load") -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.goto(url, wait_until=wait_until)
            
            logger.info(f"导航到: {url}")
            return SkillResult.ok(
                message=f"已导航到 {url}",
                data={"url": url, "title": await self._page.title()}
            )
        except Exception as e:
            logger.error(f"导航失败: {e}")
            return SkillResult.fail(f"导航失败: {e}")
    
    async def click(
        self,
        selector: str,
        timeout: float = 30.0,
        delay: float = 0.1,
    ) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.click(selector, timeout=timeout * 1000, delay=delay * 1000)
            
            logger.info(f"点击元素: {selector}")
            return SkillResult.ok(message=f"已点击元素", data={"selector": selector})
        except Exception as e:
            logger.error(f"点击失败: {e}")
            return SkillResult.fail(f"点击失败: {e}")
    
    async def type_text(
        self,
        selector: str,
        text: str,
        clear_first: bool = True,
        delay: float = 0.05,
    ) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            if clear_first:
                await self._page.fill(selector, "")
            
            await self._page.type(selector, text, delay=delay * 1000)
            
            logger.info(f"输入文本到 {selector}: {text[:30]}...")
            return SkillResult.ok(
                message="文本已输入",
                data={"selector": selector, "text": text}
            )
        except Exception as e:
            logger.error(f"输入文本失败: {e}")
            return SkillResult.fail(f"输入文本失败: {e}")
    
    async def fill(
        self,
        selector: str,
        value: str,
    ) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.fill(selector, value)
            
            logger.info(f"填充字段 {selector}: {value[:30]}...")
            return SkillResult.ok(
                message="字段已填充",
                data={"selector": selector, "value": value}
            )
        except Exception as e:
            logger.error(f"填充字段失败: {e}")
            return SkillResult.fail(f"填充字段失败: {e}")
    
    async def select(
        self,
        selector: str,
        value: Union[str, List[str]],
    ) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.select_option(selector, value)
            
            logger.info(f"选择选项 {selector}: {value}")
            return SkillResult.ok(
                message="选项已选择",
                data={"selector": selector, "value": value}
            )
        except Exception as e:
            logger.error(f"选择选项失败: {e}")
            return SkillResult.fail(f"选择选项失败: {e}")
    
    async def check(self, selector: str) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.check(selector)
            
            logger.info(f"勾选复选框: {selector}")
            return SkillResult.ok(message="已勾选", data={"selector": selector})
        except Exception as e:
            logger.error(f"勾选失败: {e}")
            return SkillResult.fail(f"勾选失败: {e}")
    
    async def uncheck(self, selector: str) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.uncheck(selector)
            
            logger.info(f"取消勾选: {selector}")
            return SkillResult.ok(message="已取消勾选", data={"selector": selector})
        except Exception as e:
            logger.error(f"取消勾选失败: {e}")
            return SkillResult.fail(f"取消勾选失败: {e}")
    
    async def scroll(
        self,
        direction: str = "down",
        amount: int = 300,
    ) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            if direction == "down":
                await self._page.mouse.wheel(0, amount)
            elif direction == "up":
                await self._page.mouse.wheel(0, -amount)
            elif direction == "right":
                await self._page.mouse.wheel(amount, 0)
            elif direction == "left":
                await self._page.mouse.wheel(-amount, 0)
            
            logger.info(f"滚动: {direction} {amount}")
            return SkillResult.ok(
                message=f"已滚动",
                data={"direction": direction, "amount": amount}
            )
        except Exception as e:
            logger.error(f"滚动失败: {e}")
            return SkillResult.fail(f"滚动失败: {e}")
    
    async def scroll_to_element(self, selector: str) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.locator(selector).scroll_into_view_if_needed()
            
            logger.info(f"滚动到元素: {selector}")
            return SkillResult.ok(message="已滚动到元素", data={"selector": selector})
        except Exception as e:
            logger.error(f"滚动到元素失败: {e}")
            return SkillResult.fail(f"滚动到元素失败: {e}")
    
    async def get_text(self, selector: str) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            text = await self._page.text_content(selector)
            
            logger.info(f"获取文本: {selector}")
            return SkillResult.ok(
                message="获取文本成功",
                data={"selector": selector, "text": text}
            )
        except Exception as e:
            logger.error(f"获取文本失败: {e}")
            return SkillResult.fail(f"获取文本失败: {e}")
    
    async def get_attribute(
        self,
        selector: str,
        attribute: str,
    ) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            value = await self._page.get_attribute(selector, attribute)
            
            logger.info(f"获取属性 {attribute}: {selector}")
            return SkillResult.ok(
                message="获取属性成功",
                data={"selector": selector, "attribute": attribute, "value": value}
            )
        except Exception as e:
            logger.error(f"获取属性失败: {e}")
            return SkillResult.fail(f"获取属性失败: {e}")
    
    async def get_value(self, selector: str) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            value = await self._page.input_value(selector)
            
            logger.info(f"获取输入值: {selector}")
            return SkillResult.ok(
                message="获取输入值成功",
                data={"selector": selector, "value": value}
            )
        except Exception as e:
            logger.error(f"获取输入值失败: {e}")
            return SkillResult.fail(f"获取输入值失败: {e}")
    
    async def screenshot(
        self,
        path: Optional[Union[str, Path]] = None,
        full_page: bool = False,
        selector: Optional[str] = None,
    ) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            if path is None:
                path = self.config.screenshot_dir / f"screenshot_{int(time.time() * 1000)}.png"
            else:
                path = Path(path)
            
            path.parent.mkdir(parents=True, exist_ok=True)
            
            if selector:
                await self._page.locator(selector).screenshot(path=str(path))
            else:
                await self._page.screenshot(path=str(path), full_page=full_page)
            
            logger.info(f"截图保存: {path}")
            return SkillResult.ok(
                message="截图成功",
                data={"path": str(path)}
            )
        except Exception as e:
            logger.error(f"截图失败: {e}")
            return SkillResult.fail(f"截图失败: {e}")
    
    async def wait_for_selector(
        self,
        selector: str,
        timeout: float = 30.0,
        state: str = "visible",
    ) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.wait_for_selector(
                selector,
                timeout=timeout * 1000,
                state=state
            )
            
            logger.info(f"等待元素: {selector}")
            return SkillResult.ok(message="元素已出现", data={"selector": selector})
        except Exception as e:
            logger.error(f"等待元素超时: {e}")
            return SkillResult.fail(f"等待元素超时: {e}")
    
    async def wait_for_navigation(
        self,
        timeout: float = 30.0,
    ) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.wait_for_load_state("networkidle", timeout=timeout * 1000)
            
            logger.info("等待导航完成")
            return SkillResult.ok(
                message="导航完成",
                data={"url": self._page.url, "title": await self._page.title()}
            )
        except Exception as e:
            logger.error(f"等待导航超时: {e}")
            return SkillResult.fail(f"等待导航超时: {e}")
    
    async def wait_for_text(
        self,
        text: str,
        timeout: float = 30.0,
    ) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.wait_for_function(
                f'document.body.innerText.includes("{text}")',
                timeout=timeout * 1000
            )
            
            logger.info(f"等待文本出现: {text[:30]}...")
            return SkillResult.ok(message="文本已出现", data={"text": text})
        except Exception as e:
            logger.error(f"等待文本超时: {e}")
            return SkillResult.fail(f"等待文本超时: {e}")
    
    async def get_url(self) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            url = self._page.url
            
            return SkillResult.ok(message="获取URL成功", data={"url": url})
        except Exception as e:
            logger.error(f"获取URL失败: {e}")
            return SkillResult.fail(f"获取URL失败: {e}")
    
    async def get_title(self) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            title = await self._page.title()
            
            return SkillResult.ok(message="获取标题成功", data={"title": title})
        except Exception as e:
            logger.error(f"获取标题失败: {e}")
            return SkillResult.fail(f"获取标题失败: {e}")
    
    async def evaluate(self, script: str) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            result = await self._page.evaluate(script)
            
            logger.info(f"执行脚本: {script[:50]}...")
            return SkillResult.ok(
                message="脚本执行成功",
                data={"script": script, "result": result}
            )
        except Exception as e:
            logger.error(f"执行脚本失败: {e}")
            return SkillResult.fail(f"执行脚本失败: {e}")
    
    async def query_selector_all(self, selector: str) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            elements = await self._page.query_selector_all(selector)
            
            logger.info(f"查询元素: {selector}, 找到 {len(elements)} 个")
            return SkillResult.ok(
                message="查询成功",
                data={"selector": selector, "count": len(elements)}
            )
        except Exception as e:
            logger.error(f"查询元素失败: {e}")
            return SkillResult.fail(f"查询元素失败: {e}")
    
    async def press_key(self, key: str) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.keyboard.press(key)
            
            logger.info(f"按键: {key}")
            return SkillResult.ok(message="按键成功", data={"key": key})
        except Exception as e:
            logger.error(f"按键失败: {e}")
            return SkillResult.fail(f"按键失败: {e}")
    
    async def go_back(self) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.go_back()
            
            logger.info("后退")
            return SkillResult.ok(message="已后退")
        except Exception as e:
            logger.error(f"后退失败: {e}")
            return SkillResult.fail(f"后退失败: {e}")
    
    async def go_forward(self) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.go_forward()
            
            logger.info("前进")
            return SkillResult.ok(message="已前进")
        except Exception as e:
            logger.error(f"前进失败: {e}")
            return SkillResult.fail(f"前进失败: {e}")
    
    async def refresh(self) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.reload()
            
            logger.info("刷新页面")
            return SkillResult.ok(message="已刷新")
        except Exception as e:
            logger.error(f"刷新失败: {e}")
            return SkillResult.fail(f"刷新失败: {e}")
    
    async def set_viewport(self, width: int, height: int) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.set_viewport_size({"width": width, "height": height})
            
            logger.info(f"设置视口: {width}x{height}")
            return SkillResult.ok(
                message="视口已设置",
                data={"width": width, "height": height}
            )
        except Exception as e:
            logger.error(f"设置视口失败: {e}")
            return SkillResult.fail(f"设置视口失败: {e}")
    
    async def accept_dialog(self) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            async def handle_dialog(dialog):
                await dialog.accept()
            
            self._page.on("dialog", handle_dialog)
            
            logger.info("设置对话框处理")
            return SkillResult.ok(message="对话框处理器已设置")
        except Exception as e:
            logger.error(f"设置对话框处理失败: {e}")
            return SkillResult.fail(f"设置对话框处理失败: {e}")
    
    async def upload_file(
        self,
        selector: str,
        file_path: Union[str, Path],
    ) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            path = Path(file_path)
            if not path.exists():
                return SkillResult.fail(f"文件不存在: {path}")
            
            await self._page.set_input_files(selector, str(path))
            
            logger.info(f"上传文件: {path}")
            return SkillResult.ok(
                message="文件已上传",
                data={"selector": selector, "file": str(path)}
            )
        except Exception as e:
            logger.error(f"上传文件失败: {e}")
            return SkillResult.fail(f"上传文件失败: {e}")
    
    async def download_file(
        self,
        selector: str,
        save_dir: Optional[Union[str, Path]] = None,
    ) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            save_path = Path(save_dir) if save_dir else self.config.temp_dir
            save_path.mkdir(parents=True, exist_ok=True)
            
            async with self._page.expect_download() as download_info:
                await self._page.click(selector)
            
            download = await download_info.value
            suggested_name = download.suggested_filename
            file_path = save_path / suggested_name
            await download.save_as(str(file_path))
            
            logger.info(f"下载文件: {file_path}")
            return SkillResult.ok(
                message="文件已下载",
                data={"path": str(file_path), "filename": suggested_name}
            )
        except Exception as e:
            logger.error(f"下载文件失败: {e}")
            return SkillResult.fail(f"下载文件失败: {e}")
    
    async def get_cookies(self) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            context = self._page.context
            cookies = await context.cookies()
            
            return SkillResult.ok(
                message="获取Cookies成功",
                data={"cookies": cookies}
            )
        except Exception as e:
            logger.error(f"获取Cookies失败: {e}")
            return SkillResult.fail(f"获取Cookies失败: {e}")
    
    async def set_cookies(self, cookies: List[Dict[str, Any]]) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            context = self._page.context
            await context.add_cookies(cookies)
            
            logger.info(f"设置Cookies: {len(cookies)} 个")
            return SkillResult.ok(message="Cookies已设置")
        except Exception as e:
            logger.error(f"设置Cookies失败: {e}")
            return SkillResult.fail(f"设置Cookies失败: {e}")
    
    async def hover(self, selector: str) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.hover(selector)
            
            logger.info(f"悬停: {selector}")
            return SkillResult.ok(message="已悬停", data={"selector": selector})
        except Exception as e:
            logger.error(f"悬停失败: {e}")
            return SkillResult.fail(f"悬停失败: {e}")
    
    async def focus(self, selector: str) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.focus(selector)
            
            logger.info(f"聚焦: {selector}")
            return SkillResult.ok(message="已聚焦", data={"selector": selector})
        except Exception as e:
            logger.error(f"聚焦失败: {e}")
            return SkillResult.fail(f"聚焦失败: {e}")
    
    async def is_visible(self, selector: str) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            visible = await self._page.is_visible(selector)
            
            return SkillResult.ok(
                message="检查可见性",
                data={"selector": selector, "visible": visible}
            )
        except Exception as e:
            logger.error(f"检查可见性失败: {e}")
            return SkillResult.fail(f"检查可见性失败: {e}")
    
    async def is_enabled(self, selector: str) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            enabled = await self._page.is_enabled(selector)
            
            return SkillResult.ok(
                message="检查可用性",
                data={"selector": selector, "enabled": enabled}
            )
        except Exception as e:
            logger.error(f"检查可用性失败: {e}")
            return SkillResult.fail(f"检查可用性失败: {e}")
    
    async def drag_and_drop(
        self,
        source_selector: str,
        target_selector: str,
    ) -> SkillResult:
        try:
            if not self._page:
                return SkillResult.fail("浏览器未启动")
            
            await self._page.drag_and_drop(source_selector, target_selector)
            
            logger.info(f"拖拽: {source_selector} -> {target_selector}")
            return SkillResult.ok(
                message="拖拽完成",
                data={"source": source_selector, "target": target_selector}
            )
        except Exception as e:
            logger.error(f"拖拽失败: {e}")
            return SkillResult.fail(f"拖拽失败: {e}")
