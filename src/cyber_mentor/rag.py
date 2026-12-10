"""Pipeline RAG local (ChromaDB + ONNX embeddings na CPU para preservar 100% da VRAM da GPU)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import chromadb
from pypdf import PdfReader

from cyber_mentor.config import (
    CHROMA_DIR,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    COLLECTION_NAME,
    DEFAULT_TOP_K,
    KNOWLEDGE_DIR,
    SUPPORTED_EXTENSIONS,
)


@dataclass
class RetrievedChunk:
    source: str
    team: str
    text: str
    distance: float


def _detect_team(rel_path: str) -> str:
    lower = rel_path.lower()
    if lower.startswith("blueteam/"):
        return "blueteam"
    if lower.startswith("redteam/"):
        return "redteam"
    if lower.startswith("linux/"):
        return "linux"
    return "geral"


def _read_file_text(file_path: Path) -> str:
    """Extrai texto de arquivos .md, .txt ou .pdf."""
    ext = file_path.suffix.lower()
    if ext in {".md", ".txt"}:
        return file_path.read_text(encoding="utf-8", errors="ignore")
    if ext == ".pdf":
        reader = PdfReader(str(file_path))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n\n".join(pages)
    return ""


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Divide um texto longo em trechos com sobreposicao respeitando paragrafos/quebras."""
    cleaned = "\n".join(line.rstrip() for line in text.splitlines()).strip()
    if not cleaned:
        return []

    paragraphs = [p.strip() for p in cleaned.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current = ""

    for para in paragraphs:
        if len(current) + len(para) + 2 <= chunk_size:
            current = f"{current}\n\n{para}".strip()
        else:
            if current:
                chunks.append(current)
            if len(para) > chunk_size:
                step = max(1, chunk_size - overlap)
                for start in range(0, len(para), step):
                    piece = para[start : start + chunk_size].strip()
                    if piece:
                        chunks.append(piece)
                current = ""
            else:
                tail = current[-overlap:].strip() if current and overlap > 0 else ""
                current = f"{tail}\n\n{para}".strip() if tail else para

    if current:
        chunks.append(current)
    return chunks


class CyberRAG:
    """Gerencia indexacao e busca semantica local na pasta knowledge_base/."""

    def __init__(self, knowledge_dir: Path = KNOWLEDGE_DIR, chroma_dir: Path = CHROMA_DIR) -> None:
        self.knowledge_dir = knowledge_dir
        self.chroma_dir = chroma_dir
        self.chroma_dir.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(self.chroma_dir))
        self.collection = self.client.get_or_create_collection(name=COLLECTION_NAME)

    def list_source_files(self) -> list[Path]:
        if not self.knowledge_dir.exists():
            return []
        files = [
            p
            for p in self.knowledge_dir.rglob("*")
            if p.is_file()
            and not p.name.startswith(".")
            and p.suffix.lower() in SUPPORTED_EXTENSIONS
        ]
        return sorted(files)

    def _refresh_collection(self) -> None:
        self.collection = self.client.get_or_create_collection(name=COLLECTION_NAME)

    def count_chunks(self) -> int:
        try:
            return self.collection.count()
        except Exception:
            self._refresh_collection()
            return self.collection.count()

    def reindex(self) -> tuple[int, int]:
        """Reindexa todos os arquivos de knowledge_base/. Retorna (arquivos, chunks)."""
        self.client.delete_collection(name=COLLECTION_NAME)
        self.collection = self.client.get_or_create_collection(name=COLLECTION_NAME)

        files = self.list_source_files()
        ids: list[str] = []
        documents: list[str] = []
        metadatas: list[dict[str, str]] = []

        for file_path in files:
            text = _read_file_text(file_path)
            rel_name = str(file_path.relative_to(self.knowledge_dir)).replace("\\", "/")
            team = _detect_team(rel_name)
            for idx, chunk in enumerate(chunk_text(text)):
                ids.append(f"{rel_name}::chunk_{idx}")
                documents.append(chunk)
                metadatas.append({"source": rel_name, "team": team})

        if documents:
            # Adiciona em lotes para manter memoria estavel com PDFs grandes
            batch_size = 500
            for i in range(0, len(documents), batch_size):
                self.collection.add(
                    ids=ids[i : i + batch_size],
                    documents=documents[i : i + batch_size],
                    metadatas=metadatas[i : i + batch_size],
                )

        return len(files), len(documents)

    def ensure_indexed(self) -> tuple[int, int]:
        """Indexa automaticamente se o banco vetorial ainda estiver vazio."""
        if self.count_chunks() == 0 and self.list_source_files():
            return self.reindex()
        return len(self.list_source_files()), self.count_chunks()

    def search(
        self,
        query: str,
        top_k: int = DEFAULT_TOP_K,
        team_filter: str | None = None,
    ) -> list[RetrievedChunk]:
        """Busca os trechos mais relevantes, opcionalmente filtrando por blueteam/redteam."""
        total = self.count_chunks()
        if total == 0 or not query.strip():
            return []

        k = min(top_k, total)
        where_clause = {"team": team_filter} if team_filter in {"blueteam", "redteam", "linux"} else None

        try:
            res = self.collection.query(query_texts=[query], n_results=k, where=where_clause)
        except Exception:
            self._refresh_collection()
            try:
                res = self.collection.query(query_texts=[query], n_results=k, where=where_clause)
            except Exception:
                res = self.collection.query(query_texts=[query], n_results=k)

        docs = res.get("documents", [[]])[0]
        metas = res.get("metadatas", [[]])[0]
        dists = res.get("distances", [[]])[0]

        results: list[RetrievedChunk] = []
        for doc, meta, dist in zip(docs, metas, dists):
            src = str(meta.get("source", "desconhecido"))
            team = str(meta.get("team", _detect_team(src)))
            results.append(
                RetrievedChunk(
                    source=src,
                    team=team,
                    text=str(doc),
                    distance=float(dist),
                )
            )
        return results


