"""
Quiz Tools - Sınav ve Değerlendirme Araçları

SDK Dokümanı: https://openai.github.io/openai-agents-python/tools/
"""

import json
import random
from typing import Annotated
from pydantic import BaseModel, Field

from agents import function_tool, RunContextWrapper

from src.context import LearningContext


# ============== Output Models ==============

class Question(BaseModel):
    """Tek bir soru"""
    question: str = Field(description="Soru metni")
    type: str = Field(description="Soru tipi: multiple_choice/true_false/open_ended/code")
    options: list[str] = Field(default_factory=list, description="Seçenekler (çoktan seçmeli için)")
    correct_answer: str = Field(description="Doğru cevap")
    difficulty: str = Field(default="medium", description="Zorluk: easy/medium/hard")
    points: int = Field(default=10, description="Puan değeri")
    explanation: str = Field(default="", description="Cevap açıklaması")


class Quiz(BaseModel):
    """Tam quiz"""
    title: str
    topic: str
    questions: list[Question]
    total_points: int
    time_limit_minutes: int = 0


class AnswerEvaluation(BaseModel):
    """Cevap değerlendirmesi"""
    is_correct: bool
    points_earned: int
    max_points: int
    feedback: str
    correct_answer: str
    explanation: str


class WeakArea(BaseModel):
    """Zayıf alan"""
    topic: str
    score_percentage: float
    incorrect_count: int
    recommendation: str


# ============== Tool Functions ==============

@function_tool
def generate_quiz(
    ctx: RunContextWrapper[LearningContext],
    topic: Annotated[str, "Quiz konusu"],
    question_count: Annotated[int, "Soru sayısı"] = 5,
    difficulty: Annotated[str, "Zorluk: easy/medium/hard/mixed"] = "mixed",
    question_types: Annotated[str, "Soru tipleri (virgülle ayrılmış)"] = "multiple_choice,true_false",
) -> str:
    """
    Konu için quiz oluşturur.
    
    Örnek: generate_quiz("Python decorators", 5, "medium", "multiple_choice,open_ended")
    
    Döndürür: JSON formatında Quiz
    """
    types_list = [t.strip() for t in question_types.split(",")]
    difficulties = ["easy", "medium", "hard"] if difficulty == "mixed" else [difficulty]
    
    questions = []
    for i in range(question_count):
        q_type = random.choice(types_list)
        q_diff = random.choice(difficulties)
        
        if q_type == "multiple_choice":
            question = Question(
                question=f"{topic} hakkında soru {i + 1}: Bu kavram ne anlama gelir?",
                type="multiple_choice",
                options=["Seçenek A", "Seçenek B", "Seçenek C", "Seçenek D"],
                correct_answer="Seçenek A",
                difficulty=q_diff,
                points={"easy": 5, "medium": 10, "hard": 15}[q_diff],
                explanation=f"Doğru cevap A çünkü {topic} kavramı bunu ifade eder.",
            )
        elif q_type == "true_false":
            question = Question(
                question=f"{topic} ile ilgili ifade {i + 1}: Bu doğru mudur?",
                type="true_false",
                options=["Doğru", "Yanlış"],
                correct_answer="Doğru",
                difficulty=q_diff,
                points={"easy": 5, "medium": 10, "hard": 15}[q_diff],
                explanation=f"Bu ifade doğrudur çünkü {topic} bu şekilde çalışır.",
            )
        elif q_type == "code":
            question = Question(
                question=f"Aşağıdaki {topic} ile ilgili kodu tamamlayın:\ndef example():\n    # TODO: {topic} kodu",
                type="code",
                options=[],
                correct_answer="# Örnek çözüm kodu",
                difficulty=q_diff,
                points={"easy": 10, "medium": 20, "hard": 30}[q_diff],
                explanation=f"Bu kod {topic} kavramını doğru şekilde uygular.",
            )
        else:  # open_ended
            question = Question(
                question=f"{topic} kavramını kendi kelimelerinizle açıklayın.",
                type="open_ended",
                options=[],
                correct_answer="Kavramın temel özellikleri açıklanmalı",
                difficulty=q_diff,
                points={"easy": 10, "medium": 15, "hard": 20}[q_diff],
                explanation=f"İyi bir açıklama {topic} kavramının temel özelliklerini içermelidir.",
            )
        
        questions.append(question)
    
    total_points = sum(q.points for q in questions)
    
    quiz = Quiz(
        title=f"{topic} Quiz",
        topic=topic,
        questions=questions,
        total_points=total_points,
        time_limit_minutes=question_count * 2,
    )
    
    # Context güncelle
    if ctx.context:
        ctx.context.current_topic = topic
    
    return quiz.model_dump_json(indent=2)


