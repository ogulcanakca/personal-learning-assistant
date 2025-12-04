"""
Content Tools - İçerik Üretim Araçları

SDK Dokümanı: https://openai.github.io/openai-agents-python/tools/
"""

import json
import os
from typing import Annotated
from pydantic import BaseModel, Field

from agents import function_tool, RunContextWrapper

from src.context import LearningContext


# ============== Output Models ==============

class Flashcard(BaseModel):
    """Tek bir flashcard"""
    question: str = Field(description="Soru")
    answer: str = Field(description="Cevap")
    hint: str = Field(default="", description="İpucu")
    difficulty: str = Field(default="medium", description="Zorluk: easy/medium/hard")


class FlashcardSet(BaseModel):
    """Flashcard seti"""
    topic: str
    cards: list[Flashcard]
    total_count: int


class MindMapNode(BaseModel):
    """Mind map düğümü"""
    name: str
    children: list["MindMapNode"] = Field(default_factory=list)
    description: str = ""


class MindMap(BaseModel):
    """Mind map yapısı"""
    title: str
    root: MindMapNode
    created_for: str = ""


class CodeExample(BaseModel):
    """Kod örneği"""
    title: str
    description: str
    code: str
    output: str = ""
    explanation: str = ""


# ============== Tool Functions ==============

@function_tool
def generate_flashcards(
    ctx: RunContextWrapper[LearningContext],
    topic: Annotated[str, "Konu adı"],
    count: Annotated[int, "Kart sayısı"] = 5,
    difficulty: Annotated[str, "Zorluk: easy/medium/hard"] = "medium",
) -> str:
    """
    Konu için flashcard seti oluşturur.
    
    Örnek: generate_flashcards("Python list comprehension", 5, "medium")
    
    Döndürür: JSON formatında FlashcardSet
    """
    cards = []
    
    # Örnek kartlar (LLM gerçek içerik üretecek)
    for i in range(count):
        card = Flashcard(
            question=f"{topic} ile ilgili soru {i + 1}?",
            answer=f"{topic} cevap {i + 1}",
            hint=f"İpucu: {topic} hakkında düşün",
            difficulty=difficulty,
        )
        cards.append(card)
    
    flashcard_set = FlashcardSet(
        topic=topic,
        cards=cards,
        total_count=len(cards),
    )
    
    # Context güncelle
    if ctx.context:
        ctx.context.flashcards_reviewed += count
        ctx.context.current_topic = topic
    
    return flashcard_set.model_dump_json(indent=2)


@function_tool
def create_mind_map(
    ctx: RunContextWrapper[LearningContext],
    topic: Annotated[str, "Ana konu"],
    depth: Annotated[int, "Derinlik seviyesi"] = 2,
) -> str:
    """
    Konu için zihin haritası oluşturur.
    
    Örnek: create_mind_map("Python OOP", 3)
    
    Döndürür: JSON formatında MindMap
    """
    # Örnek yapı
    root = MindMapNode(
        name=topic,
        description=f"{topic} ana kavramı",
        children=[
            MindMapNode(
                name=f"{topic} Alt Konu 1",
                description="Birinci alt kavram",
                children=[
                    MindMapNode(name="Detay 1.1", description="Alt detay"),
                    MindMapNode(name="Detay 1.2", description="Alt detay"),
                ] if depth > 1 else [],
            ),
            MindMapNode(
                name=f"{topic} Alt Konu 2",
                description="İkinci alt kavram",
                children=[
                    MindMapNode(name="Detay 2.1", description="Alt detay"),
                    MindMapNode(name="Detay 2.2", description="Alt detay"),
                ] if depth > 1 else [],
            ),
            MindMapNode(
                name=f"{topic} Alt Konu 3",
                description="Üçüncü alt kavram",
                children=[
                    MindMapNode(name="Detay 3.1", description="Alt detay"),
                ] if depth > 1 else [],
            ),
        ],
    )
    
    user_name = ctx.context.user_name if ctx.context else "Öğrenci"
    
    mind_map = MindMap(
        title=f"{topic} Zihin Haritası",
        root=root,
        created_for=user_name,
    )
    
    return mind_map.model_dump_json(indent=2)


@function_tool
def generate_examples(
    ctx: RunContextWrapper[LearningContext],
    topic: Annotated[str, "Konu adı"],
    example_count: Annotated[int, "Örnek sayısı"] = 3,
    include_output: Annotated[bool, "Çıktı dahil et"] = True,
) -> str:
    """
    Konu için kod örnekleri oluşturur.
    
    Örnek: generate_examples("Python decorators", 3, True)
    
    Döndürür: JSON formatında CodeExample listesi
    """
    examples = []
    
    for i in range(example_count):
        level = ["Basit", "Orta", "İleri"][min(i, 2)]
        
        example = CodeExample(
            title=f"{topic} - {level} Örnek {i + 1}",
            description=f"{topic} konusunda {level.lower()} seviye örnek",
            code=f"""# {topic} örneği {i + 1}
def example_{i + 1}():
    '''
    {topic} için örnek fonksiyon
    '''
    # TODO: Gerçek kod buraya gelecek
    print("Hello, {topic}!")
    return True

# Kullanım
result = example_{i + 1}()
print(f"Sonuç: {{result}}")
""",
            output=f"Hello, {topic}!\nSonuç: True" if include_output else "",
            explanation=f"Bu örnek {topic} konusunun temel kullanımını gösteriyor.",
        )
        examples.append(example)
    
    return json.dumps([e.model_dump() for e in examples], indent=2, ensure_ascii=False)


@function_tool
def save_notes(
    ctx: RunContextWrapper[LearningContext],
    topic: Annotated[str, "Konu adı"],
    content: Annotated[str, "Not içeriği"],
    filename: Annotated[str, "Dosya adı (opsiyonel)"] = "",
) -> str:
    """
    Notları dosyaya kaydeder.
    
    Örnek: save_notes("Python Basics", "Python değişkenleri...", "python_notes.md")
    
    Döndürür: Başarı mesajı ve dosya yolu
    """
    # data/notes klasörünü oluştur
    notes_dir = "data/notes"
    os.makedirs(notes_dir, exist_ok=True)
    
    # Dosya adı
    if not filename:
        safe_topic = topic.lower().replace(" ", "_").replace("/", "_")
        filename = f"{safe_topic}_notes.md"
    
    filepath = os.path.join(notes_dir, filename)
    
    # İçerik formatla
    full_content = f"""# {topic}

## Notlar

{content}

---
Oluşturulma: {__import__('datetime').datetime.now().isoformat()}
"""
    
    # Kaydet
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(full_content)
    
    # Context güncelle
    if ctx.context:
        ctx.context.notes_created += 1
    
    return json.dumps({
        "success": True,
        "message": f"Notlar başarıyla kaydedildi",
        "filepath": filepath,
        "topic": topic,
    }, ensure_ascii=False)


@function_tool
def load_notes(
    ctx: RunContextWrapper[LearningContext],
    filename: Annotated[str, "Dosya adı"],
) -> str:
    """
    Kaydedilmiş notları yükler.
    
    Örnek: load_notes("python_notes.md")
    
    Döndürür: Not içeriği veya hata mesajı
    """
    filepath = os.path.join("data/notes", filename)
    
    if not os.path.exists(filepath):
        return json.dumps({
            "success": False,
            "error": f"Dosya bulunamadı: {filename}",
            "available_files": os.listdir("data/notes") if os.path.exists("data/notes") else [],
        }, ensure_ascii=False)
    
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    
    return json.dumps({
        "success": True,
        "filename": filename,
        "content": content,
    }, ensure_ascii=False)