def build_rag_prompt(
    user_question: str,
    chunks: list[RetrievedChunk],
    study_mode: str = "Purple Team (Geral)",
    beginner_mode: bool = True,
) -> str:
    """Monta o prompt aumentado com foco de estudo, nivel didatico e trechos RAG."""
    directives: list[str] = []
    if "Blue Team" in study_mode:
        directives.append(
            "Foco de estudo: BLUE TEAM (defesa, monitoramento, logs, hardening, deteccao e resposta a incidentes)."
        )
    elif "Red Team" in study_mode:
        directives.append(
            "Foco de estudo: RED TEAM ETICO EM LAB ISOLADO (metodologia de testes, como vulnerabilidades funcionam conceitualmente, validacao segura e remediacao)."
        )
    elif "Linux" in study_mode:
        directives.append(
            "Foco de estudo: LINUX DO ZERO AO INTERMEDIARIO (navegacao, arvore de diretorios, permissoes rwx/chmod/sudo, pipes/grep/find, processos/servicos, redes no Linux e scripts Bash) com exemplos praticos para rodar no Ubuntu WSL2."
        )
    elif "Quiz" in study_mode:
        directives.append(
            "Modo QUIZ INTERATIVO: explique brevemente se houver duvida e proponha 3 perguntas de multipla escolha baseadas no assunto/base para testar o aluno (aguardando a resposta antes de dar o gabarito)."
        )

    if beginner_mode:
        directives.append(
            "Modo INICIANTE ativo: explique qualquer sigla ou termo tecnico pela primeira vez em linguagem simples e use analogias praticas do dia a dia."
        )

    header = "\n".join(directives)
    if not chunks:
        return f"{header}\n\nPergunta do aluno: {user_question}".strip()

    context_blocks = [f"[Fonte: {c.source} | Area: {c.team.upper()}]\n{c.text}" for c in chunks]
    context_str = "\n\n---\n\n".join(context_blocks)
    return (
        f"{header}\n\n"
        "Use os trechos abaixo da base oficial de estudos do aluno como referencia prioritaria "
        "(citando explicitamente o nome do arquivo da fonte). Se precisar, complemente com seu conhecimento tecnico.\n\n"
        f"=== BASE DE ESTUDOS (RAG) ===\n{context_str}\n=== FIM DA BASE ===\n\n"
        f"Pergunta do aluno: {user_question}"
    ).strip()
