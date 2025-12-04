"""
Quiz Agent - Sınav ve Değerlendirme Ajanı

Öğrenmeyi test eder ve geri bildirim sağlar.
SDK Dokümanı: https://openai.github.io/openai-agents-python/ref/agent_output/
"""

from agents import Agent

from src.context import LearningContext
from src.tools.quiz_tools import (
    generate_quiz,
    evaluate_answer,
    identify_weak_areas,
)
from src.guardrails.output_guardrails import (
    hallucination_check_guardrail,
)
from src.instructions import QUIZ_AGENT_INSTRUCTIONS, QUIZ_AGENT_NAME
from src.config import get_model


quiz_agent: Agent[LearningContext] = Agent[LearningContext](
    name=QUIZ_AGENT_NAME,
    model=get_model(),  # gpt-4o-mini
    instructions=QUIZ_AGENT_INSTRUCTIONS,
    tools=[
        generate_quiz,
        evaluate_answer,
        identify_weak_areas,
    ],
    output_guardrails=[
        hallucination_check_guardrail,
    ],
)
