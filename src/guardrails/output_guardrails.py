"""
Output Guardrails - Ajan çıktılarını kontrol eden guardrail'ler

SDK Dokümanı: https://openai.github.io/openai-agents-python/guardrails/
"""

import re
from pydantic import BaseModel
from agents import (
    Agent,
    RunContextWrapper,
    GuardrailFunctionOutput,
    output_guardrail,
)

from src.context import LearningContext
from src.patterns import HALLUCINATION_PATTERNS, DIFFICULTY_INDICATORS

# ============== Output Models ==============

class HallucinationCheckOutput(BaseModel):
    """Halüsinasyon kontrol sonucu"""
    is_reliable: bool
    confidence_score: float
    flagged_claims: list[str] = []
    recommendation: str = ""


class SourceCitationOutput(BaseModel):
    """Kaynak atıf kontrolü sonucu"""
    has_citations: bool
    citation_count: int = 0
    quality_score: float = 1.0


class DifficultyCheckOutput(BaseModel):
    """Zorluk seviyesi kontrol sonucu"""
    is_appropriate: bool
    detected_level: str
    target_level: str
    adjustment_needed: str = ""

# ============== Output Guardrails ==============

@output_guardrail
async def hallucination_check_guardrail(
    ctx: RunContextWrapper[LearningContext],
    agent: Agent[LearningContext],
    output: str,
) -> GuardrailFunctionOutput:
    """
    Halüsinasyon kontrol guardrail'i.
    
    Uydurma veya doğrulanamayan bilgileri tespit eder.
    Güven skoru düşükse tripwire tetiklenir.
    """
    text = str(output)
    text_lower = text.lower()
    
    flagged_claims: list[str] = []
    
    # Halüsinasyon göstergeleri kontrolü
    for pattern in HALLUCINATION_PATTERNS:
        matches = re.findall(pattern, text_lower, re.IGNORECASE)
        if matches:
            flagged_claims.extend(matches[:3])  # En fazla 3 eşleşme
    
    # Güven skoru hesapla
    confidence_score = 1.0 - (len(flagged_claims) * 0.15)
    confidence_score = max(0.0, min(1.0, confidence_score))
    
    is_reliable = confidence_score >= 0.5  # %50 eşik
    
    recommendation = ""
    if not is_reliable:
        recommendation = "Bu içerikte doğrulanamayan iddialar var. Kaynak eklenmeli."
    elif flagged_claims:
        recommendation = "Bazı ifadeler mutlak - yumuşatılması önerilir."
    
    return GuardrailFunctionOutput(
        output_info=HallucinationCheckOutput(
            is_reliable=is_reliable,
            confidence_score=confidence_score,
            flagged_claims=flagged_claims,
            recommendation=recommendation,
        ),
        tripwire_triggered=not is_reliable,
    )


@output_guardrail
async def source_citation_guardrail(
    ctx: RunContextWrapper[LearningContext],
    agent: Agent[LearningContext],
    output: str,
) -> GuardrailFunctionOutput:
    """
    Kaynak atıf guardrail'i.
    
    Önemli iddiaların kaynakla desteklenmesini kontrol eder.
    Placeholder/örnek linkleri tespit eder ve uyarır.
    Tripwire tetiklemez, sadece bilgi verir.
    """
    text = str(output)
    
    # Kaynak atıf pattern'leri
    citation_patterns = [
        r"\[kaynak\]",
        r"https?://\S+",
        r"according to",
        r"göre\s+\w+",
        r"\[\d+\]",
        r"Kaynak:",
    ]
    
    citation_count = 0
    for pattern in citation_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        citation_count += len(matches)
    
    has_citations = citation_count > 0
    
    # URL'leri çıkar
    url_pattern = r"https?://[^\s\)\]\>]+"
    urls = re.findall(url_pattern, text)
    
    # Placeholder/örnek link tespiti
    placeholder_indicators = [
        "example.com",
        "example_",
        "placeholder",
        "your-",
        "sample",
        "test.com",
        "localhost",
    ]
    
    placeholder_urls = []
    valid_urls = []
    
    for url in urls:
        url_lower = url.lower()
        is_placeholder = any(ind in url_lower for ind in placeholder_indicators)
        if is_placeholder:
            placeholder_urls.append(url)
        else:
            valid_urls.append(url)
    
    # Kalite skoru hesapla
    text_length = len(text)
    expected_citations = text_length // 500  # Her 500 karakterde 1 kaynak
    
    if expected_citations == 0:
        quality_score = 1.0
    else:
        # Placeholder URL'ler kaliteyi düşürür
        effective_citations = len(valid_urls) + (len(placeholder_urls) * 0.2)
        quality_score = min(1.0, effective_citations / expected_citations)
    
    # Placeholder uyarısı
    warning = ""
    if placeholder_urls:
        warning = f"⚠️ {len(placeholder_urls)} placeholder/örnek link tespit edildi. Gerçek kaynaklarla değiştirilmeli."
    
    return GuardrailFunctionOutput(
        output_info=SourceCitationOutput(
            has_citations=has_citations,
            citation_count=citation_count,
            quality_score=quality_score,
        ),
        tripwire_triggered=False,  # Kaynak eksikliği engellemez, sadece uyarır
    )


@output_guardrail
async def difficulty_limiter_guardrail(
    ctx: RunContextWrapper[LearningContext],
    agent: Agent[LearningContext],
    output: str,
) -> GuardrailFunctionOutput:
    """
    Zorluk seviyesi kontrol guardrail'i.
    
    İçeriğin hedef seviyeye uygunluğunu kontrol eder.
    Context'ten hedef seviyeyi okur.
    """
    text = str(output)
    text_lower = text.lower()
    
    # Context'ten hedef seviyeyi al
    target_level = "intermediate"
    if ctx.context:
        target_level = getattr(ctx.context, "target_level", "intermediate")
    
    # Seviye tespiti
    level_scores = {"beginner": 0, "intermediate": 0, "advanced": 0}
    
    for level, patterns in DIFFICULTY_INDICATORS.items():
        for pattern in patterns:
            matches = re.findall(pattern, text_lower)
            level_scores[level] += len(matches)
    
    # En yüksek skoru al
    total_score = sum(level_scores.values())
    if total_score == 0:
        detected_level = "intermediate"
    else:
        detected_level = max(level_scores, key=lambda k: level_scores[k])
    
    # Uygunluk kontrolü
    level_order = ["beginner", "intermediate", "advanced"]
    target_idx = level_order.index(target_level)
    detected_idx = level_order.index(detected_level)
    
    # 1 seviye farka kadar kabul
    is_appropriate = abs(target_idx - detected_idx) <= 1
    
    adjustment_needed = ""
    if not is_appropriate:
        if detected_idx > target_idx:
            adjustment_needed = "İçerik çok zor. Basitleştirilmeli."
        else:
            adjustment_needed = "İçerik çok kolay. Derinleştirilmeli."
    
    return GuardrailFunctionOutput(
        output_info=DifficultyCheckOutput(
            is_appropriate=is_appropriate,
            detected_level=detected_level,
            target_level=target_level,
            adjustment_needed=adjustment_needed,
        ),
        tripwire_triggered=False,  # Sadece uyarı
    )
