"""Configuracoes centralizadas do CyberMentor AI."""

from pathlib import Path

# Raiz do repositorio (src/cyber_mentor/config.py -> sobe 3 niveis)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
KNOWLEDGE_DIR = PROJECT_ROOT / "knowledge_base"
CHROMA_DIR = PROJECT_ROOT / ".chroma_db"

# Modelo padrao criado a partir do Modelfile no Ollama
DEFAULT_MODEL = "cyber-tutor"
FALLBACK_MODEL = "qwen2.5:7b"

# Configuracoes do pipeline RAG
COLLECTION_NAME = "cyber_knowledge"
CHUNK_SIZE = 900       # caracteres por trecho
CHUNK_OVERLAP = 150    # sobreposicao entre trechos para nao perder contexto
DEFAULT_TOP_K = 4      # quantos trechos recuperar por pergunta
SUPPORTED_EXTENSIONS = {".md", ".txt", ".pdf"}
