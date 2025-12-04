"""
Progress Tools - İlerleme Takip Araçları

SDK Dokümanı: https://openai.github.io/openai-agents-python/tools/
"""

import json
from typing import Annotated
from pydantic import BaseModel, Field
from datetime import datetime

from agents import function_tool, RunContextWrapper

from src.context import LearningContext


# ============== Output Models ==============

class ProgressSummary(BaseModel):
    """İlerleme özeti"""
    total_topics: int = 0
    completed_topics: int = 0
    completion_percentage: float = 0.0
    current_streak: int = 0
    average_quiz_score: float = 0.0
    weak_areas_count: int = 0


class ProgressReport(BaseModel):
    """Detaylı ilerleme raporu"""
    user_name: str
    session_id: str
    generated_at: str
    summary: ProgressSummary
    completed_topics: list[str]
    weak_areas: list[str]
    recommendations: list[str]
    achievements: list[str]


class TopicSuggestion(BaseModel):
    """Konu önerisi"""
    topic: str
    reason: str
    priority: str  # high/medium/low
    estimated_time: str


class LearningStats(BaseModel):
    """Öğrenme istatistikleri"""
    total_interactions: int = 0
    flashcards_reviewed: int = 0
    notes_created: int = 0
    quizzes_taken: int = 0
    average_score: float = 0.0
    learning_hours: float = 0.0
    tokens_used: int = 0
    estimated_cost_usd: float = 0.0


# ============== Tool Functions ==============

@function_tool
def calculate_progress(
    ctx: RunContextWrapper[LearningContext],
    total_modules: Annotated[int, "Toplam modül sayısı"] = 10,
) -> str:
    """
    Genel ilerleme durumunu hesaplar.
    
    Örnek: calculate_progress(10)
    
    Döndürür: JSON formatında ProgressSummary
    """
    completed = 0
    average_score = 0.0
    weak_areas = 0
    
    if ctx.context:
        completed = len(ctx.context.completed_topics)
        average_score = ctx.context.get_average_score()
        weak_areas = len(ctx.context.weak_areas)
    
    completion_pct = (completed / total_modules * 100) if total_modules > 0 else 0.0
    
    summary = ProgressSummary(
        total_topics=total_modules,
        completed_topics=completed,
        completion_percentage=round(completion_pct, 1),
        current_streak=3,  # Örnek değer
        average_quiz_score=round(average_score, 1),
        weak_areas_count=weak_areas,
    )
    
    return summary.model_dump_json(indent=2)


@function_tool
def generate_progress_report(
    ctx: RunContextWrapper[LearningContext],
    include_recommendations: Annotated[bool, "Öneriler dahil et"] = True,
    include_achievements: Annotated[bool, "Başarılar dahil et"] = True,
) -> str:
    """
    Detaylı ilerleme raporu oluşturur.
    
    Örnek: generate_progress_report(True, True)
    
    Döndürür: JSON formatında ProgressReport
    """
    user_name = "Öğrenci"
    session_id = ""
    completed = []
    weak = []
    avg_score = 0.0
    
    if ctx.context:
        user_name = ctx.context.user_name
        session_id = ctx.context.session_id
        completed = ctx.context.completed_topics
        weak = ctx.context.weak_areas
        avg_score = ctx.context.get_average_score()
    
    # Özet
    summary = ProgressSummary(
        total_topics=10,  # Varsayılan
        completed_topics=len(completed),
        completion_percentage=round(len(completed) / 10 * 100, 1),
        current_streak=3,
        average_quiz_score=round(avg_score, 1),
        weak_areas_count=len(weak),
    )
    
    # Öneriler
    recommendations = []
    if include_recommendations:
        if avg_score < 50:
            recommendations.append("Quiz skorlarınız düşük. Temel konuları tekrar edin.")
        if len(weak) > 0:
            recommendations.append(f"Zayıf alanlarınız: {', '.join(weak[:3])}")
        if len(completed) == 0:
            recommendations.append("Henüz konu tamamlamadınız. İlk modüle başlayın!")
        else:
            recommendations.append("Harika gidiyorsunuz! Devam edin.")
    
    # Başarılar
    achievements = []
    if include_achievements:
        if len(completed) >= 1:
            achievements.append("🎯 İlk Adım: İlk konuyu tamamladınız!")
        if avg_score >= 80:
            achievements.append("⭐ Yüksek Başarı: Ortalama %80+ skor!")
        if len(completed) >= 5:
            achievements.append("🏆 Yarı Yolda: 5 konu tamamlandı!")
    
    report = ProgressReport(
        user_name=user_name,
        session_id=session_id,
        generated_at=datetime.now().isoformat(),
        summary=summary,
        completed_topics=completed,
        weak_areas=weak,
        recommendations=recommendations,
        achievements=achievements,
    )
    
    return report.model_dump_json(indent=2)


@function_tool
def suggest_next_topic(
    ctx: RunContextWrapper[LearningContext],
    available_topics: Annotated[str, "Mevcut konular (virgülle ayrılmış)"] = "",
    prioritize_weak_areas: Annotated[bool, "Zayıf alanları önceliklendir"] = True,
) -> str:
    """
    Sonraki konu önerir.
    
    Örnek: suggest_next_topic("variables,loops,functions,classes", True)
    
    Döndürür: JSON formatında TopicSuggestion listesi
    """
    topics = [t.strip() for t in available_topics.split(",") if t.strip()]
    weak = []
    completed = []
    
    if ctx.context:
        weak = ctx.context.weak_areas
        completed = ctx.context.completed_topics
    
    suggestions = []
    
    # Önce zayıf alanlar
    if prioritize_weak_areas:
        for area in weak[:2]:  # İlk 2 zayıf alan
            suggestions.append(TopicSuggestion(
                topic=area,
                reason="Zayıf alan - tekrar gerekiyor",
                priority="high",
                estimated_time="30-45 dakika",
            ))
    
    # Tamamlanmamış konular
    for topic in topics:
        if topic not in completed and len(suggestions) < 3:
            priority = "high" if not suggestions else "medium"
            suggestions.append(TopicSuggestion(
                topic=topic,
                reason="Müfredat sırasına göre sonraki konu",
                priority=priority,
                estimated_time="45-60 dakika",
            ))
    
    # Hiç öneri yoksa genel öneri
    if not suggestions:
        suggestions.append(TopicSuggestion(
            topic="Genel Tekrar",
            reason="Tüm konuları gözden geçirme",
            priority="low",
            estimated_time="60 dakika",
        ))
    
    return json.dumps([s.model_dump() for s in suggestions], indent=2, ensure_ascii=False)


@function_tool
def get_learning_stats(
    ctx: RunContextWrapper[LearningContext],
) -> str:
    """
    Öğrenme istatistiklerini getirir.
    
    Örnek: get_learning_stats()
    
    Döndürür: JSON formatında LearningStats
    """
    stats = LearningStats()
    
    if ctx.context:
        stats = LearningStats(
            total_interactions=ctx.context.total_interactions,
            flashcards_reviewed=ctx.context.flashcards_reviewed,
            notes_created=ctx.context.notes_created,
            quizzes_taken=len(ctx.context.quiz_scores),
            average_score=round(ctx.context.get_average_score(), 1),
            learning_hours=round(ctx.context.total_interactions * 0.1, 1),  # Tahmin
            tokens_used=ctx.context.tokens_used,
            estimated_cost_usd=round(ctx.context.estimated_cost, 4),
        )
    
    return stats.model_dump_json(indent=2)
