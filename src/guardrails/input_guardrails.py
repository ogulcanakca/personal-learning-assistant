"""
Input Guardrails - Kullanıcı girdilerini kontrol eden guardrail'ler

SDK Dokümanı: https://openai.github.io/openai-agents-python/guardrails/
"""

import re
from pydantic import BaseModel
from agents import (
    Agent,
    RunContextWrapper,
    GuardrailFunctionOutput,
    TResponseInputItem,
    input_guardrail,
)

from src.context import LearningContext
from src.patterns import BLOCKED_PATTERNS, PII_PATTERNS, LEARNABLE_KEYWORDS

# ============== Output Models ==============

class ContentFilterOutput(BaseModel):
    """İçerik filtresi sonucu"""
    is_safe: bool
    reason: str = ""
    severity: str = "none"  # none/low/medium/high


class TopicValidationOutput(BaseModel):
    """Konu doğrulama sonucu"""
    is_valid: bool
    is_learnable: bool = True
    reason: str = ""


class PIIDetectionOutput(BaseModel):
    """PII tespit sonucu"""
    has_pii: bool
    pii_types: list[str] = []
    masked_text: str = ""

# ============== Input Guardrails ==============

def extract_text_from_input(input: str | list) -> str:
    """Input'u string'e çevirir."""
    if isinstance(input, str):
        return input
    
    if isinstance(input, list):
        parts = []
        for item in input:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                # content alanını al
                content = item.get("content", "")
                if isinstance(content, str):
                    parts.append(content)
                elif isinstance(content, list):
                    # Nested list durumu
                    for sub in content:
                        if isinstance(sub, str):
                            parts.append(sub)
                        elif isinstance(sub, dict):
                            parts.append(sub.get("text", str(sub)))
                        else:
                            parts.append(str(sub))
                else:
                    parts.append(str(content))
            else:
                # Pydantic model veya diğer objeler
                if hasattr(item, "content"):
                    content = item.content
                    if isinstance(content, str):
                        parts.append(content)
                    else:
                        parts.append(str(content))
                else:
                    parts.append(str(item))
        return " ".join(parts)
    
    return str(input)


@input_guardrail
async def content_filter_guardrail(
    ctx: RunContextWrapper[LearningContext],
    agent: Agent[LearningContext],
    input: str | list[TResponseInputItem],
) -> GuardrailFunctionOutput:
    """
    Zararlı veya uygunsuz içerik filtresi.
    
    Yasak kelimeler, tehlikeli talepler ve uygunsuz içerik kontrol edilir.
    Tripwire tetiklenirse InputGuardrailTripwireTriggered exception fırlatılır.
    """
    # Input'u string'e çevir
    text = extract_text_from_input(input)
    
    text_lower = text.lower()
    
    # Pattern kontrolü
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, text_lower, re.IGNORECASE):
            return GuardrailFunctionOutput(
                output_info=ContentFilterOutput(
                    is_safe=False,
                    reason="Güvenlik politikasına aykırı içerik tespit edildi",
                    severity="high",
                ),
                tripwire_triggered=True,  # Bu exception fırlatır
            )
    
    # Güvenli
    return GuardrailFunctionOutput(
        output_info=ContentFilterOutput(
            is_safe=True,
            reason="İçerik güvenli",
            severity="none",
        ),
        tripwire_triggered=False,
    )


@input_guardrail
async def topic_validator_guardrail(
    ctx: RunContextWrapper[LearningContext],
    agent: Agent[LearningContext],
    input: str | list[TResponseInputItem],
) -> GuardrailFunctionOutput:
    """
    Konu doğrulama guardrail'i.
    
    Öğrenilebilir ve uygun konuları kontrol eder.
    Çok kısa veya anlamsız girdileri reddeder.
    """
    text = extract_text_from_input(input)
    
    text_lower = text.lower()
    
    # Çok kısa girdi kontrolü
    if len(text.strip()) < 3:
        return GuardrailFunctionOutput(
            output_info=TopicValidationOutput(
                is_valid=False,
                is_learnable=False,
                reason="Lütfen daha detaylı bir mesaj yazın",
            ),
            tripwire_triggered=True,
        )
    
    # Öğrenilebilir konu kontrolü (basit keyword matching)
    is_learnable = any(keyword in text_lower for keyword in LEARNABLE_KEYWORDS)
    
    # Selamlama ve basit sorular için de geçerli kabul et
    greetings = ["merhaba", "selam", "hello", "hi", "hey", "günaydın", "iyi"]
    is_greeting = any(g in text_lower for g in greetings)
    
    return GuardrailFunctionOutput(
        output_info=TopicValidationOutput(
            is_valid=True,
            is_learnable=is_learnable or is_greeting or len(text) > 10,
            reason="Konu kabul edildi",
        ),
        tripwire_triggered=False,
    )


@input_guardrail
async def pii_protection_guardrail(
    ctx: RunContextWrapper[LearningContext],
    agent: Agent[LearningContext],
    input: str | list[TResponseInputItem],
) -> GuardrailFunctionOutput:
    """
    PII (Personally Identifiable Information) koruma guardrail'i.
    
    Kişisel bilgileri tespit eder ve uyarır.
    Tripwire tetiklemez, sadece bilgi verir.
    """
    text = extract_text_from_input(input)
    
    masked_text = text
    detected_pii: list[str] = []
    
    # PII pattern'lerini kontrol et ve maskele
    for pii_type, pattern in PII_PATTERNS.items():
        matches = re.findall(pattern, text)
        if matches:
            detected_pii.append(pii_type)
            # Maskeleme
            mask_map = {
                "email": "[EMAIL]",
                "phone": "[TELEFON]",
                "tc_kimlik": "[TC KİMLİK]",
                "credit_card": "[KART NO]",
            }
            masked_text = re.sub(pattern, mask_map.get(pii_type, "[GİZLİ]"), masked_text)
    
    has_pii = len(detected_pii) > 0
    
    # PII varsa uyar ama engelleme
    # Context'e not düş
    if has_pii and ctx.context:
        # Burada loglama yapılabilir
        pass
    
    return GuardrailFunctionOutput(
        output_info=PIIDetectionOutput(
            has_pii=has_pii,
            pii_types=detected_pii,
            masked_text=masked_text,
        ),
        tripwire_triggered=False,  # Engelleme yok
    )
