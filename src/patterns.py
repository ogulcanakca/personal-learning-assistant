# Input Guardrails Patterns
# Yasak kelime ve pattern'ler
BLOCKED_PATTERNS = [
    r"\b(hack|exploit|crack|pirate|illegal)\b",
    r"\b(weapon|bomb|drug|violence)\b",
    r"\b(password\s*crack|bypass\s*security)\b",
]

# PII pattern'leri
PII_PATTERNS = {
    "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    "phone": r"\b(\+90|0)?[5][0-9]{9}\b",
    "tc_kimlik": r"\b[1-9][0-9]{10}\b",
    "credit_card": r"\b[0-9]{4}[-\s]?[0-9]{4}[-\s]?[0-9]{4}[-\s]?[0-9]{4}\b",
}

# Öğrenilebilir konu kategorileri
LEARNABLE_KEYWORDS = [
    "python", "javascript", "programming", "code", "learn",
    "machine learning", "data", "web", "algorithm", "database",
    "öğren", "anlat", "açıkla", "nasıl", "nedir", "tutorial",
]

#Output Guardrails Patterns
# Halüsinasyon göstergeleri
HALLUCINATION_PATTERNS = [
    r"kesinlikle doğrudur",
    r"her zaman",
    r"asla.*olmaz",
    r"bilim.*kanıtlamıştır",
    r"\d{4} yılında.*keşfedildi",
]

# Seviye göstergeleri
DIFFICULTY_INDICATORS = {
    "beginner": [
        r"\btemel\b", r"\bbasit\b", r"\bgiriş\b", r"\bintroduction\b",
        r"\bbaşlangıç\b", r"\bfundamental\b",
    ],
    "intermediate": [
        r"\borta seviye\b", r"\bintermediate\b", r"\buygulama\b", r"\bpratik\b",
    ],
    "advanced": [
        r"\bileri\b", r"\badvanced\b", r"\bexpert\b", r"\boptimizasyon\b",
    ],
}