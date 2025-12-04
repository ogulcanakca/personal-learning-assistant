"""
Context Management - Uygulama bağlamı yönetimi

RunContextWrapper ile paylaşılan context objesi.
Tüm ajanlar, tool'lar ve guardrail'ler bu context'e erişebilir.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class LearningContext:
    """
    Öğrenme asistanı için paylaşılan context.
    
    Bu obje tüm ajanlar, tool'lar ve guardrail'ler tarafından erişilebilir.
    LLM'e gönderilmez, sadece yerel kullanım içindir.
    """
    
    # Kullanıcı bilgileri
    user_id: str = "anonymous"
    user_name: str = "Öğrenci"
    user_level: str = "beginner"  # beginner/intermediate/advanced
    
    # Oturum bilgileri
    session_id: str = ""
    started_at: datetime = field(default_factory=datetime.now)
    
    # Öğrenme durumu
    current_topic: str = ""
    current_module: int = 0
    completed_topics: list[str] = field(default_factory=list)
    weak_areas: list[str] = field(default_factory=list)
    
    # Ayarlar
    target_level: str = "beginner"  # Hedef içerik seviyesi
    weekly_hours: int = 10
    preferred_language: str = "tr"  # tr/en
    learning_style: str = "mixed"  # visual/reading/hands_on/mixed
    
    # Runtime verileri
    quiz_scores: list[float] = field(default_factory=list)
    flashcards_reviewed: int = 0
    notes_created: int = 0
    
    # Metrikler
    total_interactions: int = 0
    tokens_used: int = 0
    estimated_cost: float = 0.0
    
    def add_quiz_score(self, score: float):
        """Quiz puanı ekler."""
        self.quiz_scores.append(score)
    
    def get_average_score(self) -> float:
        """Ortalama quiz puanını döndürür."""
        if not self.quiz_scores:
            return 0.0
        return sum(self.quiz_scores) / len(self.quiz_scores)
    
    def mark_topic_completed(self, topic: str):
        """Konuyu tamamlanmış olarak işaretler."""
        if topic not in self.completed_topics:
            self.completed_topics.append(topic)
    
    def add_weak_area(self, topic: str):
        """Zayıf alan ekler."""
        if topic not in self.weak_areas:
            self.weak_areas.append(topic)
    
    def remove_weak_area(self, topic: str):
        """Zayıf alanı kaldırır (iyileşme durumunda)."""
        if topic in self.weak_areas:
            self.weak_areas.remove(topic)
    
    def increment_interaction(self):
        """Etkileşim sayısını artırır."""
        self.total_interactions += 1
    
    def add_token_usage(self, tokens: int, cost: float = 0.0):
        """Token kullanımı ekler."""
        self.tokens_used += tokens
        self.estimated_cost += cost
    
    def to_summary(self) -> dict[str, Any]:
        """Context özetini döndürür."""
        return {
            "user": {
                "id": self.user_id,
                "name": self.user_name,
                "level": self.user_level,
            },
            "session": {
                "id": self.session_id,
                "started_at": self.started_at.isoformat(),
                "current_topic": self.current_topic,
            },
            "progress": {
                "completed_topics": len(self.completed_topics),
                "average_score": self.get_average_score(),
                "weak_areas": self.weak_areas,
            },
            "usage": {
                "interactions": self.total_interactions,
                "tokens": self.tokens_used,
                "cost": f"${self.estimated_cost:.4f}",
            },
        }


def create_context(
    user_id: str = "anonymous",
    user_name: str = "Öğrenci",
    user_level: str = "beginner",
    session_id: str = "",
) -> LearningContext:
    """
    Yeni bir LearningContext oluşturur.
    
    Args:
        user_id: Kullanıcı ID'si
        user_name: Kullanıcı adı
        user_level: Kullanıcı seviyesi
        session_id: Oturum ID'si
    
    Returns:
        Yapılandırılmış LearningContext
    """
    import uuid
    
    return LearningContext(
        user_id=user_id,
        user_name=user_name,
        user_level=user_level,
        session_id=session_id or f"session_{uuid.uuid4().hex[:8]}",
        target_level=user_level,
    )

