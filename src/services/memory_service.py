"""Memory storage service"""

import sqlite3
import json
from datetime import datetime
from typing import List, Optional
from src.core.models import Lesson, RunResult
from src.core.config import settings


class MemoryService:
    """Service for managing persistent memory storage"""
    
    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or settings.MEMORY_DB_PATH
        self.conn = sqlite3.connect(self.db_path)
        self._init_db()
    
    def _init_db(self):
        """Initialize database tables"""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS lessons (
                id TEXT PRIMARY KEY,
                task_type TEXT,
                content TEXT,
                created_at TEXT,
                score_delta REAL,
                times_applied INTEGER DEFAULT 0,
                active INTEGER DEFAULT 1
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS run_history (
                run_id TEXT PRIMARY KEY,
                task_type TEXT,
                final_score REAL,
                created_at TEXT,
                lessons_applied TEXT
            )
        """)
        
        self.conn.commit()
    
    def write_lesson(self, lesson: Lesson) -> None:
        """Write a lesson to memory"""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO lessons (id, task_type, content, created_at, score_delta, times_applied, active)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            lesson.id,
            lesson.task_type,
            lesson.content,
            lesson.created_at.isoformat(),
            lesson.score_delta,
            lesson.times_applied,
            1 if lesson.active else 0
        ))
        self.conn.commit()
    
    def get_lessons(self, task_type: str, limit: int = 5) -> List[Lesson]:
        """Get top lessons for a task type"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT id, task_type, content, created_at, score_delta, times_applied, active
            FROM lessons
            WHERE task_type = ? AND active = 1
            ORDER BY score_delta DESC
            LIMIT ?
        """, (task_type, limit))
        
        return [self._row_to_lesson(row) for row in cursor.fetchall()]
    
    def get_all_lessons(self, task_type: Optional[str] = None) -> List[Lesson]:
        """Get all active lessons, optionally filtered by task type"""
        cursor = self.conn.cursor()
        
        if task_type:
            cursor.execute("""
                SELECT id, task_type, content, created_at, score_delta, times_applied, active
                FROM lessons
                WHERE task_type = ? AND active = 1
                ORDER BY created_at DESC
            """, (task_type,))
        else:
            cursor.execute("""
                SELECT id, task_type, content, created_at, score_delta, times_applied, active
                FROM lessons
                WHERE active = 1
                ORDER BY created_at DESC
            """)
        
        return [self._row_to_lesson(row) for row in cursor.fetchall()]
    
    def deactivate_lesson(self, lesson_id: str) -> None:
        """Deactivate a lesson"""
        cursor = self.conn.cursor()
        cursor.execute("UPDATE lessons SET active = 0 WHERE id = ?", (lesson_id,))
        self.conn.commit()
    
    def clear_task_type(self, task_type: str) -> int:
        """Deactivate all lessons for a task type"""
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE lessons SET active = 0 WHERE task_type = ? AND active = 1",
            (task_type,)
        )
        self.conn.commit()
        return cursor.rowcount
    
    def write_run(self, run_result: RunResult, lessons_applied: List[str]) -> None:
        """Write run history"""
        import uuid
        cursor = self.conn.cursor()
        run_id = str(uuid.uuid4())
        task_type = self._extract_task_type(run_result.task_input.task)
        
        cursor.execute("""
            INSERT INTO run_history (run_id, task_type, final_score, created_at, lessons_applied)
            VALUES (?, ?, ?, ?, ?)
        """, (
            run_id,
            task_type,
            run_result.final_score,
            datetime.now().isoformat(),
            json.dumps(lessons_applied)
        ))
        self.conn.commit()
    
    def get_recent_scores(self, task_type: str, n: int = 10) -> List[float]:
        """Get recent scores for a task type"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT final_score
            FROM run_history
            WHERE task_type = ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (task_type, n))
        
        return [row[0] for row in cursor.fetchall()]
    
    def get_stats(self) -> dict:
        """Get memory statistics"""
        cursor = self.conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM lessons WHERE active = 1")
        total_lessons = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM run_history")
        total_runs = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT task_type, AVG(final_score) as avg_score, COUNT(*) as run_count
            FROM run_history
            GROUP BY task_type
            ORDER BY run_count DESC
        """)
        task_stats = [
            {"task_type": row[0], "avg_score": row[1], "run_count": row[2]}
            for row in cursor.fetchall()
        ]
        
        return {
            "total_lessons": total_lessons,
            "total_runs": total_runs,
            "task_stats": task_stats
        }
    
    def close(self):
        """Close database connection"""
        self.conn.close()
    
    @staticmethod
    def _row_to_lesson(row: tuple) -> Lesson:
        """Convert database row to Lesson object"""
        return Lesson(
            id=row[0],
            task_type=row[1],
            content=row[2],
            created_at=datetime.fromisoformat(row[3]),
            score_delta=row[4],
            times_applied=row[5],
            active=bool(row[6])
        )
    
    @staticmethod
    def _extract_task_type(task: str) -> str:
        """Extract task type from task string"""
        return "_".join(task.lower().split()[:3])
