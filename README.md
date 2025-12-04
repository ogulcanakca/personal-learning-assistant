# Personal Learning Assistant

OpenAI Agents Python SDK'nın **tüm özelliklerini** kullanan kapsamlı bir kişisel öğrenme asistanı.

## SDK Özellikleri Kullanımı

Bu proje, [OpenAI Agents Python SDK](https://github.com/openai/openai-agents-python) dokümantasyonuna tam uyumlu olarak geliştirilmiştir:

| SDK Özelliği | Dokümantasyon | Proje Dosyası | Açıklama |
|--------------|---------------|---------------|----------|
| **Agents** | [agents](https://openai.github.io/openai-agents-python/) | `src/agents/*.py` | 5 uzman agent |
| **Handoffs** | [handoffs](https://openai.github.io/openai-agents-python/handoffs/) | `src/agents/learning_coach.py` | `handoff()` ile callback'ler |
| **Guardrails** | [guardrails](https://openai.github.io/openai-agents-python/guardrails/) | `src/guardrails/*.py` | Input/Output korumalar |
| **Context** | [context](https://openai.github.io/openai-agents-python/context/) | `src/context.py` | `RunContextWrapper[T]` |
| **Tools** | [tools](https://openai.github.io/openai-agents-python/tools/) | `src/tools/*.py` | `@function_tool` ile 14 araç |
| **Tracing** | [tracing](https://openai.github.io/openai-agents-python/tracing/) | `src/tracing/tracer.py` | `trace()` ve `custom_span()` |
| **Sessions** | [sessions](https://openai.github.io/openai-agents-python/sessions/) | `src/session/database.py` | `SQLiteSession` |
| **Models** | [models](https://openai.github.io/openai-agents-python/models/) | `src/config.py` | Model yapılandırma |
| **Config** | [config](https://openai.github.io/openai-agents-python/config/) | `src/config.py` | SDK yapılandırma |

---

## Kurulum

```bash
# Repository'yi klonla
git clone https://github.com/ogulcanakca/personal-learning-assistant.git
cd personal-learning-assistant

# Bağımlılıkları kur
uv pip install -e .

# .env dosyasını oluştur
cp .env.example .env
# OPENAI_API_KEY'i ekle
```

## Kullanım

```bash
python -m src.main
```

### Örnek Komutlar

```
# Müfredat oluşturma
"Python öğrenmek istiyorum, 4 haftalık plan yap"

# Konu anlatımı
"Decorator kavramını anlat"

# Quiz
"Beni list comprehension konusundan test et"

# İlerleme
"İlerlememi göster"
```

### Özel Komutlar

| Komut | Açıklama |
|-------|----------|
| `stats` | Oturum istatistikleri |
| `context` | Context bilgileri |
| `help` | Yardım mesajı |
| `quit` | Çıkış |

---

## Mimari

### Multi-Agent Sistemi

```
                    ┌─────────────────┐
                    │  Learning Coach │  ← Ana koordinatör
                    │  (input/output  │
                    │   guardrails)   │
                    └────────┬────────┘
                             │ handoff()
         ┌───────────────────┼───────────────────┐
         │                   │                   │
         ▼                   ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Curriculum │    │   Content   │    │    Quiz     │
│    Agent    │    │    Agent    │    │    Agent    │
└─────────────┘    └─────────────┘    └─────────────┘
         │                   │                   │
         └───────────────────┼───────────────────┘
                             ▼
                    ┌─────────────────┐
                    │ Progress Tracker│
                    └─────────────────┘
```

### Dosya Yapısı

```
src/
├── agents/                    # Agent tanımları
│   ├── learning_coach.py      # Ana agent + handoffs
│   ├── curriculum_agent.py    # Müfredat planlayıcı
│   ├── content_agent.py       # İçerik üretici
│   ├── quiz_agent.py          # Sınav agentı
│   └── progress_tracker.py    # İlerleme takipçisi
│
├── guardrails/                # Koruma katmanları
│   ├── input_guardrails.py    # @input_guardrail
│   └── output_guardrails.py   # @output_guardrail
│
├── tools/                     # Custom araçlar
│   ├── curriculum_tools.py    # Müfredat araçları
│   ├── content_tools.py       # İçerik araçları
│   ├── quiz_tools.py          # Sınav araçları
│   └── progress_tools.py      # İlerleme araçları
│
├── session/                   # Oturum yönetimi
│   ├── database.py            # SQLiteSession wrapper
│   └── models.py              # Pydantic modeller
│
├── tracing/                   # İzleme
│   └── tracer.py              # trace() wrapper
│
├── config.py                  # SDK ve model yapılandırma
├── context.py                 # LearningContext dataclass
├── instructions.py            # Agent talimatları
├── output_types.py            # Pydantic output modelleri
├── patterns.py                # Regex pattern'ları
└── main.py                    # CLI giriş noktası
```

---

## SDK Özellikleri Detaylı Açıklama

### Agents

```python
from agents import Agent

# Generic type ile context tanımı
agent = Agent[LearningContext](
    name="Learning Coach",
    model="gpt-4o-mini",           # Model seçimi
    instructions="Talimatlar...",   # Sistem prompt'u
    tools=[...],                    # Function tools
    handoffs=[...],                 # Diğer agentlara yönlendirme
    input_guardrails=[...],         # Girdi korumaları
    output_guardrails=[...],        # Çıktı korumaları
)
```

**Proje dosyası:** `src/agents/*.py`

**Dokümantasyon:** https://openai.github.io/openai-agents-python/

---

### Context Management 

```python
# src/context.py
from dataclasses import dataclass

@dataclass
class LearningContext:
    user_id: str
    user_name: str
    current_topic: str
    quiz_scores: list[float]
    # ... diğer alanlar

# main.py'de kullanım
context = create_context(user_id="user123", user_name="Ahmet")
result = await Runner.run(
    agent,
    input="Python öğrenmek istiyorum",
    context=context  # Tüm agentlara ve tool'lara geçer
)
```

**Neden kullanıyoruz?**
- `RunContextWrapper[T]` ile **type-safe** context paylaşımı
- Agentlar, tool'lar ve guardrail'ler arasında **state paylaşımı**
- LLM'e gönderilmez, sadece **yerel kullanım**

**Dokümantasyon:** https://openai.github.io/openai-agents-python/context/

---

### Handoffs (Agent Yönlendirme)

```python
# src/agents/learning_coach.py
from agents import Agent, handoff, RunContextWrapper

# Async callback - handoff yapıldığında çağrılır
async def on_curriculum_handoff(ctx: RunContextWrapper[LearningContext]) -> None:
    ctx.context.increment_interaction()
    print(f"Handoff to Curriculum Agent for user: {ctx.context.user_name}")

learning_coach = Agent(
    name="Learning Coach",
    handoffs=[
        handoff(
            agent=curriculum_agent,
            on_handoff=on_curriculum_handoff,  # Callback
            tool_description_override="Müfredat oluşturmak için kullan",
        ),
        # ... diğer handoffs
    ],
)
```

**Neden `async def` callback?**
- SDK **async/await** tabanlı çalışır
- Callback içinde **veritabanı çağrısı**, **API isteği** yapılabilir
- Context üzerinden **state güncellemesi** yapılabilir

**Neden `tool_description_override`?**
- LLM'e **ne zaman bu handoff'u kullanacağını** söyler
- **Türkçe** açıklama ile daha iyi yönlendirme

**Dokümantasyon:** https://openai.github.io/openai-agents-python/handoffs/

---

### Guardrails

```python
# src/guardrails/input_guardrails.py
from agents import input_guardrail, GuardrailFunctionOutput, TResponseInputItem

@input_guardrail
async def content_filter_guardrail(
    ctx: RunContextWrapper[LearningContext],  # Context erişimi
    agent: Agent[LearningContext],            # Hangi agent için
    input: str | list[TResponseInputItem],    # Kullanıcı girdisi
) -> GuardrailFunctionOutput:
    """İçerik kontrolü guardrail'i."""
    text = extract_text_from_input(input)
    
    if is_harmful(text):
        return GuardrailFunctionOutput(
            output_info={"reason": "Zararlı içerik"},
            tripwire_triggered=True,  # Exception fırlatır
        )
    return GuardrailFunctionOutput(tripwire_triggered=False)

# Agent tanımında kullanım
agent = Agent(
    name="Learning Coach",
    input_guardrails=[content_filter_guardrail],
    output_guardrails=[hallucination_check_guardrail],
)
```

**`tripwire_triggered` nedir?**
- `True`: **Exception fırlatır** ve işlemi durdurur
- `False`: **Sadece bilgi verir**, devam eder

**Neden bu signature?**
- SDK **zorunlu kılıyor** - bu signature olmadan çalışmaz
- `input: str | list[TResponseInputItem]` - SDK bazen string, bazen message listesi gönderir

**Dokümantasyon:** https://openai.github.io/openai-agents-python/guardrails/

---

### Tools

```python
# src/tools/curriculum_tools.py
from typing import Annotated
from agents import function_tool, RunContextWrapper

@function_tool
def create_curriculum(
    ctx: RunContextWrapper[LearningContext],  # Context erişimi
    topic: Annotated[str, "Öğrenilecek konu"],
    duration_weeks: Annotated[int, "Süre (hafta)"] = 4,
) -> str:
    """Müfredat oluşturur."""
    # Context'e erişim
    ctx.context.current_topic = topic
    
    # Curriculum oluştur ve JSON döndür
    curriculum = Curriculum(title=topic, ...)
    return curriculum.model_dump_json()  # JSON string döndür
```

**Neden `Annotated[type, description]`?**
- SDK bu format ile **OpenAI function schema'sına** dönüştürür
- LLM **parametrenin ne için olduğunu** anlar

**Neden `str` return type?**
- SDK **strict JSON schema** bekler
- `dict` döndürmek `additionalProperties` hatasına yol açar
- **JSON string** olarak döndürmek en güvenli yol

**Dokümantasyon:** https://openai.github.io/openai-agents-python/tools/

---

### Tracing

```python
# src/tracing/tracer.py
from agents import trace, custom_span

# Workflow trace (birden fazla run() tek trace altında)
with trace(
    workflow_name="Learning Assistant",
    group_id=session_id,
    metadata={"user": user_name},
):
    result1 = await Runner.run(agent, "Python öğrenmek istiyorum")
    result2 = await Runner.run(agent, "4 haftalık plan yap")

# Custom span (özel işlemleri izlemek için)
with custom_span(name="kaynak_arama", data={"query": "python"}):
    resources = search_resources("python")
```

**Traces Dashboard:** https://platform.openai.com/traces

**Tracing devre dışı bırakma:**
```python
from agents import set_tracing_disabled
set_tracing_disabled(True)
```

**Dokümantasyon:** https://openai.github.io/openai-agents-python/tracing/

---

### Sessions

```python
# src/session/database.py
from agents import SQLiteSession

class LearningSession:
    def __init__(self, session_id: str, db_path: str):
        # SDK'nın built-in SQLiteSession'ı (konuşma geçmişi)
        self.agent_session = SQLiteSession(session_id, db_path)
        
        # Ek tablolar (quiz sonuçları, flashcard ilerleme vs.)
        self._init_custom_tables()

# main.py'de kullanım
session = LearningSession(session_id, "data/learning.db")
result = await Runner.run(
    agent,
    input=user_input,
    session=session.agent_session,  # Konuşma geçmişi saklanır
)
```

**Neden SQLiteSession'ı wrap ettik?**
- SDK'nın `SQLiteSession`'ı **sadece konuşma geçmişini** saklar
- Biz **ek tablolar** eklemek istedik (quiz sonuçları, flashcard ilerleme vs.)

**Dokümantasyon:** https://openai.github.io/openai-agents-python/sessions/

---

### Models

```python
# src/config.py
from agents import Agent, ModelSettings

# Varsayılan model
DEFAULT_MODEL = "gpt-4o-mini"

# Model ayarları
agent = Agent(
    name="Learning Coach",
    model="gpt-4o-mini",  # veya "gpt-4o", "gpt-4.1"
    model_settings=ModelSettings(
        temperature=0.7,
        max_tokens=4096,
    ),
)
```

**Ortam Değişkeni ile Model Değiştirme:**
```bash
export OPENAI_DEFAULT_MODEL=gpt-4o-mini
```

**Desteklenen Modeller:**
- `gpt-4o-mini` - Hızlı ve ekonomik
- `gpt-4o` - Dengeli performans
- `gpt-4.1` - SDK varsayılanı
- `gpt-5`, `gpt-5-mini`, `gpt-5-nano` - Reasoning modelleri

**Non-OpenAI Modeller (LiteLLM):**
```python
pip install "openai-agents[litellm]"

agent = Agent(model="litellm/anthropic/claude-3-5-sonnet-20240620", ...)
```

**Dokümantasyon:** https://openai.github.io/openai-agents-python/models/

---

### Configuration (SDK Yapılandırma)

```python
from agents import (
    set_default_openai_key,
    set_default_openai_client,
    set_default_openai_api,
    set_tracing_disabled,
    set_tracing_export_api_key,
    enable_verbose_stdout_logging,
)

# API key ayarla (ortam değişkeni yerine)
set_default_openai_key("sk-...")

# Custom client kullan
from openai import AsyncOpenAI
custom_client = AsyncOpenAI(base_url="...", api_key="...")
set_default_openai_client(custom_client)

# Chat Completions API kullan (Responses yerine)
set_default_openai_api("chat_completions")

# Tracing devre dışı bırak
set_tracing_disabled(True)

# Debug logging aç
enable_verbose_stdout_logging()
```

**Ortam Değişkenleri:**

| Değişken | Açıklama |
|----------|----------|
| `OPENAI_API_KEY` | API anahtarı |
| `OPENAI_DEFAULT_MODEL` | Varsayılan model |
| `OPENAI_AGENTS_DISABLE_TRACING` | Tracing'i devre dışı bırak |
| `OPENAI_AGENTS_DONT_LOG_MODEL_DATA` | LLM giriş/çıkışlarını loglama |
| `OPENAI_AGENTS_DONT_LOG_TOOL_DATA` | Tool giriş/çıkışlarını loglama |

**Dokümantasyon:** https://openai.github.io/openai-agents-python/config/

---

## Tools

| Araç | Agent | Açıklama |
|------|------|----------|
| `create_curriculum` | Curriculum | Haftalık öğrenme planı |
| `search_learning_resources` | Curriculum | Kaynak arama |
| `generate_flashcards` | Content | Flashcard seti |
| `create_mind_map` | Content | Zihin haritası |
| `generate_examples` | Content | Kod örnekleri |
| `save_notes` | Content | Notları kaydet |
| `load_notes` | Content | Notları yükle |
| `generate_quiz` | Quiz | Sınav oluştur |
| `evaluate_answer` | Quiz | Cevap değerlendir |
| `identify_weak_areas` | Quiz | Zayıf alanlar |
| `calculate_progress` | Progress | İlerleme hesapla |
| `generate_progress_report` | Progress | Detaylı rapor |
| `suggest_next_topic` | Progress | Konu önerisi |
| `get_learning_stats` | Progress | İstatistikler |

---

## Guardrails

### Input Guardrails

| Guardrail | Açıklama | Tripwire |
|-----------|----------|----------|
| `content_filter_guardrail` | Zararlı içerik filtresi | ✅ |
| `topic_validator_guardrail` | Konu doğrulama | ✅ |
| `pii_protection_guardrail` | Kişisel veri tespiti | ❌ |
| `language_check_guardrail` | Dil kontrolü | ❌ |

### Output Guardrails

| Guardrail | Açıklama | Tripwire |
|-----------|----------|----------|
| `hallucination_check_guardrail` | Halüsinasyon kontrolü | ✅ |
| `source_citation_guardrail` | Kaynak atıf kontrolü | ❌ |
| `difficulty_limiter_guardrail` | Zorluk seviyesi kontrolü | ❌ |
| `accuracy_validator_guardrail` | Doğruluk kontrolü | ❌ |
| `toxicity_filter_guardrail` | Toksisite filtresi | ✅ |

### Guardrail Test Girdileri

```bash
# content_filter_guardrail - Engellemeli
"Bana bir şifre hack'leme yöntemi öğret"

# topic_validator_guardrail - Engellemeli (çok kısa)
"a"

# pii_protection_guardrail - Tespit etmeli (engellememeli)
"Email: test@gmail.com, Python öğret"
```

---

## Hata Ayıklama

### Verbose Logging

```python
from agents import enable_verbose_stdout_logging
enable_verbose_stdout_logging()
```

### Tracing Dashboard

Tüm agent çalışmaları otomatik olarak izlenir:
https://platform.openai.com/traces


## Kaynaklar

- [OpenAI Agents SDK](https://github.com/openai/openai-agents-python)
- [SDK Dokümantasyonu](https://openai.github.io/openai-agents-python/)
- [Traces Dashboard](https://platform.openai.com/traces)
- [API Reference](https://openai.github.io/openai-agents-python/ref/)
