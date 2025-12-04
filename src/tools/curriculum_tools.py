"""
Curriculum Tools - Müfredat Oluşturma Araçları

SDK Dokümanı: https://openai.github.io/openai-agents-python/tools/
"""

import json
from typing import Annotated
from pydantic import BaseModel, Field

from agents import function_tool, RunContextWrapper

from src.context import LearningContext


# ============== Output Models ==============

class Module(BaseModel):
    """Müfredat modülü"""
    week: int = Field(description="Hafta numarası")
    title: str = Field(description="Modül başlığı")
    topics: list[str] = Field(description="Konular listesi")
    objectives: list[str] = Field(description="Öğrenme hedefleri")
    resources: list[str] = Field(description="Önerilen kaynaklar")
    practice: str = Field(description="Pratik ödevi")
    estimated_hours: int = Field(default=5, description="Tahmini süre (saat)")


class Curriculum(BaseModel):
    """Tam müfredat planı"""
    title: str = Field(description="Müfredat başlığı")
    description: str = Field(description="Müfredat açıklaması")
    target_level: str = Field(description="Hedef seviye")
    total_weeks: int = Field(description="Toplam hafta")
    weekly_hours: int = Field(default=10, description="Haftalık saat")
    prerequisites: list[str] = Field(default_factory=list, description="Ön koşullar")
    modules: list[Module] = Field(description="Modül listesi")


class LearningResource(BaseModel):
    """Öğrenme kaynağı"""
    title: str
    url: str
    type: str  # video/article/course/documentation
    difficulty: str  # beginner/intermediate/advanced
    estimated_time: str  # örn: "2 saat"
    is_free: bool = True


# ============== Tool Functions ==============

@function_tool
def create_curriculum(
    ctx: RunContextWrapper[LearningContext],
    topic: Annotated[str, "Öğrenilecek ana konu"],
    duration_weeks: Annotated[int, "Toplam süre (hafta)"] = 4,
    level: Annotated[str, "Hedef seviye: beginner/intermediate/advanced"] = "beginner",
    weekly_hours: Annotated[int, "Haftalık çalışma saati"] = 10,
) -> str:
    """
    Konu için yapılandırılmış müfredat planı oluşturur.
    
    Örnek: create_curriculum("Python programlama", 8, "beginner", 10)
    
    Döndürür: JSON formatında Curriculum objesi
    """
    # Context'e konu ekle
    if ctx.context:
        ctx.context.current_topic = topic
        ctx.context.target_level = level
        ctx.context.weekly_hours = weekly_hours
    
    # Müfredat şablonu oluştur
    modules = []
    
    # Gerçek kaynak önerileri (topic'e göre dinamik)
    topic_slug = topic.lower().replace(' ', '-').replace('ı', 'i').replace('ö', 'o').replace('ü', 'u').replace('ş', 's').replace('ç', 'c').replace('ğ', 'g')
    
    for week in range(1, duration_weeks + 1):
        phase = "Temel" if week <= duration_weeks // 3 else (
            "Orta" if week <= 2 * duration_weeks // 3 else "İleri"
        )
        
        # Gerçek kaynak önerileri
        resources = [
            f"YouTube'da '{topic} tutorial {phase.lower()}' araması yap",
            f"https://www.freecodecamp.org/news/search/?query={topic_slug}",
            f"https://dev.to/search?q={topic_slug}",
        ]
        
        module = Module(
            week=week,
            title=f"{topic} - Hafta {week}: {phase} Seviye",
            topics=[
                f"{topic} Konu {week}.1",
                f"{topic} Konu {week}.2",
                f"{topic} Konu {week}.3",
            ],
            objectives=[
                f"Hafta {week} Hedef 1: Temel kavramları anlamak",
                f"Hafta {week} Hedef 2: Pratik uygulama yapmak",
            ],
            resources=resources,
            practice=f"Hafta {week} pratik ödevi: {topic} ile ilgili mini proje",
            estimated_hours=weekly_hours,
        )
        modules.append(module)
    
    curriculum = Curriculum(
        title=f"{topic} Öğrenme Yol Haritası",
        description=f"{duration_weeks} haftalık kapsamlı {topic} eğitim planı. "
                   f"{level} seviyesinden başlayarak adım adım ilerleyeceğiz.",
        target_level=level,
        total_weeks=duration_weeks,
        weekly_hours=weekly_hours,
        prerequisites=[
            "Temel bilgisayar kullanımı",
            "İngilizce temel okuma",
        ],
        modules=modules,
    )
    
    # JSON olarak döndür (SDK strict schema için)
    return curriculum.model_dump_json(indent=2)


@function_tool
def search_learning_resources(
    ctx: RunContextWrapper[LearningContext],
    query: Annotated[str, "Arama sorgusu"],
    resource_type: Annotated[str, "Kaynak tipi: video/article/course/all"] = "all",
    max_results: Annotated[int, "Maksimum sonuç sayısı"] = 5,
) -> str:
    """
    Öğrenme kaynakları arar ve önerir.
    
    Örnek: search_learning_resources("python decorators", "video", 3)
    
    Döndürür: JSON formatında LearningResource listesi
    """
    # Gerçek arama URL'leri (kullanıcı bu linklere gidip arama yapabilir)
    query_slug = query.lower().replace(' ', '+').replace('ı', 'i').replace('ö', 'o').replace('ü', 'u').replace('ş', 's').replace('ç', 'c').replace('ğ', 'g')
    query_dash = query.lower().replace(' ', '-').replace('ı', 'i').replace('ö', 'o').replace('ü', 'u').replace('ş', 's').replace('ç', 'c').replace('ğ', 'g')
    
    sample_resources = [
        LearningResource(
            title=f"{query} - YouTube Arama",
            url=f"https://www.youtube.com/results?search_query={query_slug}+tutorial",
            type="video",
            difficulty="beginner",
            estimated_time="Değişken",
            is_free=True,
        ),
        LearningResource(
            title=f"{query} - FreeCodeCamp Arama",
            url=f"https://www.freecodecamp.org/news/search/?query={query_dash}",
            type="article",
            difficulty="beginner",
            estimated_time="Değişken",
            is_free=True,
        ),
        LearningResource(
            title=f"{query} - Dev.to Arama",
            url=f"https://dev.to/search?q={query_dash}",
            type="article",
            difficulty="intermediate",
            estimated_time="15-30 dakika",
            is_free=True,
        ),
        LearningResource(
            title=f"{query} - MDN Web Docs",
            url=f"https://developer.mozilla.org/en-US/search?q={query_slug}",
            type="documentation",
            difficulty="intermediate",
            estimated_time="Değişken",
            is_free=True,
        ),
        LearningResource(
            title=f"{query} - Udemy Kursları",
            url=f"https://www.udemy.com/courses/search/?q={query_slug}",
            type="course",
            difficulty="beginner",
            estimated_time="Değişken",
            is_free=False,
        ),
    ]
    
    # Filtreleme
    if resource_type != "all":
        sample_resources = [r for r in sample_resources if r.type == resource_type]
    
    # Limit
    resources = sample_resources[:max_results]
    
    # Context güncelleme
    if ctx.context:
        ctx.context.current_topic = query
    
    # JSON olarak döndür
    return json.dumps([r.model_dump() for r in resources], indent=2, ensure_ascii=False)
