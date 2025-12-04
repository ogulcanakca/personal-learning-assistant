"""
Agent Output Types - Structured Output Modelleri

Her agent'ın döndüreceği yapılandırılmış çıktı formatları.
SDK Dokümanı: https://openai.github.io/openai-agents-python/ref/agent_output/
"""

from pydantic import BaseModel, Field


# ============== Learning Coach Output ==============

class LearningCoachOutput(BaseModel):
    """Learning Coach agent'ının structured output'u"""
    
    message: str = Field(
        description="Öğrenciye gösterilecek ana mesaj"
    )
    intent_detected: str = Field(
        default="general",
        description="Tespit edilen niyet: curriculum/content/quiz/progress/general"
    )
    suggested_action: str | None = Field(
        default=None,
        description="Önerilen sonraki aksiyon"
    )
    handoff_to: str | None = Field(
        default=None,
        description="Yönlendirilecek agent adı (varsa)"
    )
    motivation_tip: str | None = Field(
        default=None,
        description="Motivasyon ipucu"
    )


# ============== Curriculum Agent Output ==============

class CurriculumModule(BaseModel):
    """Tek bir müfredat modülü"""
    week: int
    title: str
    topics: list[str]
    estimated_hours: int = 5


class CurriculumAgentOutput(BaseModel):
    """Curriculum Agent'ın structured output'u"""
    
    message: str = Field(
        description="Açıklama mesajı"
    )
    curriculum_title: str = Field(
        description="Müfredat başlığı"
    )
    total_weeks: int = Field(
        description="Toplam hafta sayısı"
    )
    difficulty_level: str = Field(
        default="beginner",
        description="Zorluk seviyesi: beginner/intermediate/advanced"
    )
    modules: list[CurriculumModule] = Field(
        default_factory=list,
        description="Haftalık modüller"
    )
    prerequisites: list[str] = Field(
        default_factory=list,
        description="Ön koşullar"
    )


# ============== Content Agent Output ==============

class FlashcardItem(BaseModel):
    """Tek bir flashcard"""
    question: str
    answer: str
    hint: str = ""


class ContentAgentOutput(BaseModel):
    """Content Agent'ın structured output'u"""
    
    message: str = Field(
        description="Ana içerik/açıklama"
    )
    topic: str = Field(
        description="Konu adı"
    )
    content_type: str = Field(
        default="explanation",
        description="İçerik tipi: explanation/flashcards/mind_map/examples"
    )
    key_points: list[str] = Field(
        default_factory=list,
        description="Kilit noktalar"
    )
    flashcards: list[FlashcardItem] = Field(
        default_factory=list,
        description="Flashcard'lar (varsa)"
    )
    code_examples: list[str] = Field(
        default_factory=list,
        description="Kod örnekleri (varsa)"
    )
    further_reading: list[str] = Field(
        default_factory=list,
        description="İleri okuma kaynakları"
    )


# ============== Quiz Agent Output ==============

class QuizQuestion(BaseModel):
    """Tek bir quiz sorusu"""
    question: str
    options: list[str] = Field(default_factory=list)
    correct_answer: str
    explanation: str = ""
    difficulty: str = "medium"


class QuizAgentOutput(BaseModel):
    """Quiz Agent'ın structured output'u"""
    
    message: str = Field(
        description="Quiz hakkında açıklama"
    )
    quiz_title: str = Field(
        description="Quiz başlığı"
    )
    topic: str = Field(
        description="Test edilen konu"
    )
    questions: list[QuizQuestion] = Field(
        default_factory=list,
        description="Sorular"
    )
    total_points: int = Field(
        default=100,
        description="Toplam puan"
    )
    time_limit_minutes: int = Field(
        default=10,
        description="Süre limiti (dakika)"
    )


class QuizEvaluationOutput(BaseModel):
    """Quiz değerlendirme çıktısı"""
    
    message: str = Field(
        description="Geri bildirim mesajı"
    )
    is_correct: bool = Field(
        description="Cevap doğru mu"
    )
    score: int = Field(
        description="Alınan puan"
    )
    correct_answer: str = Field(
        description="Doğru cevap"
    )
    explanation: str = Field(
        description="Açıklama"
    )
    weak_areas: list[str] = Field(
        default_factory=list,
        description="Zayıf alanlar"
    )


# ============== Progress Tracker Output ==============

class ProgressAgentOutput(BaseModel):
    """Progress Tracker'ın structured output'u"""
    
    message: str = Field(
        description="İlerleme özeti mesajı"
    )
    completion_percentage: float = Field(
        default=0.0,
        description="Tamamlanma yüzdesi"
    )
    topics_completed: int = Field(
        default=0,
        description="Tamamlanan konu sayısı"
    )
    topics_remaining: int = Field(
        default=0,
        description="Kalan konu sayısı"
    )
    average_quiz_score: float = Field(
        default=0.0,
        description="Ortalama quiz puanı"
    )
    current_streak: int = Field(
        default=0,
        description="Mevcut streak"
    )
    weak_areas: list[str] = Field(
        default_factory=list,
        description="Zayıf alanlar"
    )
    achievements: list[str] = Field(
        default_factory=list,
        description="Kazanılan başarılar"
    )
    next_recommended_topic: str | None = Field(
        default=None,
        description="Önerilen sonraki konu"
    )

