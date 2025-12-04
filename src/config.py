"""
Configuration - Uygulama yapılandırması

Model seçimi, limitler ve diğer ayarlar.

SDK Dokümanı: https://openai.github.io/openai-agents-python/config/
"""

import os
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from openai import AsyncOpenAI


@dataclass
class ModelConfig:
    """Model yapılandırması"""
    
    # Ana model - rate limit'e takılmamak için gpt-4o-mini öneriliyor
    # gpt-4o-mini: 60,000 TPM, 3 RPM
    # gpt-4.1: 10,000 TPM, 3 RPM (çok düşük!)
    DEFAULT_MODEL: str = "gpt-4o-mini"
    
    # Kritik kararlar için daha güçlü model (opsiyonel)
    ADVANCED_MODEL: str = "gpt-4o"
    
    # Embedding modeli
    EMBEDDING_MODEL: str = "text-embedding-3-small"


@dataclass
class RateLimitConfig:
    """Rate limit yapılandırması"""
    
    # İstekler arası minimum bekleme (saniye)
    MIN_REQUEST_DELAY: float = 0.5
    
    # Retry sayısı
    MAX_RETRIES: int = 3
    
    # Retry bekleme süresi (saniye)
    RETRY_DELAY: float = 5.0


@dataclass
class AppConfig:
    """Uygulama yapılandırması"""
    
    # Veritabanı
    DB_PATH: str = "data/learning_assistant.db"
    
    # Notlar dizini
    NOTES_DIR: str = "data/notes"
    
    # Tracing
    TRACING_ENABLED: bool = True
    
    # MCP
    MCP_ENABLED: bool = False


# Global config instances
MODEL_CONFIG = ModelConfig()
RATE_LIMIT_CONFIG = RateLimitConfig()
APP_CONFIG = AppConfig()


def get_model() -> str:
    """
    Kullanılacak modeli döndürür.
    
    Environment variable ile override edilebilir:
    OPENAI_MODEL=gpt-4o python -m src.main
    """
    return os.getenv("OPENAI_MODEL", MODEL_CONFIG.DEFAULT_MODEL)


def get_advanced_model() -> str:
    """Kritik kararlar için model döndürür."""
    return os.getenv("OPENAI_ADVANCED_MODEL", MODEL_CONFIG.ADVANCED_MODEL)


# ============== SDK Configuration Functions ==============

def configure_sdk(
    api_key: str | None = None,
    disable_tracing: bool = False,
    verbose_logging: bool = False,
) -> None:
    """
    OpenAI Agents SDK'yı yapılandırır.
    
    Args:
        api_key: OpenAI API anahtarı (None ise OPENAI_API_KEY env var kullanılır)
        disable_tracing: Tracing'i devre dışı bırak
        verbose_logging: Debug logging'i aç
    
    Örnek:
        configure_sdk(
            api_key="sk-...",
            disable_tracing=True,
            verbose_logging=True,
        )
    """
    from agents import (
        set_default_openai_key,
        set_tracing_disabled,
        enable_verbose_stdout_logging,
    )
    
    # API key ayarla
    if api_key:
        set_default_openai_key(api_key)
    
    # Tracing ayarla
    if disable_tracing:
        set_tracing_disabled(True)
    
    # Verbose logging
    if verbose_logging:
        enable_verbose_stdout_logging()


def configure_custom_client(
    base_url: str,
    api_key: str,
    use_for_tracing: bool = False,
) -> None:
    """
    Custom OpenAI client yapılandırır.
    
    Non-OpenAI model provider'lar için kullanılır.
    
    Args:
        base_url: API base URL
        api_key: API anahtarı
        use_for_tracing: Bu client'ı tracing için de kullan
    
    Örnek:
        configure_custom_client(
            base_url="https://api.together.xyz/v1",
            api_key="...",
        )
    """
    from openai import AsyncOpenAI
    from agents import set_default_openai_client, set_default_openai_api
    
    client = AsyncOpenAI(base_url=base_url, api_key=api_key)
    set_default_openai_client(client, use_for_tracing=use_for_tracing)
    
    set_default_openai_api("chat_completions")


def configure_tracing(
    enabled: bool = True,
    api_key: str | None = None,
) -> None:
    """
    Tracing'i yapılandırır.
    
    Args:
        enabled: Tracing aktif mi
        api_key: Tracing için ayrı API key (opsiyonel)
    
    Örnek:
        # Tracing'i devre dışı bırak
        configure_tracing(enabled=False)
        
        # Ayrı API key ile tracing
        configure_tracing(api_key="sk-tracing-key")
    """
    from agents import set_tracing_disabled, set_tracing_export_api_key
    
    if not enabled:
        set_tracing_disabled(True)
    elif api_key:
        set_tracing_export_api_key(api_key)


def get_env_config() -> dict:
    """
    Ortam değişkenlerinden yapılandırmayı okur.
    
    Desteklenen değişkenler:
        - OPENAI_API_KEY: API anahtarı
        - OPENAI_MODEL: Varsayılan model
        - OPENAI_DEFAULT_MODEL: SDK varsayılan modeli
        - OPENAI_AGENTS_DISABLE_TRACING: Tracing devre dışı
        - OPENAI_AGENTS_DONT_LOG_MODEL_DATA: Model verilerini loglama
        - OPENAI_AGENTS_DONT_LOG_TOOL_DATA: Tool verilerini loglama
    """
    return {
        "api_key": os.getenv("OPENAI_API_KEY"),
        "model": os.getenv("OPENAI_MODEL", os.getenv("OPENAI_DEFAULT_MODEL", MODEL_CONFIG.DEFAULT_MODEL)),
        "tracing_disabled": os.getenv("OPENAI_AGENTS_DISABLE_TRACING", "0") == "1",
        "dont_log_model_data": os.getenv("OPENAI_AGENTS_DONT_LOG_MODEL_DATA", "0") == "1",
        "dont_log_tool_data": os.getenv("OPENAI_AGENTS_DONT_LOG_TOOL_DATA", "0") == "1",
    }

