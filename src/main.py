"""
Learning Assistant - Ana Giriş Noktası

Kişisel Öğrenme Asistanı uygulamasının ana modülü.
OpenAI Agents SDK'nın tüm özelliklerini kullanır.

SDK Özellikleri:
- Agents & Handoffs
- Context Management
- Guardrails (Input/Output)
- Structured Output
- Sessions (SQLite)
- Tracing
"""

import asyncio
import os
import uuid
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.markdown import Markdown
from rich.table import Table

from agents import Runner, trace

from src.context import LearningContext, create_context
from src.agents.learning_coach import create_learning_coach
from src.agents.curriculum_agent import curriculum_agent
from src.agents.content_agent import content_agent
from src.agents.quiz_agent import quiz_agent
from src.agents.progress_tracker import progress_tracker

from src.session.database import LearningSession
from src.tracing.tracer import setup_tracing, get_tracer

# .env dosyasını yükle
load_dotenv()

# Rich console
console = Console()


class LearningAssistant:
    """
    Kişisel Öğrenme Asistanı ana sınıfı.
    
    SDK Özellikleri:
    - Multi-agent handoffs
    - Context management (LearningContext)
    - Input/Output guardrails
    - Structured output (Pydantic models)
    - SQLite session
    - Built-in tracing
    """
    
    def __init__(
        self,
        session_id: str | None = None,
        user_name: str = "Öğrenci",
        user_level: str = "beginner",
        db_path: str = "data/learning_assistant.db",
    ):
        self.session_id = session_id or f"session_{uuid.uuid4().hex[:8]}"
        
        # Dizinleri oluştur
        Path("data").mkdir(exist_ok=True)
        
        # Context oluştur
        self.context = create_context(
            user_id=self.session_id,
            user_name=user_name,
            user_level=user_level,
            session_id=self.session_id,
        )
        
        # Session oluştur
        self.session = LearningSession(self.session_id, db_path)
        
        # Tracer kur
        self.tracer = setup_tracing(
            session_id=self.session_id,
            workflow_name="Learning Assistant",
        )
        
        # Learning Coach'u handoff'larla oluştur
        self.learning_coach = create_learning_coach(
            curriculum_agent=curriculum_agent,
            content_agent=content_agent,
            quiz_agent=quiz_agent,
            progress_tracker=progress_tracker,
        )
    
    async def run(self, user_input: str) -> str:
        """
        Kullanıcı girdisini işler ve yanıt döndürür.
        
        SDK'nın trace() fonksiyonunu kullanarak tüm işlemi izler.
        Context, tüm ajanlar ve tool'lar tarafından paylaşılır.
        """
        self.context.increment_interaction()
        
        try:
            # SDK'nın built-in trace() fonksiyonunu kullan
            # Bu, Traces dashboard'da görünür: https://platform.openai.com/traces
            with trace(
                workflow_name="Learning Assistant",
                group_id=self.session_id,
                metadata={
                    "user": self.context.user_name,
                    "level": self.context.user_level,
                    "interaction": str(self.context.total_interactions),
                },
            ):
                # Runner.run() ile context'i geç
                result = await Runner.run(
                    self.learning_coach,
                    input=user_input,
                    context=self.context,  # Context tüm ajanlar tarafından erişilebilir
                    session=self.session.agent_session,
                )
                
                output = result.final_output
                
                # Structured output ise string'e çevir
                if hasattr(output, 'model_dump'):
                    # Pydantic model - message alanını al veya tüm modeli formatla
                    if hasattr(output, 'message'):
                        output = output.message
                    else:
                        output = output.model_dump_json(indent=2)
                elif isinstance(output, dict):
                    import json
                    output = json.dumps(output, indent=2, ensure_ascii=False)
                elif isinstance(output, list):
                    import json
                    output = json.dumps(output, indent=2, ensure_ascii=False)
                elif not isinstance(output, str):
                    output = str(output)
                
                # Tracer'a logla
                if self.tracer:
                    self.tracer.log_agent_used(self.learning_coach.name)
                
                return output
                
        except Exception as e:
            error_msg = str(e)
            console.print(f"[red]Hata: {error_msg}[/red]")
            return f"❌ Bir hata oluştu: {error_msg}"
    
    def run_sync(self, user_input: str) -> str:
        """Senkron çalıştırma wrapper'ı."""
        return asyncio.run(self.run(user_input))
    
    def get_context_summary(self) -> dict:
        """Context özetini döndürür."""
        return self.context.to_summary()


