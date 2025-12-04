"""
Learning Tracer - OpenAI Agents SDK Tracing Entegrasyonu

SDK'nın built-in tracing sistemini kullanır.
Doküman: https://openai.github.io/openai-agents-python/tracing/
"""

from datetime import datetime
from typing import Any
from dataclasses import dataclass, field

# SDK'nın built-in tracing fonksiyonları
from agents import trace, custom_span


@dataclass
class LearningTraceInfo:
    """Öğrenme oturumu trace bilgileri"""
    session_id: str
    workflow_name: str = "Learning Assistant"
    started_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    # Metrikler
    total_runs: int = 0
    total_tokens: int = 0
    total_cost: float = 0.0
    agents_used: list[str] = field(default_factory=list)
    tools_called: list[str] = field(default_factory=list)
    handoffs: list[dict[str, str]] = field(default_factory=list)
    
    def add_run(self):
        self.total_runs += 1
    
    def add_tokens(self, tokens: int, cost: float = 0.0):
        self.total_tokens += tokens
        self.total_cost += cost
    
    def add_agent(self, agent_name: str):
        if agent_name not in self.agents_used:
            self.agents_used.append(agent_name)
    
    def add_tool(self, tool_name: str):
        if tool_name not in self.tools_called:
            self.tools_called.append(tool_name)
    
    def add_handoff(self, from_agent: str, to_agent: str, reason: str = ""):
        self.handoffs.append({
            "from": from_agent,
            "to": to_agent,
            "reason": reason,
            "timestamp": datetime.now().isoformat(),
        })
    
    def get_summary(self) -> dict[str, Any]:
        return {
            "session_id": self.session_id,
            "workflow_name": self.workflow_name,
            "started_at": self.started_at,
            "total_runs": self.total_runs,
            "total_tokens": self.total_tokens,
            "total_cost_usd": self.total_cost,
            "agents_used": self.agents_used,
            "tools_called": self.tools_called,
            "handoffs_count": len(self.handoffs),
        }


class LearningTracer:
    """
    Öğrenme asistanı için trace wrapper.
    
    SDK'nın built-in trace() ve *_span() fonksiyonlarını kullanır.
    """
    
    def __init__(self, session_id: str, workflow_name: str = "Learning Assistant"):
        self.session_id = session_id
        self.workflow_name = workflow_name
        self.info = LearningTraceInfo(
            session_id=session_id,
            workflow_name=workflow_name,
        )
        self._current_trace = None
    
    def start_workflow_trace(self, name: str | None = None):
        """
        Yeni bir workflow trace başlatır.
        
        SDK'nın trace() fonksiyonunu context manager olarak kullanır.
        Multiple Runner.run() çağrıları tek trace altında toplanır.
        
        Örnek:
            tracer = LearningTracer("session_123")
            with tracer.start_workflow_trace("Müfredat Oluşturma"):
                result1 = await Runner.run(agent, "Python öğrenmek istiyorum")
                result2 = await Runner.run(agent, "4 haftalık plan yap")
        """
        trace_name = name or self.workflow_name
        self.info.add_run()
        return trace(
            workflow_name=trace_name,
            group_id=self.session_id,
            metadata={
                "session_id": self.session_id,
                "run_number": self.info.total_runs,
            },
        )
    
    def create_custom_span(self, name: str, data: dict[str, Any] | None = None):
        """
        Custom span oluşturur.
        
        SDK'nın custom_span() fonksiyonunu kullanır.
        Örneğin özel işlemleri izlemek için.
        
        Örnek:
            with tracer.create_custom_span("kaynak_arama", {"query": "python tutorial"}):
                results = search_resources("python tutorial")
        """
        return custom_span(
            name=name,
            data=data or {},
        )
    
    def log_agent_used(self, agent_name: str):
        """Kullanılan ajanı loglar."""
        self.info.add_agent(agent_name)
    
    def log_tool_called(self, tool_name: str):
        """Çağrılan tool'u loglar."""
        self.info.add_tool(tool_name)
    
    def log_handoff(self, from_agent: str, to_agent: str, reason: str = ""):
        """Handoff'u loglar."""
        self.info.add_handoff(from_agent, to_agent, reason)
    
    def log_tokens(self, tokens: int, cost: float = 0.0):
        """Token kullanımını loglar."""
        self.info.add_tokens(tokens, cost)
    
    def get_summary(self) -> dict[str, Any]:
        """Trace özetini döndürür."""
        return self.info.get_summary()
    
    def print_summary(self):
        """Trace özetini yazdırır."""
        summary = self.get_summary()
        print("\n" + "=" * 50)
        print("📊 TRACE SUMMARY")
        print("=" * 50)
        print(f"Session: {summary['session_id']}")
        print(f"Workflow: {summary['workflow_name']}")
        print(f"Runs: {summary['total_runs']}")
        print(f"Tokens: {summary['total_tokens']}")
        print(f"Cost: ${summary['total_cost_usd']:.4f}")
        print(f"Agents: {', '.join(summary['agents_used']) or 'None'}")
        print(f"Tools: {', '.join(summary['tools_called']) or 'None'}")
        print(f"Handoffs: {summary['handoffs_count']}")
        print("=" * 50 + "\n")


# Global tracer instance
_tracer: LearningTracer | None = None


def setup_tracing(
    session_id: str,
    workflow_name: str = "Learning Assistant",
) -> LearningTracer:
    """
    Tracing'i yapılandırır ve global tracer'ı döndürür.
    
    Args:
        session_id: Oturum ID'si
        workflow_name: Workflow adı (OpenAI Traces dashboard'da görünür)
    
    Returns:
        Yapılandırılmış LearningTracer
    
    Not:
        - SDK tracing varsayılan olarak aktiftir
        - Devre dışı bırakmak için: OPENAI_AGENTS_DISABLE_TRACING=1
        - Trace'ler: https://platform.openai.com/traces
    """
    global _tracer
    _tracer = LearningTracer(
        session_id=session_id,
        workflow_name=workflow_name,
    )
    return _tracer


def get_tracer() -> LearningTracer | None:
    """Global tracer'ı döndürür."""
    return _tracer
