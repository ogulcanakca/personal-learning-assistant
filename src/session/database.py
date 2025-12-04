"""
Database Session - SQLite tabanlı oturum yönetimi

OpenAI Agents SDK'nın SQLiteSession'ını genişleterek
öğrenme verilerini de saklar.
"""

import json
import os
import sqlite3
from datetime import datetime
from typing import Any
from contextlib import contextmanager

from agents import SQLiteSession

from src.session.models import (
    UserProfile,
    CurriculumProgress,
    QuizResult,
    FlashcardProgress,
    LearningMetrics,
)


class LearningSession:
    """
    Öğrenme asistanı için genişletilmiş session yöneticisi.
    
    OpenAI Agents SDK'nın SQLiteSession'ını sarmalar ve
    ek öğrenme verilerini yönetir.
    """
    
    def __init__(
        self,
        session_id: str,
        db_path: str = "data/learning_assistant.db",
        user_id: str | None = None,
    ):
        self.session_id = session_id
        self.db_path = db_path
        self.user_id = user_id or session_id
        
        # Veritabanı klasörünü oluştur
        os.makedirs(os.path.dirname(db_path) if os.path.dirname(db_path) else ".", exist_ok=True)
        
        # OpenAI Agents SDK session
        self.agent_session = SQLiteSession(session_id, db_path)
        
        # Tabloları oluştur
        self._init_tables()
    
    def _init_tables(self):
        """Veritabanı tablolarını oluşturur."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Kullanıcı profili
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_profiles (
                    user_id TEXT PRIMARY KEY,
                    name TEXT,
                    level TEXT DEFAULT 'beginner',
                    weekly_hours INTEGER DEFAULT 10,
                    learning_style TEXT DEFAULT 'mixed',
                    topics_of_interest TEXT,
                    created_at TEXT,
                    updated_at TEXT
                )
            """)
            
            # Müfredat ilerleme
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS curriculum_progress (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    curriculum_id TEXT,
                    user_id TEXT,
                    topic TEXT,
                    total_modules INTEGER DEFAULT 0,
                    completed_modules INTEGER DEFAULT 0,
                    current_module INTEGER DEFAULT 1,
                    module_status TEXT,
                    started_at TEXT,
                    last_activity TEXT,
                    estimated_completion TEXT,
                    UNIQUE(curriculum_id, user_id)
                )
            """)
            
            # Quiz sonuçları
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS quiz_results (
                    quiz_id TEXT PRIMARY KEY,
                    user_id TEXT,
                    curriculum_id TEXT,
                    module_id INTEGER,
                    topics TEXT,
                    total_questions INTEGER,
                    correct_answers INTEGER,
                    score REAL,
                    time_taken_seconds INTEGER,
                    answers TEXT,
                    weak_areas TEXT,
                    taken_at TEXT
                )
            """)
            
            # Flashcard ilerleme
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS flashcard_progress (
                    card_id TEXT PRIMARY KEY,
                    user_id TEXT,
                    topic TEXT,
                    front TEXT,
                    back TEXT,
                    review_count INTEGER DEFAULT 0,
                    correct_count INTEGER DEFAULT 0,
                    ease_factor REAL DEFAULT 2.5,
                    interval_days INTEGER DEFAULT 1,
                    next_review TEXT,
                    last_reviewed TEXT,
                    status TEXT DEFAULT 'new'
                )
            """)
            
            # Öğrenme oturumları (zaman takibi)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS study_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT,
                    session_id TEXT,
                    started_at TEXT,
                    ended_at TEXT,
                    duration_minutes INTEGER,
                    activities TEXT
                )
            """)
            
            conn.commit()
    
    @contextmanager
    def _get_connection(self):
        """Veritabanı bağlantısı context manager'ı."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    # ============== User Profile Methods ==============
    
    def get_user_profile(self) -> UserProfile | None:
        """Kullanıcı profilini getirir."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM user_profiles WHERE user_id = ?",
                (self.user_id,)
            )
            row = cursor.fetchone()
            
            if row:
                return UserProfile(
                    user_id=row["user_id"],
                    name=row["name"] or "Öğrenci",
                    level=row["level"],
                    weekly_hours=row["weekly_hours"],
                    learning_style=row["learning_style"],
                    topics_of_interest=json.loads(row["topics_of_interest"] or "[]"),
                    created_at=datetime.fromisoformat(row["created_at"]),
                    updated_at=datetime.fromisoformat(row["updated_at"]),
                )
            return None
    
    def save_user_profile(self, profile: UserProfile):
        """Kullanıcı profilini kaydeder."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO user_profiles 
                (user_id, name, level, weekly_hours, learning_style, 
                 topics_of_interest, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                profile.user_id,
                profile.name,
                profile.level,
                profile.weekly_hours,
                profile.learning_style,
                json.dumps(profile.topics_of_interest),
                profile.created_at.isoformat(),
                datetime.now().isoformat(),
            ))
            conn.commit()
    
    # ============== Curriculum Progress Methods ==============
    
    def get_curriculum_progress(self, curriculum_id: str) -> CurriculumProgress | None:
        """Müfredat ilerlemesini getirir."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM curriculum_progress WHERE curriculum_id = ? AND user_id = ?",
                (curriculum_id, self.user_id)
            )
            row = cursor.fetchone()
            
            if row:
                return CurriculumProgress(
                    curriculum_id=row["curriculum_id"],
                    user_id=row["user_id"],
                    topic=row["topic"],
                    total_modules=row["total_modules"],
                    completed_modules=row["completed_modules"],
                    current_module=row["current_module"],
                    module_status=json.loads(row["module_status"] or "{}"),
                    started_at=datetime.fromisoformat(row["started_at"]),
                    last_activity=datetime.fromisoformat(row["last_activity"]),
                )
            return None
    
    def save_curriculum_progress(self, progress: CurriculumProgress):
        """Müfredat ilerlemesini kaydeder."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO curriculum_progress
                (curriculum_id, user_id, topic, total_modules, completed_modules,
                 current_module, module_status, started_at, last_activity, estimated_completion)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                progress.curriculum_id,
                progress.user_id,
                progress.topic,
                progress.total_modules,
                progress.completed_modules,
                progress.current_module,
                json.dumps(progress.module_status),
                progress.started_at.isoformat(),
                datetime.now().isoformat(),
                progress.estimated_completion.isoformat() if progress.estimated_completion else None,
            ))
            conn.commit()
    
    def complete_module(self, curriculum_id: str, module_id: int):
        """Bir modülü tamamlanmış olarak işaretler."""
        progress = self.get_curriculum_progress(curriculum_id)
        if progress:
            progress.module_status[module_id] = "completed"
            progress.completed_modules = len(
                [s for s in progress.module_status.values() if s == "completed"]
            )
            if module_id < progress.total_modules:
                progress.current_module = module_id + 1
            self.save_curriculum_progress(progress)
    
    # ============== Quiz Methods ==============
    
    def save_quiz_result(self, result: QuizResult):
        """Quiz sonucunu kaydeder."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO quiz_results
                (quiz_id, user_id, curriculum_id, module_id, topics,
                 total_questions, correct_answers, score, time_taken_seconds,
                 answers, weak_areas, taken_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                result.quiz_id,
                result.user_id,
                result.curriculum_id,
                result.module_id,
                json.dumps(result.topics),
                result.total_questions,
                result.correct_answers,
                result.score,
                result.time_taken_seconds,
                json.dumps(result.answers),
                json.dumps(result.weak_areas),
                result.taken_at.isoformat(),
            ))
            conn.commit()
    
    def get_quiz_history(self, limit: int = 10) -> list[QuizResult]:
        """Quiz geçmişini getirir."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM quiz_results WHERE user_id = ? ORDER BY taken_at DESC LIMIT ?",
                (self.user_id, limit)
            )
            rows = cursor.fetchall()
            
            return [
                QuizResult(
                    quiz_id=row["quiz_id"],
                    user_id=row["user_id"],
                    curriculum_id=row["curriculum_id"],
                    module_id=row["module_id"],
                    topics=json.loads(row["topics"] or "[]"),
                    total_questions=row["total_questions"],
                    correct_answers=row["correct_answers"],
                    score=row["score"],
                    time_taken_seconds=row["time_taken_seconds"],
                    answers=json.loads(row["answers"] or "[]"),
                    weak_areas=json.loads(row["weak_areas"] or "[]"),
                    taken_at=datetime.fromisoformat(row["taken_at"]),
                )
                for row in rows
            ]
    
    # ============== Metrics Methods ==============
    
    def get_learning_metrics(self, period: str = "all") -> LearningMetrics:
        """Öğrenme metriklerini hesaplar."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Quiz istatistikleri
            cursor.execute(
                "SELECT COUNT(*) as count, AVG(score) as avg_score FROM quiz_results WHERE user_id = ?",
                (self.user_id,)
            )
            quiz_stats = cursor.fetchone()
            
            # Flashcard istatistikleri
            cursor.execute(
                """SELECT COUNT(*) as total, 
                   SUM(CASE WHEN status = 'mastered' THEN 1 ELSE 0 END) as mastered
                   FROM flashcard_progress WHERE user_id = ?""",
                (self.user_id,)
            )
            flashcard_stats = cursor.fetchone()
            
            # Tamamlanan modüller
            cursor.execute(
                "SELECT SUM(completed_modules) as completed FROM curriculum_progress WHERE user_id = ?",
                (self.user_id,)
            )
            module_stats = cursor.fetchone()
            
            return LearningMetrics(
                user_id=self.user_id,
                period=period,
                quizzes_taken=quiz_stats["count"] or 0,
                average_quiz_score=quiz_stats["avg_score"] or 0,
                flashcards_reviewed=flashcard_stats["total"] or 0,
                flashcards_mastered=flashcard_stats["mastered"] or 0,
                modules_completed=module_stats["completed"] or 0,
            )
    
    # ============== Agent Session Wrapper ==============
    
    async def get_items(self, limit: int | None = None):
        """Agent session items getter (async wrapper)."""
        return await self.agent_session.get_items(limit)
    
    async def add_items(self, items: list[dict]):
        """Agent session items adder (async wrapper)."""
        return await self.agent_session.add_items(items)
    
    async def pop_item(self):
        """Agent session item popper (async wrapper)."""
        return await self.agent_session.pop_item()
    
    async def clear_session(self):
        """Agent session clearer (async wrapper)."""
        return await self.agent_session.clear_session()


def get_session(
    session_id: str,
    db_path: str = "data/learning_assistant.db",
) -> LearningSession:
    """
    LearningSession factory fonksiyonu.
    
    Args:
        session_id: Oturum ID'si
        db_path: Veritabanı dosya yolu
    
    Returns:
        Yapılandırılmış LearningSession instance'ı
    """
    return LearningSession(session_id, db_path)

