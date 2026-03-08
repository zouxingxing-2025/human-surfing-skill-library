"""
视觉感知控制器 - L2原子动作层
实现截图、OCR识别、元素定位等原子操作
"""

import time
from pathlib import Path
from typing import Optional, Union, Callable

import cv2
import numpy as np
from PIL import Image
import mss

from skill_library.utils.types import (
    ActionResult,
    ActionStatus,
    Position,
    Region,
)
from skill_library.utils.config import get_config
from skill_library.utils.logger import get_logger

logger = get_logger(__name__)


class VisionController:
    """
    视觉感知控制器
    提供截图、OCR识别、元素定位等原子操作
    """
    
    def __init__(
        self,
        screenshot_dir: Optional[Path] = None,
        confidence: Optional[float] = None,
        ocr_language: Optional[str] = None,
    ):
        self.config = get_config()
        self.screenshot_dir = screenshot_dir or self.config.screenshot_dir
        self.confidence = confidence or self.config.vision_confidence
        self.ocr_language = ocr_language or self.config.ocr_language
        
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)
        
        self._ocr_reader = None
        self._sct = None
    
    @property
    def sct(self):
        if self._sct is None:
            self._sct = mss.mss()
        return self._sct
    
    @property
    def ocr_reader(self):
        if self._ocr_reader is None:
            try:
                import easyocr
                self._ocr_reader = easyocr.Reader(
                    self.ocr_language.split("+"),
                    gpu=False
                )
            except ImportError:
                logger.warning("EasyOCR未安装，OCR功能不可用")
                return None
        return self._ocr_reader
    
    def screen_size(self) -> tuple[int, int]:
        with mss.mss() as sct:
            monitor = sct.monitors[1]
            return (monitor["width"], monitor["height"])
    
    def capture_screen(
        self,
        region: Optional[Region] = None,
        save_path: Optional[Union[str, Path]] = None,
    ) -> ActionResult:
        try:
            if region:
                monitor = {
                    "left": region.x,
                    "top": region.y,
                    "width": region.width,
                    "height": region.height
                }
            else:
                monitor = self.sct.monitors[1]
            
            screenshot = self.sct.grab(monitor)
            img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)
            
            if save_path:
                path = Path(save_path)
                path.parent.mkdir(parents=True, exist_ok=True)
                img.save(path)
                logger.debug(f"截图保存到: {path}")
            
            return ActionResult.ok(
                message="截图成功",
                data={
                    "image": img,
                    "region": region,
                    "path": str(save_path) if save_path else None
                }
            )
        except Exception as e:
            logger.error(f"截图失败: {e}")
            return ActionResult.fail(f"截图失败: {e}", error=e)
    
    def capture_and_save(
        self,
        filename: Optional[str] = None,
        region: Optional[Region] = None,
    ) -> ActionResult:
        if filename is None:
            filename = f"screenshot_{int(time.time() * 1000)}.png"
        
        save_path = self.screenshot_dir / filename
        return self.capture_screen(region=region, save_path=save_path)
    
    def capture_region(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        save_path: Optional[Union[str, Path]] = None,
    ) -> ActionResult:
        region = Region(x=x, y=y, width=width, height=height)
        return self.capture_screen(region=region, save_path=save_path)
    
    def load_image(self, path: Union[str, Path]) -> ActionResult:
        try:
            img = Image.open(path)
            return ActionResult.ok(
                message=f"加载图片成功: {path}",
                data={"image": img, "path": str(path)}
            )
        except Exception as e:
            logger.error(f"加载图片失败: {e}")
            return ActionResult.fail(f"加载图片失败: {e}", error=e)
    
    def find_template(
        self,
        template_path: Union[str, Path],
        region: Optional[Region] = None,
        confidence: Optional[float] = None,
    ) -> ActionResult:
        try:
            conf = confidence or self.confidence
            
            screen_result = self.capture_screen(region=region)
            if not screen_result.success:
                return screen_result
            
            screen_img = screen_result.data["image"]
            screen_array = np.array(screen_img)
            screen_gray = cv2.cvtColor(screen_array, cv2.COLOR_RGB2GRAY)
            
            template = cv2.imread(str(template_path), cv2.IMREAD_GRAYSCALE)
            if template is None:
                return ActionResult.fail(f"无法加载模板图片: {template_path}")
            
            result = cv2.matchTemplate(screen_gray, template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= conf:
                h, w = template.shape
                
                if region:
                    match_x = max_loc[0] + region.x
                    match_y = max_loc[1] + region.y
                else:
                    match_x, match_y = max_loc
                
                match_region = Region(
                    x=match_x,
                    y=match_y,
                    width=w,
                    height=h
                )
                
                logger.debug(f"找到模板匹配: {match_region.center}, 置信度: {max_val:.2f}")
                return ActionResult.ok(
                    message=f"找到模板匹配",
                    data={
                        "region": match_region,
                        "center": match_region.center,
                        "confidence": max_val
                    }
                )
            
            logger.debug(f"未找到模板匹配，最高置信度: {max_val:.2f}")
            return ActionResult.fail(
                f"未找到模板匹配，最高置信度: {max_val:.2f}"
            )
        except Exception as e:
            logger.error(f"模板匹配失败: {e}")
            return ActionResult.fail(f"模板匹配失败: {e}", error=e)
    
    def find_all_templates(
        self,
        template_path: Union[str, Path],
        region: Optional[Region] = None,
        confidence: Optional[float] = None,
    ) -> ActionResult:
        try:
            conf = confidence or self.confidence
            
            screen_result = self.capture_screen(region=region)
            if not screen_result.success:
                return screen_result
            
            screen_img = screen_result.data["image"]
            screen_array = np.array(screen_img)
            screen_gray = cv2.cvtColor(screen_array, cv2.COLOR_RGB2GRAY)
            
            template = cv2.imread(str(template_path), cv2.IMREAD_GRAYSCALE)
            if template is None:
                return ActionResult.fail(f"无法加载模板图片: {template_path}")
            
            result = cv2.matchTemplate(screen_gray, template, cv2.TM_CCOEFF_NORMED)
            h, w = template.shape
            
            locations = np.where(result >= conf)
            matches = []
            
            for pt in zip(*locations[::-1]):
                if region:
                    match_x = pt[0] + region.x
                    match_y = pt[1] + region.y
                else:
                    match_x, match_y = pt
                
                match_region = Region(
                    x=match_x,
                    y=match_y,
                    width=w,
                    height=h
                )
                matches.append({
                    "region": match_region,
                    "center": match_region.center,
                    "confidence": result[pt[1], pt[0]]
                })
            
            logger.debug(f"找到 {len(matches)} 个模板匹配")
            return ActionResult.ok(
                message=f"找到 {len(matches)} 个模板匹配",
                data={"matches": matches, "count": len(matches)}
            )
        except Exception as e:
            logger.error(f"模板匹配失败: {e}")
            return ActionResult.fail(f"模板匹配失败: {e}", error=e)
    
    def find_color(
        self,
        color: tuple[int, int, int],
        region: Optional[Region] = None,
        tolerance: int = 10,
    ) -> ActionResult:
        try:
            screen_result = self.capture_screen(region=region)
            if not screen_result.success:
                return screen_result
            
            screen_img = screen_result.data["image"]
            screen_array = np.array(screen_img)
            
            r, g, b = color
            lower = np.array([max(0, r - tolerance), max(0, g - tolerance), max(0, b - tolerance)])
            upper = np.array([min(255, r + tolerance), min(255, g + tolerance), min(255, b + tolerance)])
            
            mask = cv2.inRange(screen_array, lower, upper)
            locations = np.where(mask > 0)
            
            if len(locations[0]) > 0:
                y, x = locations[0][0], locations[1][0]
                
                if region:
                    found_x = x + region.x
                    found_y = y + region.y
                else:
                    found_x, found_y = x, y
                
                position = Position(x=found_x, y=found_y)
                
                logger.debug(f"找到颜色 {color} 在 {position}")
                return ActionResult.ok(
                    message=f"找到颜色",
                    data={"position": position, "color": color}
                )
            
            return ActionResult.fail(f"未找到颜色 {color}")
        except Exception as e:
            logger.error(f"颜色查找失败: {e}")
            return ActionResult.fail(f"颜色查找失败: {e}", error=e)
    
    def find_color_region(
        self,
        color: tuple[int, int, int],
        region: Optional[Region] = None,
        tolerance: int = 10,
    ) -> ActionResult:
        try:
            screen_result = self.capture_screen(region=region)
            if not screen_result.success:
                return screen_result
            
            screen_img = screen_result.data["image"]
            screen_array = np.array(screen_img)
            
            r, g, b = color
            lower = np.array([max(0, r - tolerance), max(0, g - tolerance), max(0, b - tolerance)])
            upper = np.array([min(255, r + tolerance), min(255, g + tolerance), min(255, b + tolerance)])
            
            mask = cv2.inRange(screen_array, lower, upper)
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if contours:
                largest = max(contours, key=cv2.contourArea)
                x, y, w, h = cv2.boundingRect(largest)
                
                if region:
                    found_region = Region(
                        x=x + region.x,
                        y=y + region.y,
                        width=w,
                        height=h
                    )
                else:
                    found_region = Region(x=x, y=y, width=w, height=h)
                
                logger.debug(f"找到颜色区域: {found_region}")
                return ActionResult.ok(
                    message=f"找到颜色区域",
                    data={"region": found_region, "color": color}
                )
            
            return ActionResult.fail(f"未找到颜色区域 {color}")
        except Exception as e:
            logger.error(f"颜色区域查找失败: {e}")
            return ActionResult.fail(f"颜色区域查找失败: {e}", error=e)
    
    def ocr_read(
        self,
        region: Optional[Region] = None,
        languages: Optional[list[str]] = None,
    ) -> ActionResult:
        try:
            if self.ocr_reader is None:
                return ActionResult.fail("OCR引擎未初始化")
            
            screen_result = self.capture_screen(region=region)
            if not screen_result.success:
                return screen_result
            
            screen_img = screen_result.data["image"]
            screen_array = np.array(screen_img)
            
            langs = languages or self.ocr_language.split("+")
            results = self.ocr_reader.readtext(screen_array)
            
            text_results = []
            for detection in results:
                bbox, text, confidence = detection
                x_coords = [point[0] for point in bbox]
                y_coords = [point[1] for point in bbox]
                
                text_region = Region(
                    x=int(min(x_coords)),
                    y=int(min(y_coords)),
                    width=int(max(x_coords) - min(x_coords)),
                    height=int(max(y_coords) - min(y_coords))
                )
                
                if region:
                    text_region = Region(
                        x=text_region.x + region.x,
                        y=text_region.y + region.y,
                        width=text_region.width,
                        height=text_region.height
                    )
                
                text_results.append({
                    "text": text,
                    "confidence": confidence,
                    "region": text_region
                })
            
            full_text = " ".join([t["text"] for t in text_results])
            
            logger.debug(f"OCR识别完成: {full_text[:50]}...")
            return ActionResult.ok(
                message="OCR识别完成",
                data={
                    "text": full_text,
                    "results": text_results
                }
            )
        except Exception as e:
            logger.error(f"OCR识别失败: {e}")
            return ActionResult.fail(f"OCR识别失败: {e}", error=e)
    
    def ocr_find_text(
        self,
        target_text: str,
        region: Optional[Region] = None,
        case_sensitive: bool = False,
    ) -> ActionResult:
        try:
            ocr_result = self.ocr_read(region=region)
            if not ocr_result.success:
                return ocr_result
            
            results = ocr_result.data["results"]
            search_text = target_text if case_sensitive else target_text.lower()
            
            for result in results:
                text = result["text"] if case_sensitive else result["text"].lower()
                
                if search_text in text:
                    logger.debug(f"找到文本 '{target_text}' 在 {result['region']}")
                    return ActionResult.ok(
                        message=f"找到文本",
                        data={
                            "text": target_text,
                            "region": result["region"],
                            "center": result["region"].center,
                            "confidence": result["confidence"],
                            "full_text": result["text"]
                        }
                    )
            
            return ActionResult.fail(f"未找到文本 '{target_text}'")
        except Exception as e:
            logger.error(f"文本查找失败: {e}")
            return ActionResult.fail(f"文本查找失败: {e}", error=e)
    
    def wait_for_image(
        self,
        template_path: Union[str, Path],
        timeout: float = 30.0,
        interval: float = 0.5,
        region: Optional[Region] = None,
        confidence: Optional[float] = None,
    ) -> ActionResult:
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            result = self.find_template(template_path, region, confidence)
            if result.success:
                return result
            
            time.sleep(interval)
        
        return ActionResult.timeout(f"等待图片超时: {template_path}")
    
    def wait_for_text(
        self,
        text: str,
        timeout: float = 30.0,
        interval: float = 0.5,
        region: Optional[Region] = None,
    ) -> ActionResult:
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            result = self.ocr_find_text(text, region)
            if result.success:
                return result
            
            time.sleep(interval)
        
        return ActionResult.timeout(f"等待文本超时: {text}")
    
    def wait_for_condition(
        self,
        condition: Callable[[], bool],
        timeout: float = 30.0,
        interval: float = 0.5,
    ) -> ActionResult:
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                if condition():
                    return ActionResult.ok(message="条件满足")
            except Exception as e:
                logger.debug(f"条件检查异常: {e}")
            
            time.sleep(interval)
        
        return ActionResult.timeout("等待条件超时")
    
    def get_pixel_color(
        self,
        x: int,
        y: int,
    ) -> ActionResult:
        try:
            region = Region(x=x, y=y, width=1, height=1)
            result = self.capture_screen(region=region)
            
            if result.success:
                img = result.data["image"]
                pixel = img.getpixel((0, 0))
                
                if isinstance(pixel, int):
                    color = (pixel, pixel, pixel)
                else:
                    color = pixel[:3]
                
                return ActionResult.ok(
                    message=f"获取像素颜色",
                    data={"position": Position(x=x, y=y), "color": color}
                )
            
            return result
        except Exception as e:
            logger.error(f"获取像素颜色失败: {e}")
            return ActionResult.fail(f"获取像素颜色失败: {e}", error=e)
    
    def compare_images(
        self,
        img1: Union[str, Path, Image.Image],
        img2: Union[str, Path, Image.Image],
    ) -> ActionResult:
        try:
            if isinstance(img1, (str, Path)):
                img1 = Image.open(img1)
            if isinstance(img2, (str, Path)):
                img2 = Image.open(img2)
            
            arr1 = np.array(img1)
            arr2 = np.array(img2)
            
            if arr1.shape != arr2.shape:
                return ActionResult.ok(
                    message="图片尺寸不同",
                    data={"similar": False, "reason": "size_mismatch"}
                )
            
            diff = np.abs(arr1.astype(float) - arr2.astype(float))
            similarity = 1 - (np.mean(diff) / 255)
            
            return ActionResult.ok(
                message=f"图片对比完成",
                data={
                    "similar": similarity > 0.95,
                    "similarity": float(similarity)
                }
            )
        except Exception as e:
            logger.error(f"图片对比失败: {e}")
            return ActionResult.fail(f"图片对比失败: {e}", error=e)
