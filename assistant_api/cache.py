"""
Модуль кеширования для RAG ассистента.
Использует SQLite для хранения пар вопрос-ответ с временными метками.
"""

import sqlite3
import hashlib
import json
from datetime import datetime
from typing import Optional, Dict, Any, Union
from pathlib import Path
import os

from paths import ensure_db_dirs
import config


class RAGCache:
    """Кеш для хранения результатов RAG запросов."""
    
    def __init__(self, db_path: Union[str, Path, None] = None):
        """
        Инициализация кеша.
        
        Args:
            db_path: путь к файлу базы данных SQLite
        """
        ensure_db_dirs()
        self.db_path = str(db_path or config.CACHE_DB_PATH)
        self._init_db()
    
    def _init_db(self):
        """Создание таблицы кеша, если она не существует."""
        from schema_f8 import migrate
        from contextlib import closing
        with closing(sqlite3.connect(self.db_path)) as conn:
            migrate(conn, ['\n            CREATE TABLE IF NOT EXISTS cache (\n                query_hash TEXT PRIMARY KEY,\n                query TEXT NOT NULL,\n                answer TEXT NOT NULL,\n                context TEXT,\n                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP\n            )\n        '], ())
    
    def _get_query_hash(
        self,
        query: str,
        mode: str | None = None,
        kb_version: str | None = None,
    ) -> str:
        """Создаёт ключ кэша с учётом режима и версии базы знаний."""
        normalized_query = " ".join(query.lower().strip().split())

        if mode is None and kb_version is None:
            # Совместимость со старым кэшем
            cache_key = normalized_query
        else:
            if not mode or not kb_version:
                raise ValueError("mode и kb_version должны передаваться вместе")

            cache_key = f"{mode}:{kb_version}:{normalized_query}"

        return hashlib.sha256(cache_key.encode("utf-8")).hexdigest()
    
    def get(
        self,
        query: str,
        mode: str | None = None,
        kb_version: str | None = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Получение ответа из кеша.
        
        Args:
            query: текст запроса
            
        Returns:
            Словарь с ответом и метаданными, или None если не найдено
        """
        query_hash = self._get_query_hash(query, mode, kb_version)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT query, answer, context, created_at
            FROM cache
            WHERE query_hash = ?
        """, (query_hash,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                "query": result[0],
                "answer": result[1],
                "context": json.loads(result[2]) if result[2] else None,
                "created_at": result[3],
                "from_cache": True
            }
        
        return None
    
    def set(
        self,
        query: str,
        answer: str,
        context: list = None,
        mode: str | None = None,
        kb_version: str | None = None,
    ):
        """
        Сохранение ответа в кеш.
        
        Args:
            query: текст запроса
            answer: текст ответа
            context: список документов, использованных как контекст
        """
        query_hash = self._get_query_hash(query, mode, kb_version)
        context_json = json.dumps(context) if context else None
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Используем INSERT OR REPLACE для обновления существующих записей
        cursor.execute("""
            INSERT OR REPLACE INTO cache (query_hash, query, answer, context, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (query_hash, query, answer, context_json, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
    
    def clear(self):
        """Очистка всего кеша."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM cache")
        
        conn.commit()
        conn.close()
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Получение статистики кеша.
        
        Returns:
            Словарь со статистикой
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM cache")
        count = cursor.fetchone()[0]
        
        cursor.execute("SELECT MIN(created_at), MAX(created_at) FROM cache")
        dates = cursor.fetchone()
        
        conn.close()
        
        return {
            "total_entries": count,
            "oldest_entry": dates[0] if dates[0] else None,
            "newest_entry": dates[1] if dates[1] else None,
            "db_size_mb": os.path.getsize(self.db_path) / (1024 * 1024) if os.path.exists(self.db_path) else 0
        }


if __name__ == "__main__":
    # Тестирование кеша
    cache = RAGCache("test_cache.db")
    
    # Сохранение
    cache.set(
        query="Что такое машинное обучение?",
        answer="Машинное обучение - это раздел искусственного интеллекта...",
        context=["doc1", "doc2"]
    )
    
    # Получение
    result = cache.get("Что такое машинное обучение?")
    print("Результат из кеша:", result)
    
    # Статистика
    stats = cache.get_stats()
    print("Статистика кеша:", stats)
    
    # Очистка тестовой БД
    import os
    if os.path.exists("test_cache.db"):
        os.remove("test_cache.db")

