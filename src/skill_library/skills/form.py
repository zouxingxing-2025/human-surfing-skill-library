"""
表单技能 - L3技能层
封装表单操作的高级技能
"""

import time
from typing import Optional, Union, Dict, Any, List

from skill_library.atoms import (
    MouseController,
    KeyboardController,
    VisionController,
)
from skill_library.utils.types import SkillResult, Region
from skill_library.utils.config import get_config
from skill_library.utils.logger import get_logger

logger = get_logger(__name__)


class FormSkill:
    """
    表单技能
    提供表单操作的高级封装
    """
    
    def __init__(
        self,
        mouse: Optional[MouseController] = None,
        keyboard: Optional[KeyboardController] = None,
        vision: Optional[VisionController] = None,
    ):
        self.config = get_config()
        self.mouse = mouse or MouseController()
        self.keyboard = keyboard or KeyboardController()
        self.vision = vision or VisionController()
    
    def fill_field(
        self,
        field_region: Region,
        value: str,
        clear_first: bool = True,
        type_delay: Optional[float] = None,
    ) -> SkillResult:
        try:
            click_result = self.mouse.click_region(field_region)
            if not click_result.success:
                return SkillResult.fail(f"点击字段失败: {click_result.message}")
            
            time.sleep(0.1)
            
            if clear_first:
                clear_result = self.keyboard.clear_field()
                if not clear_result.success:
                    return SkillResult.fail(f"清除字段失败: {clear_result.message}")
            
            type_result = self.keyboard.type_text(value, delay=type_delay)
            if not type_result.success:
                return SkillResult.fail(f"输入失败: {type_result.message}")
            
            logger.info(f"填充字段: {value[:30]}...")
            return SkillResult.ok(
                message="字段填充成功",
                data={"value": value, "region": field_region}
            )
        except Exception as e:
            logger.error(f"填充字段失败: {e}")
            return SkillResult.fail(f"填充字段失败: {e}")
    
    def fill_form(
        self,
        fields: Dict[str, Dict[str, Any]],
        submit_after: bool = False,
        delay_between: float = 0.2,
    ) -> SkillResult:
        try:
            results = []
            
            for field_name, field_config in fields.items():
                region = field_config.get("region")
                value = field_config.get("value")
                clear = field_config.get("clear_first", True)
                
                if region and value is not None:
                    if isinstance(region, dict):
                        region = Region(**region)
                    
                    result = self.fill_field(region, value, clear_first=clear)
                    results.append({
                        "field": field_name,
                        "success": result.success,
                        "message": result.message
                    })
                    
                    if not result.success:
                        logger.warning(f"字段 {field_name} 填充失败")
                    
                    time.sleep(delay_between)
            
            if submit_after:
                time.sleep(0.5)
                submit_result = self.keyboard.enter()
                results.append({
                    "field": "_submit",
                    "success": submit_result.success,
                    "message": "提交表单"
                })
            
            success_count = sum(1 for r in results if r["success"])
            
            logger.info(f"表单填充完成: {success_count}/{len(results)} 成功")
            return SkillResult.ok(
                message=f"表单填充完成",
                data={"results": results, "success_count": success_count}
            )
        except Exception as e:
            logger.error(f"表单填充失败: {e}")
            return SkillResult.fail(f"表单填充失败: {e}")
    
    def select_option(
        self,
        field_region: Region,
        option: str,
        method: str = "type",
    ) -> SkillResult:
        try:
            click_result = self.mouse.click_region(field_region)
            if not click_result.success:
                return SkillResult.fail(f"点击下拉框失败: {click_result.message}")
            
            time.sleep(0.2)
            
            if method == "type":
                type_result = self.keyboard.type_text(option)
                if not type_result.success:
                    return SkillResult.fail(f"输入选项失败: {type_result.message}")
                
                time.sleep(0.1)
                self.keyboard.enter()
            
            elif method == "arrow":
                self.keyboard.arrow_down()
                time.sleep(0.1)
                self.keyboard.enter()
            
            logger.info(f"选择选项: {option}")
            return SkillResult.ok(
                message="选项已选择",
                data={"option": option}
            )
        except Exception as e:
            logger.error(f"选择选项失败: {e}")
            return SkillResult.fail(f"选择选项失败: {e}")
    
    def check_checkbox(
        self,
        checkbox_region: Region,
        checked: bool = True,
    ) -> SkillResult:
        try:
            click_result = self.mouse.click_region(checkbox_region)
            if not click_result.success:
                return SkillResult.fail(f"点击复选框失败: {click_result.message}")
            
            logger.info(f"复选框操作: {'勾选' if checked else '取消勾选'}")
            return SkillResult.ok(
                message=f"复选框已{'勾选' if checked else '取消勾选'}",
                data={"checked": checked}
            )
        except Exception as e:
            logger.error(f"复选框操作失败: {e}")
            return SkillResult.fail(f"复选框操作失败: {e}")
    
    def select_radio(
        self,
        radio_region: Region,
    ) -> SkillResult:
        try:
            click_result = self.mouse.click_region(radio_region)
            if not click_result.success:
                return SkillResult.fail(f"点击单选框失败: {click_result.message}")
            
            logger.info("单选框已选择")
            return SkillResult.ok(message="单选框已选择")
        except Exception as e:
            logger.error(f"单选框操作失败: {e}")
            return SkillResult.fail(f"单选框操作失败: {e}")
    
    def upload_file(
        self,
        button_region: Region,
        file_path: str,
    ) -> SkillResult:
        try:
            click_result = self.mouse.click_region(button_region)
            if not click_result.success:
                return SkillResult.fail(f"点击上传按钮失败: {click_result.message}")
            
            time.sleep(0.5)
            
            type_result = self.keyboard.type_text(file_path)
            if not type_result.success:
                return SkillResult.fail(f"输入文件路径失败: {type_result.message}")
            
            time.sleep(0.1)
            self.keyboard.enter()
            
            logger.info(f"上传文件: {file_path}")
            return SkillResult.ok(
                message="文件上传成功",
                data={"file_path": file_path}
            )
        except Exception as e:
            logger.error(f"文件上传失败: {e}")
            return SkillResult.fail(f"文件上传失败: {e}")
    
    def fill_by_label(
        self,
        label_text: str,
        value: str,
        clear_first: bool = True,
    ) -> SkillResult:
        try:
            ocr_result = self.vision.ocr_find_text(label_text)
            if not ocr_result.success:
                return SkillResult.fail(f"未找到标签: {label_text}")
            
            label_region = ocr_result.data["region"]
            
            field_x = label_region.x + label_region.width + 50
            field_y = label_region.y + label_region.height // 2
            
            field_region = Region(
                x=field_x,
                y=field_y - 15,
                width=200,
                height=30
            )
            
            return self.fill_field(field_region, value, clear_first=clear_first)
        except Exception as e:
            logger.error(f"按标签填充失败: {e}")
            return SkillResult.fail(f"按标签填充失败: {e}")
    
    def fill_by_template(
        self,
        template_path: str,
        value: str,
        offset_x: int = 0,
        offset_y: int = 0,
        clear_first: bool = True,
    ) -> SkillResult:
        try:
            find_result = self.vision.find_template(template_path)
            if not find_result.success:
                return SkillResult.fail(f"未找到模板: {template_path}")
            
            template_region = find_result.data["region"]
            
            field_x = template_region.x + offset_x
            field_y = template_region.y + offset_y
            
            field_region = Region(
                x=field_x,
                y=field_y,
                width=200,
                height=30
            )
            
            return self.fill_field(field_region, value, clear_first=clear_first)
        except Exception as e:
            logger.error(f"按模板填充失败: {e}")
            return SkillResult.fail(f"按模板填充失败: {e}")
    
    def click_button(
        self,
        button_text: str,
    ) -> SkillResult:
        try:
            ocr_result = self.vision.ocr_find_text(button_text)
            if not ocr_result.success:
                return SkillResult.fail(f"未找到按钮: {button_text}")
            
            button_region = ocr_result.data["region"]
            
            click_result = self.mouse.click_region(button_region)
            if not click_result.success:
                return SkillResult.fail(f"点击按钮失败: {click_result.message}")
            
            logger.info(f"点击按钮: {button_text}")
            return SkillResult.ok(
                message="按钮已点击",
                data={"button": button_text}
            )
        except Exception as e:
            logger.error(f"点击按钮失败: {e}")
            return SkillResult.fail(f"点击按钮失败: {e}")
    
    def click_button_template(
        self,
        template_path: str,
    ) -> SkillResult:
        try:
            find_result = self.vision.find_template(template_path)
            if not find_result.success:
                return SkillResult.fail(f"未找到按钮模板: {template_path}")
            
            button_region = find_result.data["region"]
            
            click_result = self.mouse.click_region(button_region)
            if not click_result.success:
                return SkillResult.fail(f"点击按钮失败: {click_result.message}")
            
            logger.info(f"点击按钮模板: {template_path}")
            return SkillResult.ok(message="按钮已点击")
        except Exception as e:
            logger.error(f"点击按钮模板失败: {e}")
            return SkillResult.fail(f"点击按钮模板失败: {e}")
    
    def submit_form(
        self,
        submit_button_region: Optional[Region] = None,
        use_enter: bool = False,
    ) -> SkillResult:
        try:
            if use_enter:
                result = self.keyboard.enter()
                if result.success:
                    return SkillResult.ok(message="表单已提交（回车）")
                return SkillResult.fail("提交失败")
            
            if submit_button_region:
                click_result = self.mouse.click_region(submit_button_region)
                if click_result.success:
                    return SkillResult.ok(message="表单已提交")
                return SkillResult.fail(f"点击提交按钮失败: {click_result.message}")
            
            return SkillResult.fail("需要提供提交按钮区域或使用回车")
        except Exception as e:
            logger.error(f"提交表单失败: {e}")
            return SkillResult.fail(f"提交表单失败: {e}")
    
    def clear_form(
        self,
        fields: List[Region],
    ) -> SkillResult:
        try:
            for field_region in fields:
                click_result = self.mouse.click_region(field_region)
                if click_result.success:
                    self.keyboard.clear_field()
                    time.sleep(0.1)
            
            logger.info(f"清空表单: {len(fields)} 个字段")
            return SkillResult.ok(
                message="表单已清空",
                data={"cleared_count": len(fields)}
            )
        except Exception as e:
            logger.error(f"清空表单失败: {e}")
            return SkillResult.fail(f"清空表单失败: {e}")
    
    def validate_field(
        self,
        field_region: Region,
        expected_value: str,
    ) -> SkillResult:
        try:
            ocr_result = self.vision.ocr_read(region=field_region)
            if not ocr_result.success:
                return SkillResult.fail("OCR识别失败")
            
            actual_text = ocr_result.data["text"]
            is_valid = expected_value in actual_text
            
            return SkillResult.ok(
                message="字段验证完成",
                data={
                    "expected": expected_value,
                    "actual": actual_text,
                    "valid": is_valid
                }
            )
        except Exception as e:
            logger.error(f"字段验证失败: {e}")
            return SkillResult.fail(f"字段验证失败: {e}")
    
    def tab_to_field(
        self,
        tab_count: int,
        value: str,
        clear_first: bool = True,
    ) -> SkillResult:
        try:
            for _ in range(tab_count):
                self.keyboard.tab()
                time.sleep(0.1)
            
            if clear_first:
                self.keyboard.clear_field()
            
            type_result = self.keyboard.type_text(value)
            
            if type_result.success:
                return SkillResult.ok(
                    message="Tab导航填充成功",
                    data={"tab_count": tab_count, "value": value}
                )
            return SkillResult.fail("输入失败")
        except Exception as e:
            logger.error(f"Tab导航填充失败: {e}")
            return SkillResult.fail(f"Tab导航填充失败: {e}")
    
    def fill_date_field(
        self,
        field_region: Region,
        date_str: str,
        format_type: str = "auto",
    ) -> SkillResult:
        try:
            click_result = self.mouse.click_region(field_region)
            if not click_result.success:
                return SkillResult.fail("点击日期字段失败")
            
            time.sleep(0.2)
            
            self.keyboard.clear_field()
            
            if format_type == "auto":
                date_value = date_str.replace("-", "").replace("/", "").replace("年", "").replace("月", "").replace("日", "")
            else:
                date_value = date_str
            
            type_result = self.keyboard.type_text(date_value)
            
            if type_result.success:
                self.keyboard.enter()
                return SkillResult.ok(
                    message="日期填充成功",
                    data={"date": date_str}
                )
            return SkillResult.fail("输入日期失败")
        except Exception as e:
            logger.error(f"日期填充失败: {e}")
            return SkillResult.fail(f"日期填充失败: {e}")
    
    def fill_dropdown_search(
        self,
        field_region: Region,
        search_text: str,
        select_index: int = 0,
    ) -> SkillResult:
        try:
            click_result = self.mouse.click_region(field_region)
            if not click_result.success:
                return SkillResult.fail("点击下拉搜索框失败")
            
            time.sleep(0.2)
            
            type_result = self.keyboard.type_text(search_text)
            if not type_result.success:
                return SkillResult.fail("输入搜索文本失败")
            
            time.sleep(0.5)
            
            for _ in range(select_index):
                self.keyboard.arrow_down()
                time.sleep(0.1)
            
            self.keyboard.enter()
            
            logger.info(f"下拉搜索选择: {search_text}")
            return SkillResult.ok(
                message="下拉搜索选择成功",
                data={"search_text": search_text, "index": select_index}
            )
        except Exception as e:
            logger.error(f"下拉搜索选择失败: {e}")
            return SkillResult.fail(f"下拉搜索选择失败: {e}")
