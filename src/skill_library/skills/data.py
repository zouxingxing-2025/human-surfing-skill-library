"""
数据处理技能 - L3技能层
封装数据处理的高级技能
"""

import re
import json
from typing import Optional, Union, List, Dict, Any, Callable
from datetime import datetime

from skill_library.utils.types import SkillResult
from skill_library.utils.config import get_config
from skill_library.utils.logger import get_logger

logger = get_logger(__name__)


class DataSkill:
    """
    数据处理技能
    提供数据处理的高级封装
    """
    
    def __init__(self):
        self.config = get_config()
        self._llm = None
    
    def _get_llm(self):
        if self._llm is None:
            try:
                from langchain_openai import ChatOpenAI
                self._llm = ChatOpenAI(
                    model=self.config.model_name,
                    api_key=self.config.openai_api_key,
                    base_url=self.config.openai_api_base,
                )
            except Exception as e:
                logger.warning(f"LLM初始化失败: {e}")
        return self._llm
    
    def summarize(
        self,
        text: str,
        max_length: int = 200,
        style: str = "简洁",
    ) -> SkillResult:
        try:
            llm = self._get_llm()
            if llm is None:
                return SkillResult.fail("LLM未初始化，请配置OPENAI_API_KEY")
            
            prompt = f"""请用{style}的方式总结以下文本，不超过{max_length}字：

{text}

总结："""
            
            response = llm.invoke(prompt)
            summary = response.content
            
            logger.info(f"文本总结完成: {summary[:50]}...")
            return SkillResult.ok(
                message="总结完成",
                data={"summary": summary, "original_length": len(text)}
            )
        except Exception as e:
            logger.error(f"总结失败: {e}")
            return SkillResult.fail(f"总结失败: {e}")
    
    def extract_info(
        self,
        text: str,
        fields: List[str],
    ) -> SkillResult:
        try:
            llm = self._get_llm()
            if llm is None:
                return SkillResult.fail("LLM未初始化，请配置OPENAI_API_KEY")
            
            fields_str = "、".join(fields)
            prompt = f"""请从以下文本中提取信息，提取字段：{fields_str}

文本：
{text}

请以JSON格式返回提取结果，例如：
{{"字段1": "值1", "字段2": "值2"}}

如果某字段无法提取，请设为null。"""
            
            response = llm.invoke(prompt)
            content = response.content
            
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = {}
            
            logger.info(f"信息提取完成: {result}")
            return SkillResult.ok(
                message="提取完成",
                data={"extracted": result, "fields": fields}
            )
        except json.JSONDecodeError as e:
            return SkillResult.fail(f"JSON解析失败: {e}")
        except Exception as e:
            logger.error(f"信息提取失败: {e}")
            return SkillResult.fail(f"信息提取失败: {e}")
    
    def classify(
        self,
        text: str,
        categories: List[str],
    ) -> SkillResult:
        try:
            llm = self._get_llm()
            if llm is None:
                return SkillResult.fail("LLM未初始化，请配置OPENAI_API_KEY")
            
            categories_str = "、".join(categories)
            prompt = f"""请将以下文本分类到以下类别之一：{categories_str}

文本：
{text}

请只返回类别名称，不要其他内容。"""
            
            response = llm.invoke(prompt)
            category = response.content.strip()
            
            if category not in categories:
                closest = min(categories, key=lambda x: len(set(x) & set(category)))
                category = closest
            
            logger.info(f"文本分类完成: {category}")
            return SkillResult.ok(
                message="分类完成",
                data={"category": category, "categories": categories}
            )
        except Exception as e:
            logger.error(f"分类失败: {e}")
            return SkillResult.fail(f"分类失败: {e}")
    
    def translate(
        self,
        text: str,
        target_language: str,
        source_language: Optional[str] = None,
    ) -> SkillResult:
        try:
            llm = self._get_llm()
            if llm is None:
                return SkillResult.fail("LLM未初始化，请配置OPENAI_API_KEY")
            
            if source_language:
                prompt = f"""请将以下{source_language}文本翻译成{target_language}：

{text}

翻译："""
            else:
                prompt = f"""请将以下文本翻译成{target_language}：

{text}

翻译："""
            
            response = llm.invoke(prompt)
            translation = response.content
            
            logger.info(f"翻译完成: {translation[:50]}...")
            return SkillResult.ok(
                message="翻译完成",
                data={
                    "translation": translation,
                    "source": source_language,
                    "target": target_language
                }
            )
        except Exception as e:
            logger.error(f"翻译失败: {e}")
            return SkillResult.fail(f"翻译失败: {e}")
    
    def format_data(
        self,
        data: Any,
        format_type: str = "json",
        indent: int = 2,
    ) -> SkillResult:
        try:
            if format_type == "json":
                result = json.dumps(data, indent=indent, ensure_ascii=False)
            elif format_type == "yaml":
                import yaml
                result = yaml.dump(data, allow_unicode=True, default_flow_style=False)
            elif format_type == "csv":
                import csv
                import io
                buffer = io.StringIO()
                
                if isinstance(data, list) and data:
                    if isinstance(data[0], dict):
                        writer = csv.DictWriter(buffer, fieldnames=data[0].keys())
                        writer.writeheader()
                        writer.writerows(data)
                    else:
                        writer = csv.writer(buffer)
                        writer.writerows(data)
                
                result = buffer.getvalue()
            elif format_type == "table":
                if isinstance(data, list) and data:
                    if isinstance(data[0], dict):
                        headers = list(data[0].keys())
                        col_widths = {h: len(h) for h in headers}
                        for row in data:
                            for h in headers:
                                col_widths[h] = max(col_widths[h], len(str(row.get(h, ""))))
                        
                        lines = []
                        header_line = " | ".join(h.ljust(col_widths[h]) for h in headers)
                        lines.append(header_line)
                        lines.append("-" * len(header_line))
                        
                        for row in data:
                            line = " | ".join(str(row.get(h, "")).ljust(col_widths[h]) for h in headers)
                            lines.append(line)
                        
                        result = "\n".join(lines)
                    else:
                        result = "\n".join(str(row) for row in data)
                else:
                    result = str(data)
            else:
                result = str(data)
            
            return SkillResult.ok(
                message="格式化完成",
                data={"formatted": result, "format": format_type}
            )
        except Exception as e:
            logger.error(f"格式化失败: {e}")
            return SkillResult.fail(f"格式化失败: {e}")
    
    def parse_data(
        self,
        text: str,
        format_type: str = "json",
    ) -> SkillResult:
        try:
            if format_type == "json":
                data = json.loads(text)
            elif format_type == "yaml":
                import yaml
                data = yaml.safe_load(text)
            elif format_type == "csv":
                import csv
                import io
                reader = csv.DictReader(io.StringIO(text))
                data = list(reader)
            elif format_type == "key_value":
                data = {}
                for line in text.strip().split("\n"):
                    if ":" in line or "=" in line:
                        sep = ":" if ":" in line else "="
                        key, value = line.split(sep, 1)
                        data[key.strip()] = value.strip()
            else:
                data = text
            
            return SkillResult.ok(
                message="解析完成",
                data={"data": data, "format": format_type}
            )
        except Exception as e:
            logger.error(f"解析失败: {e}")
            return SkillResult.fail(f"解析失败: {e}")
    
    def extract_urls(self, text: str) -> SkillResult:
        try:
            url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
            urls = re.findall(url_pattern, text)
            
            return SkillResult.ok(
                message="URL提取完成",
                data={"urls": urls, "count": len(urls)}
            )
        except Exception as e:
            return SkillResult.fail(f"URL提取失败: {e}")
    
    def extract_emails(self, text: str) -> SkillResult:
        try:
            email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
            emails = re.findall(email_pattern, text)
            
            return SkillResult.ok(
                message="邮箱提取完成",
                data={"emails": emails, "count": len(emails)}
            )
        except Exception as e:
            return SkillResult.fail(f"邮箱提取失败: {e}")
    
    def extract_phones(self, text: str) -> SkillResult:
        try:
            patterns = [
                r'1[3-9]\d{9}',
                r'\d{3,4}-\d{7,8}',
                r'\d{3,4}\s\d{7,8}',
                r'\+?\d{1,3}[\s-]?\d{3,4}[\s-]?\d{4}',
            ]
            
            phones = []
            for pattern in patterns:
                phones.extend(re.findall(pattern, text))
            
            phones = list(set(phones))
            
            return SkillResult.ok(
                message="电话提取完成",
                data={"phones": phones, "count": len(phones)}
            )
        except Exception as e:
            return SkillResult.fail(f"电话提取失败: {e}")
    
    def extract_dates(self, text: str) -> SkillResult:
        try:
            patterns = [
                (r'\d{4}-\d{2}-\d{2}', '%Y-%m-%d'),
                (r'\d{4}/\d{2}/\d{2}', '%Y/%m/%d'),
                (r'\d{2}-\d{2}-\d{4}', '%m-%d-%Y'),
                (r'\d{2}/\d{2}/\d{4}', '%m/%d/%Y'),
                (r'\d{4}年\d{1,2}月\d{1,2}日', None),
            ]
            
            dates = []
            for pattern, _ in patterns:
                matches = re.findall(pattern, text)
                dates.extend(matches)
            
            dates = list(set(dates))
            
            return SkillResult.ok(
                message="日期提取完成",
                data={"dates": dates, "count": len(dates)}
            )
        except Exception as e:
            return SkillResult.fail(f"日期提取失败: {e}")
    
    def extract_numbers(self, text: str) -> SkillResult:
        try:
            int_pattern = r'-?\d+'
            float_pattern = r'-?\d+\.?\d*'
            
            integers = re.findall(int_pattern, text)
            floats = re.findall(float_pattern, text)
            
            numbers = {
                "integers": [int(n) for n in integers],
                "floats": [float(n) for n in floats if '.' in n],
            }
            
            return SkillResult.ok(
                message="数字提取完成",
                data=numbers
            )
        except Exception as e:
            return SkillResult.fail(f"数字提取失败: {e}")
    
    def replace_text(
        self,
        text: str,
        old: str,
        new: str,
        use_regex: bool = False,
    ) -> SkillResult:
        try:
            if use_regex:
                result = re.sub(old, new, text)
            else:
                result = text.replace(old, new)
            
            return SkillResult.ok(
                message="文本替换完成",
                data={"result": result, "old": old, "new": new}
            )
        except Exception as e:
            return SkillResult.fail(f"文本替换失败: {e}")
    
    def split_text(
        self,
        text: str,
        delimiter: str = "\n",
        max_split: int = -1,
    ) -> SkillResult:
        try:
            if max_split > 0:
                parts = text.split(delimiter, max_split)
            else:
                parts = text.split(delimiter)
            
            return SkillResult.ok(
                message="文本分割完成",
                data={"parts": parts, "count": len(parts)}
            )
        except Exception as e:
            return SkillResult.fail(f"文本分割失败: {e}")
    
    def join_text(
        self,
        parts: List[str],
        delimiter: str = "\n",
    ) -> SkillResult:
        try:
            result = delimiter.join(parts)
            
            return SkillResult.ok(
                message="文本合并完成",
                data={"result": result}
            )
        except Exception as e:
            return SkillResult.fail(f"文本合并失败: {e}")
    
    def trim_text(
        self,
        text: str,
        chars: Optional[str] = None,
    ) -> SkillResult:
        try:
            result = text.strip(chars)
            
            return SkillResult.ok(
                message="文本修剪完成",
                data={"result": result}
            )
        except Exception as e:
            return SkillResult.fail(f"文本修剪失败: {e}")
    
    def count_words(self, text: str) -> SkillResult:
        try:
            chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
            english_words = len(re.findall(r'[a-zA-Z]+', text))
            total_chars = len(text)
            
            return SkillResult.ok(
                message="字数统计完成",
                data={
                    "chinese_chars": chinese_chars,
                    "english_words": english_words,
                    "total_chars": total_chars,
                    "total_words": chinese_chars + english_words
                }
            )
        except Exception as e:
            return SkillResult.fail(f"字数统计失败: {e}")
    
    def filter_list(
        self,
        items: List[Any],
        condition: Callable[[Any], bool],
    ) -> SkillResult:
        try:
            result = [item for item in items if condition(item)]
            
            return SkillResult.ok(
                message="列表过滤完成",
                data={"result": result, "original_count": len(items), "filtered_count": len(result)}
            )
        except Exception as e:
            return SkillResult.fail(f"列表过滤失败: {e}")
    
    def sort_list(
        self,
        items: List[Any],
        key: Optional[str] = None,
        reverse: bool = False,
    ) -> SkillResult:
        try:
            if key and items and isinstance(items[0], dict):
                result = sorted(items, key=lambda x: x.get(key, ""), reverse=reverse)
            else:
                result = sorted(items, reverse=reverse)
            
            return SkillResult.ok(
                message="列表排序完成",
                data={"result": result}
            )
        except Exception as e:
            return SkillResult.fail(f"列表排序失败: {e}")
    
    def unique_list(
        self,
        items: List[Any],
    ) -> SkillResult:
        try:
            seen = set()
            result = []
            for item in items:
                item_key = json.dumps(item, sort_keys=True) if isinstance(item, dict) else item
                if item_key not in seen:
                    seen.add(item_key)
                    result.append(item)
            
            return SkillResult.ok(
                message="列表去重完成",
                data={"result": result, "original_count": len(items), "unique_count": len(result)}
            )
        except Exception as e:
            return SkillResult.fail(f"列表去重失败: {e}")
    
    def group_by(
        self,
        items: List[Dict],
        key: str,
    ) -> SkillResult:
        try:
            groups = {}
            for item in items:
                group_key = item.get(key, "unknown")
                if group_key not in groups:
                    groups[group_key] = []
                groups[group_key].append(item)
            
            return SkillResult.ok(
                message="分组完成",
                data={"groups": groups, "group_count": len(groups)}
            )
        except Exception as e:
            return SkillResult.fail(f"分组失败: {e}")
    
    def current_time(
        self,
        format_str: str = "%Y-%m-%d %H:%M:%S",
    ) -> SkillResult:
        try:
            now = datetime.now()
            formatted = now.strftime(format_str)
            
            return SkillResult.ok(
                message="获取当前时间",
                data={
                    "formatted": formatted,
                    "timestamp": now.timestamp(),
                    "datetime": now.isoformat()
                }
            )
        except Exception as e:
            return SkillResult.fail(f"获取时间失败: {e}")
