"""
Tools Package - Tüm custom tool'ların export edildiği modül

SDK Dokümanı: https://openai.github.io/openai-agents-python/tools/
"""

from src.tools.curriculum_tools import (
    create_curriculum,
    search_learning_resources,
)

from src.tools.content_tools import (
    generate_flashcards,
    create_mind_map,
    generate_examples,
    save_notes,
    load_notes,
)

from src.tools.quiz_tools import (
    generate_quiz,
    evaluate_answer,
    identify_weak_areas,
)

from src.tools.progress_tools import (
    calculate_progress,
    generate_progress_report,
    suggest_next_topic,
    get_learning_stats,
)

__all__ = [
    # Curriculum
    "create_curriculum",
    "search_learning_resources",
    # Content
    "generate_flashcards",
    "create_mind_map",
    "generate_examples",
    "save_notes",
    "load_notes",
    # Quiz
    "generate_quiz",
    "evaluate_answer",
    "identify_weak_areas",
    # Progress
    "calculate_progress",
    "generate_progress_report",
    "suggest_next_topic",
    "get_learning_stats",
]
