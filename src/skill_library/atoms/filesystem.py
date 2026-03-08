"""
文件系统控制器 - L2原子动作层
实现文件读写、目录操作等原子操作
"""

import os
import shutil
from pathlib import Path
from typing import Optional, Union, List

from skill_library.utils.types import (
    ActionResult,
)
from skill_library.utils.config import get_config
from skill_library.utils.logger import get_logger

logger = get_logger(__name__)


class FileSystemController:
    """
    文件系统控制器
    提供文件读写、目录操作等原子操作
    """
    
    def __init__(self, base_dir: Optional[Union[str, Path]] = None):
        self.config = get_config()
        self.base_dir = Path(base_dir) if base_dir else self.config.project_root
    
    def _resolve_path(self, path: Union[str, Path]) -> Path:
        p = Path(path)
        if p.is_absolute():
            return p
        return self.base_dir / p
    
    def read_file(
        self,
        path: Union[str, Path],
        encoding: str = "utf-8",
        binary: bool = False,
    ) -> ActionResult:
        try:
            file_path = self._resolve_path(path)
            
            if not file_path.exists():
                return ActionResult.fail(f"文件不存在: {file_path}")
            
            if binary:
                with open(file_path, "rb") as f:
                    content = f.read()
            else:
                with open(file_path, "r", encoding=encoding) as f:
                    content = f.read()
            
            logger.debug(f"读取文件: {file_path}")
            return ActionResult.ok(
                message=f"读取文件成功",
                data={"path": str(file_path), "content": content}
            )
        except Exception as e:
            logger.error(f"读取文件失败: {e}")
            return ActionResult.fail(f"读取文件失败: {e}", error=e)
    
    def write_file(
        self,
        path: Union[str, Path],
        content: Union[str, bytes],
        encoding: str = "utf-8",
        binary: bool = False,
        append: bool = False,
    ) -> ActionResult:
        try:
            file_path = self._resolve_path(path)
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            mode = "ab" if binary else ("a" if append else "w")
            if binary:
                with open(file_path, mode) as f:
                    f.write(content)
            else:
                with open(file_path, mode, encoding=encoding) as f:
                    f.write(content)
            
            logger.debug(f"写入文件: {file_path}")
            return ActionResult.ok(
                message=f"写入文件成功",
                data={"path": str(file_path)}
            )
        except Exception as e:
            logger.error(f"写入文件失败: {e}")
            return ActionResult.fail(f"写入文件失败: {e}", error=e)
    
    def read_lines(
        self,
        path: Union[str, Path],
        encoding: str = "utf-8",
        start: int = 0,
        count: Optional[int] = None,
    ) -> ActionResult:
        try:
            file_path = self._resolve_path(path)
            
            if not file_path.exists():
                return ActionResult.fail(f"文件不存在: {file_path}")
            
            with open(file_path, "r", encoding=encoding) as f:
                lines = f.readlines()
            
            if count is None:
                selected_lines = lines[start:]
            else:
                selected_lines = lines[start:start + count]
            
            logger.debug(f"读取文件行: {file_path}, 行 {start}-{start + len(selected_lines)}")
            return ActionResult.ok(
                message=f"读取文件行成功",
                data={
                    "path": str(file_path),
                    "lines": selected_lines,
                    "total_lines": len(lines),
                    "start": start,
                    "count": len(selected_lines)
                }
            )
        except Exception as e:
            logger.error(f"读取文件行失败: {e}")
            return ActionResult.fail(f"读取文件行失败: {e}", error=e)
    
    def write_lines(
        self,
        path: Union[str, Path],
        lines: List[str],
        encoding: str = "utf-8",
        append: bool = False,
    ) -> ActionResult:
        try:
            file_path = self._resolve_path(path)
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            mode = "a" if append else "w"
            with open(file_path, mode, encoding=encoding) as f:
                for line in lines:
                    f.write(line if line.endswith("\n") else line + "\n")
            
            logger.debug(f"写入文件行: {file_path}")
            return ActionResult.ok(
                message=f"写入文件行成功",
                data={"path": str(file_path), "line_count": len(lines)}
            )
        except Exception as e:
            logger.error(f"写入文件行失败: {e}")
            return ActionResult.fail(f"写入文件行失败: {e}", error=e)
    
    def delete_file(self, path: Union[str, Path]) -> ActionResult:
        try:
            file_path = self._resolve_path(path)
            
            if not file_path.exists():
                return ActionResult.fail(f"文件不存在: {file_path}")
            
            if file_path.is_file():
                file_path.unlink()
            elif file_path.is_dir():
                shutil.rmtree(file_path)
            
            logger.debug(f"删除: {file_path}")
            return ActionResult.ok(message=f"删除成功", data={"path": str(file_path)})
        except Exception as e:
            logger.error(f"删除失败: {e}")
            return ActionResult.fail(f"删除失败: {e}", error=e)
    
    def copy_file(
        self,
        src: Union[str, Path],
        dst: Union[str, Path],
    ) -> ActionResult:
        try:
            src_path = self._resolve_path(src)
            dst_path = self._resolve_path(dst)
            
            if not src_path.exists():
                return ActionResult.fail(f"源文件不存在: {src_path}")
            
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_path, dst_path)
            
            logger.debug(f"复制文件: {src_path} -> {dst_path}")
            return ActionResult.ok(
                message=f"复制文件成功",
                data={"src": str(src_path), "dst": str(dst_path)}
            )
        except Exception as e:
            logger.error(f"复制文件失败: {e}")
            return ActionResult.fail(f"复制文件失败: {e}", error=e)
    
    def move_file(
        self,
        src: Union[str, Path],
        dst: Union[str, Path],
    ) -> ActionResult:
        try:
            src_path = self._resolve_path(src)
            dst_path = self._resolve_path(dst)
            
            if not src_path.exists():
                return ActionResult.fail(f"源文件不存在: {src_path}")
            
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src_path), str(dst_path))
            
            logger.debug(f"移动文件: {src_path} -> {dst_path}")
            return ActionResult.ok(
                message=f"移动文件成功",
                data={"src": str(src_path), "dst": str(dst_path)}
            )
        except Exception as e:
            logger.error(f"移动文件失败: {e}")
            return ActionResult.fail(f"移动文件失败: {e}", error=e)
    
    def rename_file(
        self,
        path: Union[str, Path],
        new_name: str,
    ) -> ActionResult:
        try:
            old_path = self._resolve_path(path)
            
            if not old_path.exists():
                return ActionResult.fail(f"文件不存在: {old_path}")
            
            new_path = old_path.parent / new_name
            old_path.rename(new_path)
            
            logger.debug(f"重命名: {old_path} -> {new_path}")
            return ActionResult.ok(
                message=f"重命名成功",
                data={"old_path": str(old_path), "new_path": str(new_path)}
            )
        except Exception as e:
            logger.error(f"重命名失败: {e}")
            return ActionResult.fail(f"重命名失败: {e}", error=e)
    
    def exists(self, path: Union[str, Path]) -> ActionResult:
        try:
            file_path = self._resolve_path(path)
            exists = file_path.exists()
            
            return ActionResult.ok(
                message=f"检查文件存在",
                data={
                    "path": str(file_path),
                    "exists": exists,
                    "is_file": file_path.is_file() if exists else False,
                    "is_dir": file_path.is_dir() if exists else False
                }
            )
        except Exception as e:
            logger.error(f"检查文件存在失败: {e}")
            return ActionResult.fail(f"检查文件存在失败: {e}", error=e)
    
    def create_dir(
        self,
        path: Union[str, Path],
        parents: bool = True,
    ) -> ActionResult:
        try:
            dir_path = self._resolve_path(path)
            
            if parents:
                dir_path.mkdir(parents=True, exist_ok=True)
            else:
                dir_path.mkdir(exist_ok=True)
            
            logger.debug(f"创建目录: {dir_path}")
            return ActionResult.ok(
                message=f"创建目录成功",
                data={"path": str(dir_path)}
            )
        except Exception as e:
            logger.error(f"创建目录失败: {e}")
            return ActionResult.fail(f"创建目录失败: {e}", error=e)
    
    def list_dir(
        self,
        path: Union[str, Path] = ".",
        pattern: Optional[str] = None,
        recursive: bool = False,
    ) -> ActionResult:
        try:
            dir_path = self._resolve_path(path)
            
            if not dir_path.exists():
                return ActionResult.fail(f"目录不存在: {dir_path}")
            
            if not dir_path.is_dir():
                return ActionResult.fail(f"不是目录: {dir_path}")
            
            if recursive:
                if pattern:
                    items = list(dir_path.rglob(pattern))
                else:
                    items = list(dir_path.rglob("*"))
            else:
                if pattern:
                    items = list(dir_path.glob(pattern))
                else:
                    items = list(dir_path.iterdir())
            
            files = []
            dirs = []
            
            for item in items:
                if item.is_file():
                    files.append({
                        "name": item.name,
                        "path": str(item),
                        "size": item.stat().st_size,
                    })
                elif item.is_dir():
                    dirs.append({
                        "name": item.name,
                        "path": str(item),
                    })
            
            logger.debug(f"列出目录: {dir_path}, {len(files)} 文件, {len(dirs)} 目录")
            return ActionResult.ok(
                message=f"列出目录成功",
                data={
                    "path": str(dir_path),
                    "files": files,
                    "dirs": dirs,
                    "file_count": len(files),
                    "dir_count": len(dirs)
                }
            )
        except Exception as e:
            logger.error(f"列出目录失败: {e}")
            return ActionResult.fail(f"列出目录失败: {e}", error=e)
    
    def get_file_info(self, path: Union[str, Path]) -> ActionResult:
        try:
            file_path = self._resolve_path(path)
            
            if not file_path.exists():
                return ActionResult.fail(f"文件不存在: {file_path}")
            
            stat = file_path.stat()
            
            info = {
                "path": str(file_path),
                "name": file_path.name,
                "stem": file_path.stem,
                "extension": file_path.suffix,
                "size": stat.st_size,
                "created": stat.st_ctime,
                "modified": stat.st_mtime,
                "accessed": stat.st_atime,
                "is_file": file_path.is_file(),
                "is_dir": file_path.is_dir(),
            }
            
            logger.debug(f"获取文件信息: {file_path}")
            return ActionResult.ok(
                message=f"获取文件信息成功",
                data=info
            )
        except Exception as e:
            logger.error(f"获取文件信息失败: {e}")
            return ActionResult.fail(f"获取文件信息失败: {e}", error=e)
    
    def search_files(
        self,
        path: Union[str, Path],
        pattern: str,
        recursive: bool = True,
    ) -> ActionResult:
        try:
            search_path = self._resolve_path(path)
            
            if not search_path.exists():
                return ActionResult.fail(f"路径不存在: {search_path}")
            
            if recursive:
                matches = list(search_path.rglob(pattern))
            else:
                matches = list(search_path.glob(pattern))
            
            results = []
            for match in matches:
                if match.is_file():
                    results.append({
                        "name": match.name,
                        "path": str(match),
                        "size": match.stat().st_size,
                    })
            
            logger.debug(f"搜索文件: {pattern} in {search_path}, 找到 {len(results)} 个")
            return ActionResult.ok(
                message=f"搜索完成",
                data={
                    "pattern": pattern,
                    "path": str(search_path),
                    "results": results,
                    "count": len(results)
                }
            )
        except Exception as e:
            logger.error(f"搜索文件失败: {e}")
            return ActionResult.fail(f"搜索文件失败: {e}", error=e)
    
    def search_content(
        self,
        path: Union[str, Path],
        text: str,
        encoding: str = "utf-8",
        file_pattern: str = "*",
        recursive: bool = True,
    ) -> ActionResult:
        try:
            search_path = self._resolve_path(path)
            
            if not search_path.exists():
                return ActionResult.fail(f"路径不存在: {search_path}")
            
            if recursive:
                files = list(search_path.rglob(file_pattern))
            else:
                files = list(search_path.glob(file_pattern))
            
            results = []
            
            for file_path in files:
                if not file_path.is_file():
                    continue
                
                try:
                    with open(file_path, "r", encoding=encoding) as f:
                        for line_num, line in enumerate(f, 1):
                            if text in line:
                                results.append({
                                    "file": str(file_path),
                                    "line": line_num,
                                    "content": line.strip()
                                })
                except (UnicodeDecodeError, PermissionError):
                    continue
            
            logger.debug(f"搜索内容: '{text}' in {search_path}, 找到 {len(results)} 处")
            return ActionResult.ok(
                message=f"搜索内容完成",
                data={
                    "text": text,
                    "path": str(search_path),
                    "results": results,
                    "count": len(results)
                }
            )
        except Exception as e:
            logger.error(f"搜索内容失败: {e}")
            return ActionResult.fail(f"搜索内容失败: {e}", error=e)
    
    def get_temp_path(self, suffix: str = "", prefix: str = "temp_") -> ActionResult:
        try:
            import tempfile
            temp_dir = self.config.temp_dir
            temp_dir.mkdir(parents=True, exist_ok=True)
            
            import uuid
            filename = f"{prefix}{uuid.uuid4().hex}{suffix}"
            temp_path = temp_dir / filename
            
            return ActionResult.ok(
                message="获取临时路径",
                data={"path": str(temp_path)}
            )
        except Exception as e:
            logger.error(f"获取临时路径失败: {e}")
            return ActionResult.fail(f"获取临时路径失败: {e}", error=e)
    
    def copy_to_clipboard(self, path: Union[str, Path]) -> ActionResult:
        try:
            import pyperclip
            
            file_path = self._resolve_path(path)
            
            if not file_path.exists():
                return ActionResult.fail(f"文件不存在: {file_path}")
            
            result = self.read_file(file_path)
            if result.success:
                pyperclip.copy(result.data["content"])
                return ActionResult.ok(
                    message="文件内容已复制到剪贴板",
                    data={"path": str(file_path)}
                )
            return result
        except Exception as e:
            logger.error(f"复制到剪贴板失败: {e}")
            return ActionResult.fail(f"复制到剪贴板失败: {e}", error=e)
