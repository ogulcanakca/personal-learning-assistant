"""
Content Agent - İçerik Üretici Ajan

Öğrenme materyallerini oluşturur ve sunar.
SDK Dokümanı: https://openai.github.io/openai-agents-python/ref/agent_output/
"""

from agents import Agent

from src.context import LearningContext
from src.tools.content_tools import (
    generate_flashcards,
    create_mind_map,
    generate_examples,
    save_notes,
    load_notes,
)
from src.guardrails.output_guardrails import (
    hallucination_check_guardrail,
    source_citation_guardrail,
    difficulty_limiter_guardrail,
)
from src.instructions import CONTENT_AGENT_INSTRUCTIONS, CONTENT_AGENT_NAME
from src.config import get_model


content_agent: Agent[LearningContext] = Agent[LearningContext](
    name=CONTENT_AGENT_NAME,
    model=get_model(),  # gpt-4o-mini
    instructions=CONTENT_AGENT_INSTRUCTIONS,
    tools=[
        generate_flashcards,
        create_mind_map,
        generate_examples,
        save_notes,
        load_notes,
    ],
    output_guardrails=[
        hallucination_check_guardrail,
        source_citation_guardrail,
        difficulty_limiter_guardrail,
    ],
)