@function_tool
def evaluate_answer(
    ctx: RunContextWrapper[LearningContext],
    question: Annotated[str, "Soru metni"],
    user_answer: Annotated[str, "Kullanıcı cevabı"],
    correct_answer: Annotated[str, "Doğru cevap"],
    max_points: Annotated[int, "Maksimum puan"] = 10,
    question_type: Annotated[str, "Soru tipi"] = "multiple_choice",
) -> str:
    """
    Kullanıcı cevabını değerlendirir.
    
    Örnek: evaluate_answer("Python nedir?", "Programlama dili", "Bir programlama dili", 10)
    
    Döndürür: JSON formatında AnswerEvaluation
    """
    user_lower = user_answer.lower().strip()
    correct_lower = correct_answer.lower().strip()
    
    # Tam eşleşme
    if user_lower == correct_lower:
        is_correct = True
        points_earned = max_points
        feedback = "Mükemmel! Tam doğru cevap."
    # Kısmi eşleşme (anahtar kelimeler)
    elif correct_lower in user_lower or user_lower in correct_lower:
        is_correct = True
        points_earned = int(max_points * 0.7)
        feedback = "Doğru ama daha iyi ifade edilebilirdi."
    else:
        is_correct = False
        points_earned = 0
        feedback = "Yanlış cevap. Doğrusunu inceleyin."
    
    evaluation = AnswerEvaluation(
        is_correct=is_correct,
        points_earned=points_earned,
        max_points=max_points,
        feedback=feedback,
        correct_answer=correct_answer,
        explanation=f"Doğru cevap: {correct_answer}",
    )
    
    # Context güncelle
    if ctx.context:
        score_pct = (points_earned / max_points) * 100
        ctx.context.add_quiz_score(score_pct)
    
    return evaluation.model_dump_json(indent=2)


@function_tool
def identify_weak_areas(
    ctx: RunContextWrapper[LearningContext],
    quiz_results: Annotated[str, "Quiz sonuçları (JSON formatında)"],
) -> str:
    """
    Quiz sonuçlarından zayıf alanları tespit eder.
    
    Örnek: identify_weak_areas('{"topic": "Python", "score": 60, "incorrect": ["decorators", "generators"]}')
    
    Döndürür: JSON formatında WeakArea listesi
    """
    try:
        results = json.loads(quiz_results)
    except json.JSONDecodeError:
        results = {
            "topic": "Genel",
            "score": 50,
            "incorrect": [quiz_results],
        }
    
    topic = results.get("topic", "Genel")
    score = results.get("score", 50)
    incorrect = results.get("incorrect", [])
    
    weak_areas = []
    
    for area in incorrect:
        weak_area = WeakArea(
            topic=area if isinstance(area, str) else str(area),
            score_percentage=float(score),
            incorrect_count=1,
            recommendation=f"'{area}' konusunu tekrar çalışmanız önerilir.",
        )
        weak_areas.append(weak_area)
    
    # Genel öneri
    if score < 50:
        weak_areas.append(WeakArea(
            topic=topic,
            score_percentage=float(score),
            incorrect_count=len(incorrect),
            recommendation=f"{topic} konusunun temellerini gözden geçirmeniz önerilir.",
        ))
    
    # Context güncelle
    if ctx.context:
        for wa in weak_areas:
            ctx.context.add_weak_area(wa.topic)
    
    return json.dumps([wa.model_dump() for wa in weak_areas], indent=2, ensure_ascii=False)
