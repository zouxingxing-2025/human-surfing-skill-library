"""
文件技能 - L3技能层
封装文件操作的高级技能
"""

from pathlib import Path
from typing import Optional, Union, List, Dict, Any

from skill_library.atoms import FileSystemController
from skill_library.utils.types import SkillResult
from skill_library.utils.config import get_config
from skill_library.utils.logger import get_logger

logger = get_logger(__name__)


class FileSkill:
    """
    文件技能
    提供文件操作的高级封装
    """
    
    def __init__(
        self,
        fs: Optional[FileSystemController] = None,
    ):
        self.config = get_config()
        self.fs = fs or FileSystemController()
    
    def read(
        self,
        path: Union[str, Path],
        encoding: str = "utf-8",
    ) -> SkillResult:
        result = self.fs.read_file(path, encoding=encoding)
        
        if result.success:
            return SkillResult.ok(
                message="读取文件成功",
                data={
                    "path": str(path),
                    "content": result.data["content"]
                }
            )
        return SkillResult.fail(result.message)
    
    def write(
        self,
        path: Union[str, Path],
        content: Union[str, bytes],
        encoding: str = "utf-8",
        append: bool = False,
    ) -> SkillResult:
        binary = isinstance(content, bytes)
        result = self.fs.write_file(
            path,
            content,
            encoding=encoding,
            binary=binary,
            append=append
        )
        
        if result.success:
            return SkillResult.ok(
                message="写入文件成功",
                data={"path": str(path)}
            )
        return SkillResult.fail(result.message)
    
    def read_json(
        self,
        path: Union[str, Path],
    ) -> SkillResult:
        try:
            import json
            
            result = self.fs.read_file(path)
            if not result.success:
                return SkillResult.fail(result.message)
            
            data = json.loads(result.data["content"])
            
            return SkillResult.ok(
                message="读取JSON成功",
                data={"path": str(path), "data": data}
            )
        except json.JSONDecodeError as e:
            return SkillResult.fail(f"JSON解析失败: {e}")
        except Exception as e:
            return SkillResult.fail(f"读取JSON失败: {e}")
    
    def write_json(
        self,
        path: Union[str, Path],
        data: Any,
        indent: int = 2,
        ensure_ascii: bool = False,
    ) -> SkillResult:
        try:
            import json
            
            content = json.dumps(data, indent=indent, ensure_ascii=ensure_ascii)
            result = self.fs.write_file(path, content)
            
            if result.success:
                return SkillResult.ok(
                    message="写入JSON成功",
                    data={"path": str(path)}
                )
            return SkillResult.fail(result.message)
        except Exception as e:
            return SkillResult.fail(f"写入JSON失败: {e}")
    
    def read_yaml(
        self,
        path: Union[str, Path],
    ) -> SkillResult:
        try:
            import yaml
            
            result = self.fs.read_file(path)
            if not result.success:
                return SkillResult.fail(result.message)
            
            data = yaml.safe_load(result.data["content"])
            
            return SkillResult.ok(
                message="读取YAML成功",
                data={"path": str(path), "data": data}
            )
        except ImportError:
            return SkillResult.fail("PyYAML未安装，请运行: pip install pyyaml")
        except Exception as e:
            return SkillResult.fail(f"读取YAML失败: {e}")
    
    def write_yaml(
        self,
        path: Union[str, Path],
        data: Any,
    ) -> SkillResult:
        try:
            import yaml
            
            content = yaml.dump(data, allow_unicode=True, default_flow_style=False)
            result = self.fs.write_file(path, content)
            
            if result.success:
                return SkillResult.ok(
                    message="写入YAML成功",
                    data={"path": str(path)}
                )
            return SkillResult.fail(result.message)
        except ImportError:
            return SkillResult.fail("PyYAML未安装，请运行: pip install pyyaml")
        except Exception as e:
            return SkillResult.fail(f"写入YAML失败: {e}")
    
    def read_csv(
        self,
        path: Union[str, Path],
        delimiter: str = ",",
        has_header: bool = True,
    ) -> SkillResult:
        try:
            import csv
            
            result = self.fs.read_file(path)
            if not result.success:
                return SkillResult.fail(result.message)
            
            lines = result.data["content"].strip().split("\n")
            reader = csv.reader(lines, delimiter=delimiter)
            rows = list(reader)
            
            if has_header and rows:
                headers = rows[0]
                data = [dict(zip(headers, row)) for row in rows[1:]]
            else:
                data = rows
            
            return SkillResult.ok(
                message="读取CSV成功",
                data={"path": str(path), "data": data, "rows": len(data)}
            )
        except Exception as e:
            return SkillResult.fail(f"读取CSV失败: {e}")
    
    def write_csv(
        self,
        path: Union[str, Path],
        data: List[Union[Dict, List]],
        headers: Optional[List[str]] = None,
        delimiter: str = ",",
    ) -> SkillResult:
        try:
            import csv
            import io
            
            buffer = io.StringIO()
            writer = csv.writer(buffer, delimiter=delimiter)
            
            if data:
                if isinstance(data[0], dict):
                    if headers:
                        writer.writerow(headers)
                    else:
                        headers = list(data[0].keys())
                        writer.writerow(headers)
                    
                    for row in data:
                        writer.writerow([row.get(h, "") for h in headers])
                else:
                    for row in data:
                        writer.writerow(row)
            
            result = self.fs.write_file(path, buffer.getvalue())
            
            if result.success:
                return SkillResult.ok(
                    message="写入CSV成功",
                    data={"path": str(path), "rows": len(data)}
                )
            return SkillResult.fail(result.message)
        except Exception as e:
            return SkillResult.fail(f"写入CSV失败: {e}")
    
    def copy(
        self,
        src: Union[str, Path],
        dst: Union[str, Path],
    ) -> SkillResult:
        result = self.fs.copy_file(src, dst)
        
        if result.success:
            return SkillResult.ok(
                message="复制成功",
                data={"src": str(src), "dst": str(dst)}
            )
        return SkillResult.fail(result.message)
    
    def move(
        self,
        src: Union[str, Path],
        dst: Union[str, Path],
    ) -> SkillResult:
        result = self.fs.move_file(src, dst)
        
        if result.success:
            return SkillResult.ok(
                message="移动成功",
                data={"src": str(src), "dst": str(dst)}
            )
        return SkillResult.fail(result.message)
    
    def delete(
        self,
        path: Union[str, Path],
    ) -> SkillResult:
        result = self.fs.delete_file(path)
        
        if result.success:
            return SkillResult.ok(message="删除成功", data={"path": str(path)})
        return SkillResult.fail(result.message)
    
    def exists(
        self,
        path: Union[str, Path],
    ) -> SkillResult:
        result = self.fs.exists(path)
        
        return SkillResult.ok(
            message="检查存在",
            data={
                "path": str(path),
                "exists": result.data["exists"],
                "is_file": result.data["is_file"],
                "is_dir": result.data["is_dir"]
            }
        )
    
    def list_dir(
        self,
        path: Union[str, Path] = ".",
        pattern: Optional[str] = None,
        recursive: bool = False,
    ) -> SkillResult:
        result = self.fs.list_dir(path, pattern, recursive)
        
        if result.success:
            return SkillResult.ok(
                message="列出目录成功",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def create_dir(
        self,
        path: Union[str, Path],
    ) -> SkillResult:
        result = self.fs.create_dir(path)
        
        if result.success:
            return SkillResult.ok(message="创建目录成功", data={"path": str(path)})
        return SkillResult.fail(result.message)
    
    def search(
        self,
        path: Union[str, Path],
        pattern: str,
        recursive: bool = True,
    ) -> SkillResult:
        result = self.fs.search_files(path, pattern, recursive)
        
        if result.success:
            return SkillResult.ok(
                message="搜索完成",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def search_content(
        self,
        path: Union[str, Path],
        text: str,
        file_pattern: str = "*",
        recursive: bool = True,
    ) -> SkillResult:
        result = self.fs.search_content(path, text, file_pattern=file_pattern, recursive=recursive)
        
        if result.success:
            return SkillResult.ok(
                message="搜索内容完成",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def get_info(
        self,
        path: Union[str, Path],
    ) -> SkillResult:
        result = self.fs.get_file_info(path)
        
        if result.success:
            return SkillResult.ok(
                message="获取文件信息成功",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def append(
        self,
        path: Union[str, Path],
        content: str,
        encoding: str = "utf-8",
    ) -> SkillResult:
        return self.write(path, content, encoding=encoding, append=True)
    
    def read_lines(
        self,
        path: Union[str, Path],
        start: int = 0,
        count: Optional[int] = None,
    ) -> SkillResult:
        result = self.fs.read_lines(path, start=start, count=count)
        
        if result.success:
            return SkillResult.ok(
                message="读取行成功",
                data=result.data
            )
        return SkillResult.fail(result.message)
    
    def write_lines(
        self,
        path: Union[str, Path],
        lines: List[str],
        append: bool = False,
    ) -> SkillResult:
        result = self.fs.write_lines(path, lines, append=append)
        
        if result.success:
            return SkillResult.ok(
                message="写入行成功",
                data={"path": str(path), "lines": len(lines)}
            )
        return SkillResult.fail(result.message)
    
    def backup(
        self,
        path: Union[str, Path],
        backup_dir: Optional[Union[str, Path]] = None,
        suffix: str = ".bak",
    ) -> SkillResult:
        try:
            src_path = Path(path)
            
            if not src_path.exists():
                return SkillResult.fail(f"文件不存在: {path}")
            
            if backup_dir:
                backup_path = Path(backup_dir)
                backup_path.mkdir(parents=True, exist_ok=True)
                dst_path = backup_path / f"{src_path.name}{suffix}"
            else:
                dst_path = src_path.parent / f"{src_path.name}{suffix}"
            
            result = self.fs.copy_file(src_path, dst_path)
            
            if result.success:
                return SkillResult.ok(
                    message="备份成功",
                    data={"src": str(src_path), "backup": str(dst_path)}
                )
            return SkillResult.fail(result.message)
        except Exception as e:
            return SkillResult.fail(f"备份失败: {e}")
    
    def merge_files(
        self,
        files: List[Union[str, Path]],
        output: Union[str, Path],
        separator: str = "\n",
    ) -> SkillResult:
        try:
            contents = []
            
            for file_path in files:
                result = self.fs.read_file(file_path)
                if not result.success:
                    return SkillResult.fail(f"读取文件失败: {file_path}")
                contents.append(result.data["content"])
            
            merged_content = separator.join(contents)
            result = self.fs.write_file(output, merged_content)
            
            if result.success:
                return SkillResult.ok(
                    message="合并文件成功",
                    data={"output": str(output), "files": len(files)}
                )
            return SkillResult.fail(result.message)
        except Exception as e:
            return SkillResult.fail(f"合并文件失败: {e}")
    
    def split_file(
        self,
        path: Union[str, Path],
        lines_per_file: int,
        output_dir: Optional[Union[str, Path]] = None,
        prefix: str = "part_",
    ) -> SkillResult:
        try:
            result = self.fs.read_lines(path)
            if not result.success:
                return SkillResult.fail(result.message)
            
            lines = result.data["lines"]
            total_lines = len(lines)
            
            if output_dir:
                out_dir = Path(output_dir)
                out_dir.mkdir(parents=True, exist_ok=True)
            else:
                out_dir = Path(path).parent
            
            created_files = []
            
            for i in range(0, total_lines, lines_per_file):
                chunk = lines[i:i + lines_per_file]
                part_num = i // lines_per_file + 1
                part_path = out_dir / f"{prefix}{part_num:04d}.txt"
                
                result = self.fs.write_lines(part_path, chunk)
                if result.success:
                    created_files.append(str(part_path))
            
            return SkillResult.ok(
                message="分割文件成功",
                data={
                    "original": str(path),
                    "parts": created_files,
                    "count": len(created_files)
                }
            )
        except Exception as e:
            return SkillResult.fail(f"分割文件失败: {e}")
