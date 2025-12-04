"""
Learning Coach Agent - Ana Koordinatör Ajan

Sistemin beyni. Kullanıcıyla ilk temas noktası.
Diğer tüm ajanları koordine eder.

SDK Dokümanı: https://openai.github.io/openai-agents-python/handoffs/
"""

from agents import Agent, handoff, RunContextWrapper
from src.context import LearningContext
from src.instructions import LEARNING_COACH_INSTRUCTIONS, LEARNING_COACH_NAME
from src.config import get_model

# Handoff callback'leri
async def on_curriculum_handoff(ctx: RunContextWrapper[LearningContext]) -> None:
    """Curriculum Agent'a handoff yapıldığında çağrılır."""
    if ctx.context:
        ctx.context.increment_interaction()
        print(f"[Handoff] → Curriculum Agent (user: {ctx.context.user_name})")


async def on_content_handoff(ctx: RunContextWrapper[LearningContext]) -> None:
    """Content Agent'a handoff yapıldığında çağrılır."""
    if ctx.context:
        ctx.context.increment_interaction()
        print(f"[Handoff] → Content Agent (topic: {ctx.context.current_topic})")


async def on_quiz_handoff(ctx: RunContextWrapper[LearningContext]) -> None:
    """Quiz Agent'a handoff yapıldığında çağrılır."""
    if ctx.context:
        ctx.context.increment_interaction()
        print(f"[Handoff] → Quiz Agent")


async def on_progress_handoff(ctx: RunContextWrapper[LearningContext]) -> None:
    """Progress Tracker'a handoff yapıldığında çağrılır."""
    if ctx.context:
        ctx.context.increment_interaction()
        print(f"[Handoff] → Progress Tracker")

def create_learning_coach(
    curriculum_agent: Agent | None = None,
    content_agent: Agent | None = None,
    quiz_agent: Agent | None = None,
    progress_tracker: Agent | None = None,
) -> Agent[LearningContext]:
    """
    Learning Coach ajanını oluşturur.
    
    Args:
        curriculum_agent: Müfredat planlayıcı ajan
        content_agent: İçerik üretici ajan
        quiz_agent: Sınav ajanı
        progress_tracker: İlerleme takip ajanı
    
    Returns:
        Yapılandırılmış Learning Coach ajanı
    """
    from src.guardrails.input_guardrails import (
        content_filter_guardrail,
        topic_validator_guardrail,
        pii_protection_guardrail,
    )
    from src.guardrails.output_guardrails import (
        hallucination_check_guardrail,
    )
    
    # Handoff listesi oluştur
    handoffs = []
    
    if curriculum_agent:
        handoffs.append(
            handoff(
                agent=curriculum_agent,
                on_handoff=on_curriculum_handoff,
                tool_description_override="Öğrenci için müfredat ve öğrenme planı oluşturmak istediğinde kullan",
            )
        )
    
    if content_agent:
        handoffs.append(
            handoff(
                agent=content_agent,
                on_handoff=on_content_handoff,
                tool_description_override="Bir konuyu anlatmak, açıklamak veya öğretmek istediğinde kullan",
            )
        )
    
    if quiz_agent:
        handoffs.append(
            handoff(
                agent=quiz_agent,
                on_handoff=on_quiz_handoff,
                tool_description_override="Öğrenciyi test etmek, quiz oluşturmak veya değerlendirmek için kullan",
            )
        )
    
    if progress_tracker:
        handoffs.append(
            handoff(
                agent=progress_tracker,
                on_handoff=on_progress_handoff,
                tool_description_override="Öğrencinin ilerlemesini, istatistiklerini veya raporunu göstermek için kullan",
            )
        )
    
    return Agent[LearningContext](
        name=LEARNING_COACH_NAME,
        model=get_model(),  # gpt-4o-mini varsayılan
        instructions=LEARNING_COACH_INSTRUCTIONS,
        handoffs=handoffs,
        input_guardrails=[
            content_filter_guardrail,
            topic_validator_guardrail,
            pii_protection_guardrail,
        ],
        output_guardrails=[
            hallucination_check_guardrail,
        ],
    )

learning_coach = Agent[LearningContext](
    name="Learning Coach",
    model=get_model(),
    instructions=LEARNING_COACH_INSTRUCTIONS,
)
