"""
Curriculum Agent - Müfredat Planlayıcı Ajan

Öğrenme yol haritası oluşturur.
SDK Dokümanı: https://openai.github.io/openai-agents-python/ref/agent_output/
"""

from agents import Agent

from src.context import LearningContext
from src.tools.curriculum_tools import create_curriculum, search_learning_resources
from src.guardrails.output_guardrails import (
    hallucination_check_guardrail,
    source_citation_guardrail,
)
from src.instructions import CURRICULUM_AGENT_INSTRUCTIONS, CURRICULUM_AGENT_NAME
from src.config import get_model


curriculum_agent: Agent[LearningContext] = Agent[LearningContext](
    name=CURRICULUM_AGENT_NAME,
    model=get_model(),  # gpt-4o-mini
    instructions=CURRICULUM_AGENT_INSTRUCTIONS,
    tools=[
        create_curriculum,
        search_learning_resources,
    ],
    output_guardrails=[
        hallucination_check_guardrail,
        source_citation_guardrail,
    ],

)
