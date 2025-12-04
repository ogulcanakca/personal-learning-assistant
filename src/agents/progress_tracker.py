"""
Progress Tracker Agent - İlerleme Takip Ajanı

Öğrenme analitiği ve raporlama sağlar.
SDK Dokümanı: https://openai.github.io/openai-agents-python/ref/agent_output/
"""

from agents import Agent

from src.context import LearningContext
from src.tools.progress_tools import (
    calculate_progress,
    generate_progress_report,
    suggest_next_topic,
    get_learning_stats,
)
from src.guardrails.output_guardrails import (
    hallucination_check_guardrail,
)
from src.instructions import PROGRESS_TRACKER_INSTRUCTIONS, PROGRESS_TRACKER_NAME
from src.config import get_model


progress_tracker: Agent[LearningContext] = Agent[LearningContext](
    name=PROGRESS_TRACKER_NAME,
    model=get_model(),  # gpt-4o-mini
    instructions=PROGRESS_TRACKER_INSTRUCTIONS,
    tools=[
        calculate_progress,
        generate_progress_report,
        suggest_next_topic,
        get_learning_stats,
    ],
    output_guardrails=[
        hallucination_check_guardrail,
    ],
)