def print_welcome():
    """Hoş geldin mesajı yazdırır."""
    welcome_text = """
# 🎓 Kişisel Öğrenme Asistanı

Merhaba! Ben senin kişisel öğrenme asistanınım.

## Yapabileceklerim:
- 📚 **Müfredat Oluşturma**: Öğrenmek istediğin konu için plan hazırlarım
- 📖 **Konu Anlatımı**: Herhangi bir konuyu detaylı açıklarım
- 🃏 **Flashcard**: Öğrenme kartları oluştururum
- 📝 **Quiz**: Bilgini test ederim
- 📊 **İlerleme Takibi**: Gelişimini gösteririm

## Örnek Komutlar:
- "Python öğrenmek istiyorum, 4 haftalık plan yap"
- "Decorator kavramını anlat"
- "Beni list comprehension konusundan test et"
- "İlerlememi göster"

## Özel Komutlar:
- `stats` - Oturum istatistikleri
- `context` - Context bilgileri
- `help` - Bu yardım mesajı
- `quit` - Çıkış

---
Başlamak için ne öğrenmek istediğini söyle! 🚀
    """
    
    console.print(Panel(
        Markdown(welcome_text),
        title="🎓 Learning Assistant",
        border_style="blue",
    ))


def print_response(response: str):
    """Yanıtı formatlanmış şekilde yazdırır."""
    console.print()
    console.print(Panel(
        Markdown(response),
        title="🤖 Asistan",
        border_style="green",
    ))
    console.print()


def print_stats(assistant: LearningAssistant):
    """Oturum istatistiklerini yazdırır."""
    ctx = assistant.context
    
    table = Table(title="📊 Oturum İstatistikleri")
    table.add_column("Metrik", style="cyan")
    table.add_column("Değer", style="green")
    
    table.add_row("Oturum ID", assistant.session_id)
    table.add_row("Kullanıcı", ctx.user_name)
    table.add_row("Seviye", ctx.user_level)
    table.add_row("Etkileşim", str(ctx.total_interactions))
    table.add_row("Ortalama Quiz", f"{ctx.get_average_score():.1f}%")
    table.add_row("Tamamlanan Konu", str(len(ctx.completed_topics)))
    table.add_row("Token Kullanımı", str(ctx.tokens_used))
    table.add_row("Tahmini Maliyet", f"${ctx.estimated_cost:.4f}")
    
    console.print(table)
    
    if assistant.tracer:
        assistant.tracer.print_summary()


def print_context(assistant: LearningAssistant):
    """Context bilgilerini yazdırır."""
    import json
    summary = assistant.get_context_summary()
    console.print(Panel(
        json.dumps(summary, indent=2, ensure_ascii=False),
        title="📋 Context",
        border_style="yellow",
    ))


def main():
    """Ana CLI fonksiyonu."""
    
    # API anahtarı kontrolü
    if not os.getenv("OPENAI_API_KEY"):
        console.print("[red]❌ OPENAI_API_KEY environment variable bulunamadı![/red]")
        console.print("Lütfen .env dosyasına veya environment'a ekleyin.")
        return
    
    # Hoş geldin mesajı
    print_welcome()
    
    # Kullanıcı bilgileri
    user_name = Prompt.ask("📝 Adınız", default="Öğrenci")
    user_level = Prompt.ask(
        "📊 Seviyeniz",
        choices=["beginner", "intermediate", "advanced"],
        default="beginner",
    )
    
    # Session ID
    session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    # Asistan oluştur
    console.print(f"\n[cyan]🔧 Oturum başlatılıyor: {session_id}[/cyan]")
    assistant = LearningAssistant(
        session_id=session_id,
        user_name=user_name,
        user_level=user_level,
    )
    console.print("[green]✅ Asistan hazır![/green]\n")
    
    # Ana döngü
    while True:
        try:
            user_input = Prompt.ask("[bold cyan]Sen[/bold cyan]")
            
            # Özel komutlar
            cmd = user_input.lower().strip()
            
            if cmd in ["çıkış", "exit", "quit", "q"]:
                print_stats(assistant)
                console.print("\n[yellow]👋 Görüşmek üzere! Öğrenmeye devam et![/yellow]")
                break
            
            if cmd in ["stats", "istatistik", "istatistikler"]:
                print_stats(assistant)
                continue
            
            if cmd in ["context", "bağlam"]:
                print_context(assistant)
                continue
            
            if cmd in ["help", "yardım", "?"]:
                print_welcome()
                continue
            
            if not user_input.strip():
                continue
            
            # Asistanı çalıştır
            console.print("\n[dim]🤔 Düşünüyorum...[/dim]")
            response = assistant.run_sync(user_input)
            print_response(response)
            
        except KeyboardInterrupt:
            print_stats(assistant)
            console.print("\n\n[yellow]👋 Görüşmek üzere![/yellow]")
            break
        except Exception as e:
            console.print(f"\n[red]❌ Hata: {e}[/red]")


if __name__ == "__main__":
    main()
