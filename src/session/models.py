"""
Session Data Models - Oturum veri modelleri
"""

from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class UserProfile(BaseModel):
    """Kullanıcı profili"""
    user_id: str = Field(description="Benzersiz kullanıcı ID'si")
    name: str = Field(default="Öğrenci", description="Kullanıcı adı")
    level: str = Field(default="beginner", description="Seviye: beginner/intermediate/advanced")
    weekly_hours: int = Field(default=10, description="Haftalık çalışma saati")
    learning_style: str = Field(default="mixed", description="Öğrenme stili")
    topics_of_interest: list[str] = Field(default_factory=list, description="İlgi alanları")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class CurriculumProgress(BaseModel):
    """Müfredat ilerleme durumu"""
    curriculum_id: str = Field(description="Müfredat ID'si")
    user_id: str = Field(description="Kullanıcı ID'si")
    topic: str = Field(description="Ana konu")
    total_modules: int = Field(default=0, description="Toplam modül sayısı")
    completed_modules: int = Field(default=0, description="Tamamlanan modül sayısı")
    current_module: int = Field(default=1, description="Aktif modül")
    module_status: dict[int, str] = Field(
        default_factory=dict,
        description="Modül durumları: {1: 'completed', 2: 'in_progress', ...}"
    )
    started_at: datetime = Field(default_factory=datetime.now)
    last_activity: datetime = Field(default_factory=datetime.now)
    estimated_completion: datetime | None = Field(default=None)


class QuizResult(BaseModel):
    """Quiz sonucu"""
    quiz_id: str = Field(description="Quiz ID'si")
    user_id: str = Field(description="Kullanıcı ID'si")
    curriculum_id: str | None = Field(default=None, description="İlgili müfredat")
    module_id: int | None = Field(default=None, description="İlgili modül")
    topics: list[str] = Field(default_factory=list, description="Quiz konuları")
    total_questions: int = Field(description="Toplam soru sayısı")
    correct_answers: int = Field(description="Doğru cevap sayısı")
    score: float = Field(description="Yüzde olarak puan")
    time_taken_seconds: int = Field(default=0, description="Geçen süre (saniye)")
    answers: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Detaylı cevaplar"
    )
    weak_areas: list[str] = Field(default_factory=list, description="Zayıf alanlar")
    taken_at: datetime = Field(default_factory=datetime.now)


class FlashcardProgress(BaseModel):
    """Flashcard ilerleme durumu"""
    card_id: str = Field(description="Kart ID'si")
    user_id: str = Field(description="Kullanıcı ID'si")
    topic: str = Field(description="Konu")
    front: str = Field(description="Ön yüz")
    back: str = Field(description="Arka yüz")
    review_count: int = Field(default=0, description="İnceleme sayısı")
    correct_count: int = Field(default=0, description="Doğru sayısı")
    ease_factor: float = Field(default=2.5, description="Kolaylık faktörü (SM-2)")
    interval_days: int = Field(default=1, description="Tekrar aralığı (gün)")
    next_review: datetime = Field(default_factory=datetime.now)
    last_reviewed: datetime | None = Field(default=None)
    status: str = Field(default="new", description="new/learning/review/mastered")


class LearningMetrics(BaseModel):
    """Öğrenme metrikleri"""
    user_id: str = Field(description="Kullanıcı ID'si")
    period: str = Field(description="Dönem: daily/weekly/monthly/all")
    
    # Zaman metrikleri
    total_study_minutes: int = Field(default=0, description="Toplam çalışma (dakika)")
    average_session_minutes: float = Field(default=0, description="Ortalama oturum süresi")
    study_days: int = Field(default=0, description="Çalışma günü sayısı")
    current_streak: int = Field(default=0, description="Aktif streak")
    longest_streak: int = Field(default=0, description="En uzun streak")
    
    # Aktivite metrikleri
    modules_completed: int = Field(default=0, description="Tamamlanan modül")
    quizzes_taken: int = Field(default=0, description="Çözülen quiz")
    quizzes_passed: int = Field(default=0, description="Geçilen quiz")
    flashcards_reviewed: int = Field(default=0, description="İncelenen kart")
    flashcards_mastered: int = Field(default=0, description="Öğrenilen kart")
    notes_created: int = Field(default=0, description="Oluşturulan not")
    
    # Performans metrikleri
    average_quiz_score: float = Field(default=0, description="Ortalama quiz puanı")
    improvement_rate: float = Field(default=0, description="İyileşme oranı")
    
    # Trendler
    score_trend: str = Field(default="stable", description="Puan trendi")
    activity_trend: str = Field(default="stable", description="Aktivite trendi")
    
    calculated_at: datetime = Field(default_factory=datetime.now)

