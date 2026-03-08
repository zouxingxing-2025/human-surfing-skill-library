"""
记忆模块 - 核心组件
提供短期记忆和长期记忆功能
"""

import json
import sqlite3
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional, Any, Dict, List
from datetime import datetime

from skill_library.utils.config import get_config
from skill_library.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class MemoryItem:
    id: Optional[int] = None
    key: str = ""
    value: Any = None
    memory_type: str = "short_term"
    tags: List[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    access_count: int = 0
    importance: float = 0.5
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "key": self.key,
            "value": self.value,
            "memory_type": self.memory_type,
            "tags": self.tags,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "access_count": self.access_count,
            "importance": self.importance,
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "MemoryItem":
        return cls(
            id=data.get("id"),
            key=data.get("key", ""),
            value=data.get("value"),
            memory_type=data.get("memory_type", "short_term"),
            tags=data.get("tags", []),
            created_at=data.get("created_at", time.time()),
            updated_at=data.get("updated_at", time.time()),
            access_count=data.get("access_count", 0),
            importance=data.get("importance", 0.5),
        )


class ShortTermMemory:
    """
    短期记忆
    存储在内存中，用于当前对话和任务状态
    """
    
    def __init__(self, max_items: int = 100):
        self.max_items = max_items
        self._items: Dict[str, MemoryItem] = {}
        self._conversation_history: List[Dict] = []
        self._task_stack: List[Dict] = []
        self._variables: Dict[str, Any] = {}
    
    def set(self, key: str, value: Any, tags: Optional[List[str]] = None) -> None:
        if len(self._items) >= self.max_items and key not in self._items:
            oldest_key = min(self._items.keys(), key=lambda k: self._items[k].updated_at)
            del self._items[oldest_key]
        
        if key in self._items:
            self._items[key].value = value
            self._items[key].updated_at = time.time()
            self._items[key].access_count += 1
        else:
            self._items[key] = MemoryItem(
                key=key,
                value=value,
                memory_type="short_term",
                tags=tags or [],
            )
    
    def get(self, key: str, default: Any = None) -> Any:
        if key in self._items:
            self._items[key].access_count += 1
            self._items[key].updated_at = time.time()
            return self._items[key].value
        return default
    
    def delete(self, key: str) -> bool:
        if key in self._items:
            del self._items[key]
            return True
        return False
    
    def exists(self, key: str) -> bool:
        return key in self._items
    
    def clear(self) -> None:
        self._items.clear()
        self._conversation_history.clear()
        self._task_stack.clear()
        self._variables.clear()
    
    def add_message(self, role: str, content: str, metadata: Optional[Dict] = None) -> None:
        message = {
            "role": role,
            "content": content,
            "timestamp": time.time(),
            "metadata": metadata or {},
        }
        self._conversation_history.append(message)
    
    def get_conversation_history(self, limit: Optional[int] = None) -> List[Dict]:
        if limit:
            return self._conversation_history[-limit:]
        return self._conversation_history.copy()
    
    def clear_conversation(self) -> None:
        self._conversation_history.clear()
    
    def push_task(self, task: Dict) -> None:
        self._task_stack.append(task)
    
    def pop_task(self) -> Optional[Dict]:
        if self._task_stack:
            return self._task_stack.pop()
        return None
    
    def current_task(self) -> Optional[Dict]:
        if self._task_stack:
            return self._task_stack[-1]
        return None
    
    def set_variable(self, key: str, value: Any) -> None:
        self._variables[key] = value
    
    def get_variable(self, key: str, default: Any = None) -> Any:
        return self._variables.get(key, default)
    
    def get_all_variables(self) -> Dict[str, Any]:
        return self._variables.copy()
    
    def get_all_keys(self) -> List[str]:
        return list(self._items.keys())
    
    def get_items_by_tag(self, tag: str) -> List[MemoryItem]:
        return [item for item in self._items.values() if tag in item.tags]


class LongTermMemory:
    """
    长期记忆
    使用SQLite存储，支持向量检索
    """
    
    def __init__(self, db_path: Optional[str] = None):
        self.config = get_config()
        self.db_path = db_path or self.config.memory_db_path
        self._init_db()
        self._vector_store = None
    
    def _init_db(self) -> None:
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE,
                value TEXT,
                memory_type TEXT DEFAULT 'long_term',
                tags TEXT DEFAULT '[]',
                created_at REAL,
                updated_at REAL,
                access_count INTEGER DEFAULT 0,
                importance REAL DEFAULT 0.5
            )
        """)
        
        self.conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_key ON memories(key)
        """)
        
        self.conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_memory_type ON memories(memory_type)
        """)
        
        self.conn.commit()
    
    def _init_vector_store(self):
        if self._vector_store is None:
            try:
                import chromadb
                client = chromadb.PersistentClient(path=self.config.vector_db_path)
                self._vector_store = client.get_or_create_collection("memories")
            except Exception as e:
                logger.warning(f"向量数据库初始化失败: {e}")
        return self._vector_store
    
    def save(self, key: str, value: Any, tags: Optional[List[str]] = None, importance: float = 0.5) -> bool:
        try:
            now = time.time()
            value_str = json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value
            tags_str = json.dumps(tags or [], ensure_ascii=False)
            
            cursor = self.conn.execute(
                """
                INSERT INTO memories (key, value, memory_type, tags, created_at, updated_at, importance)
                VALUES (?, ?, 'long_term', ?, ?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET
                    value = excluded.value,
                    tags = excluded.tags,
                    updated_at = excluded.updated_at,
                    importance = excluded.importance,
                    access_count = access_count + 1
                """,
                (key, value_str, tags_str, now, now, importance)
            )
            
            self.conn.commit()
            
            if self._vector_store and isinstance(value, str):
                try:
                    self._vector_store.upsert(
                        ids=[key],
                        documents=[value],
                        metadatas=[{"tags": tags_str, "importance": importance}]
                    )
                except Exception as e:
                    logger.debug(f"向量存储失败: {e}")
            
            logger.debug(f"长期记忆保存: {key}")
            return True
        except Exception as e:
            logger.error(f"保存长期记忆失败: {e}")
            return False
    
    def load(self, key: str, default: Any = None) -> Any:
        try:
            cursor = self.conn.execute(
                """
                UPDATE memories SET access_count = access_count + 1, updated_at = ?
                WHERE key = ?
                RETURNING value
                """,
                (time.time(), key)
            )
            
            row = cursor.fetchone()
            if row:
                self.conn.commit()
                value_str = row["value"]
                try:
                    return json.loads(value_str)
                except json.JSONDecodeError:
                    return value_str
            
            return default
        except Exception as e:
            logger.error(f"加载长期记忆失败: {e}")
            return default
    
    def delete(self, key: str) -> bool:
        try:
            self.conn.execute("DELETE FROM memories WHERE key = ?", (key,))
            self.conn.commit()
            
            if self._vector_store:
                try:
                    self._vector_store.delete(ids=[key])
                except Exception:
                    pass
            
            return True
        except Exception as e:
            logger.error(f"删除长期记忆失败: {e}")
            return False
    
    def exists(self, key: str) -> bool:
        cursor = self.conn.execute("SELECT 1 FROM memories WHERE key = ?", (key,))
        return cursor.fetchone() is not None
    
    def search_by_tags(self, tags: List[str]) -> List[MemoryItem]:
        try:
            results = []
            cursor = self.conn.execute("SELECT * FROM memories")
            
            for row in cursor.fetchall():
                item_tags = json.loads(row["tags"])
                if any(tag in item_tags for tag in tags):
                    results.append(MemoryItem.from_dict(dict(row)))
            
            return results
        except Exception as e:
            logger.error(f"按标签搜索失败: {e}")
            return []
    
    def search_by_text(self, query: str, limit: int = 10) -> List[MemoryItem]:
        try:
            cursor = self.conn.execute(
                """
                SELECT * FROM memories
                WHERE value LIKE ?
                ORDER BY importance DESC, updated_at DESC
                LIMIT ?
                """,
                (f"%{query}%", limit)
            )
            
            return [MemoryItem.from_dict(dict(row)) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"文本搜索失败: {e}")
            return []
    
    def search_similar(self, query: str, n_results: int = 5) -> List[MemoryItem]:
        vector_store = self._init_vector_store()
        if vector_store is None:
            return self.search_by_text(query, n_results)
        
        try:
            results = vector_store.query(
                query_texts=[query],
                n_results=n_results
            )
            
            memory_items = []
            if results["ids"] and results["ids"][0]:
                for key in results["ids"][0]:
                    item = self.load(key)
                    if item is not None:
                        memory_items.append(MemoryItem(key=key, value=item))
            
            return memory_items
        except Exception as e:
            logger.error(f"相似性搜索失败: {e}")
            return self.search_by_text(query, n_results)
    
    def get_all_keys(self) -> List[str]:
        cursor = self.conn.execute("SELECT key FROM memories")
        return [row["key"] for row in cursor.fetchall()]
    
    def get_recent(self, limit: int = 10) -> List[MemoryItem]:
        cursor = self.conn.execute(
            """
            SELECT * FROM memories
            ORDER BY updated_at DESC
            LIMIT ?
            """,
            (limit,)
        )
        return [MemoryItem.from_dict(dict(row)) for row in cursor.fetchall()]
    
    def get_important(self, limit: int = 10) -> List[MemoryItem]:
        cursor = self.conn.execute(
            """
            SELECT * FROM memories
            ORDER BY importance DESC, access_count DESC
            LIMIT ?
            """,
            (limit,)
        )
        return [MemoryItem.from_dict(dict(row)) for row in cursor.fetchall()]
    
    def clear(self) -> None:
        self.conn.execute("DELETE FROM memories")
        self.conn.commit()
        
        if self._vector_store:
            try:
                self._vector_store.delete()
            except Exception:
                pass
    
    def close(self) -> None:
        self.conn.close()


class Memory:
    """
    记忆模块
    整合短期记忆和长期记忆
    """
    
    def __init__(
        self,
        db_path: Optional[str] = None,
        short_term_max: int = 100,
    ):
        self.short_term = ShortTermMemory(max_items=short_term_max)
        self.long_term = LongTermMemory(db_path=db_path)
        self.config = get_config()
    
    def remember(
        self,
        key: str,
        value: Any,
        long_term: bool = False,
        tags: Optional[List[str]] = None,
        importance: float = 0.5,
    ) -> bool:
        self.short_term.set(key, value, tags)
        
        if long_term:
            return self.long_term.save(key, value, tags, importance)
        
        return True
    
    def recall(
        self,
        key: str,
        default: Any = None,
        check_long_term: bool = True,
    ) -> Any:
        value = self.short_term.get(key, default=None)
        
        if value is not None:
            return value
        
        if check_long_term:
            value = self.long_term.load(key, default=None)
            if value is not None:
                self.short_term.set(key, value)
                return value
        
        return default
    
    def forget(self, key: str, long_term: bool = True) -> bool:
        self.short_term.delete(key)
        
        if long_term:
            return self.long_term.delete(key)
        
        return True
    
    def exists(self, key: str, check_long_term: bool = True) -> bool:
        if self.short_term.exists(key):
            return True
        
        if check_long_term:
            return self.long_term.exists(key)
        
        return False
    
    def add_message(self, role: str, content: str, metadata: Optional[Dict] = None) -> None:
        self.short_term.add_message(role, content, metadata)
    
    def get_conversation(self, limit: Optional[int] = None) -> List[Dict]:
        return self.short_term.get_conversation_history(limit)
    
    def clear_conversation(self) -> None:
        self.short_term.clear_conversation()
    
    def search(self, query: str, limit: int = 10) -> List[MemoryItem]:
        return self.long_term.search_by_text(query, limit)
    
    def search_similar(self, query: str, limit: int = 5) -> List[MemoryItem]:
        return self.long_term.search_similar(query, limit)
    
    def search_by_tags(self, tags: List[str]) -> List[MemoryItem]:
        return self.long_term.search_by_tags(tags)
    
    def get_user_preference(self, key: str, default: Any = None) -> Any:
        full_key = f"user_pref:{key}"
        return self.recall(full_key, default, check_long_term=True)
    
    def set_user_preference(self, key: str, value: Any) -> bool:
        full_key = f"user_pref:{key}"
        return self.remember(full_key, value, long_term=True, tags=["preference"])
    
    def get_task_history(self, limit: int = 10) -> List[Dict]:
        return self.short_term.get_items_by_tag("task_history")
    
    def add_task_history(self, task: Dict) -> None:
        key = f"task:{time.time()}"
        self.remember(key, task, long_term=True, tags=["task_history"])
    
    def get_recent_memories(self, limit: int = 10) -> List[MemoryItem]:
        return self.long_term.get_recent(limit)
    
    def get_important_memories(self, limit: int = 10) -> List[MemoryItem]:
        return self.long_term.get_important(limit)
    
    def clear_all(self) -> None:
        self.short_term.clear()
        self.long_term.clear()
    
    def close(self) -> None:
        self.long_term.close()
    
    def export_memories(self) -> Dict:
        return {
            "short_term": {
                key: item.to_dict() for key, item in self.short_term._items.items()
            },
            "conversation": self.short_term.get_conversation_history(),
            "variables": self.short_term.get_all_variables(),
        }
    
    def import_memories(self, data: Dict) -> None:
        for key, item_data in data.get("short_term", {}).items():
            item = MemoryItem.from_dict(item_data)
            self.short_term._items[key] = item
        
        for msg in data.get("conversation", []):
            self.short_term._conversation_history.append(msg)
        
        for key, value in data.get("variables", {}).items():
            self.short_term._variables[key] = value
