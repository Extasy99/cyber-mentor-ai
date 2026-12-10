"""Servidor Web FastAPI do CyberMentor AI (Linear Studio Edition)."""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path
from typing import Any, Iterator

import ollama
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from cyber_mentor.config import (
    DEFAULT_MODEL,
    DEFAULT_TOP_K,
    FALLBACK_MODEL,
    KNOWLEDGE_DIR,
    SUPPORTED_EXTENSIONS,
)
from cyber_mentor.curriculum import (
    GLOSSARY,
    complete_step_with_quiz,
    find_step,
    get_curriculum_state,
    toggle_step,
)
from cyber_mentor.quiz import PASS_SCORE, generate_step_quiz
from cyber_mentor.rag import CyberRAG, build_rag_prompt

WEB_DIR = Path(__file__).resolve().parent / "web"

app = FastAPI(title="CyberMentor AI Studio", version="0.2.0")
app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")

_rag_instance: CyberRAG | None = None


def get_rag() -> CyberRAG:
    global _rag_instance
    if _rag_instance is None:
        _rag_instance = CyberRAG()
        _rag_instance.ensure_indexed()
    return _rag_instance


def get_gpu_telemetry() -> dict[str, Any] | None:
    try:
        out = subprocess.check_output(
            [
                "nvidia-smi",
                "--query-gpu=name,memory.used,memory.total,temperature.gpu,utilization.gpu",
                "--format=csv,noheader,nounits",
            ],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=2,
        ).strip()
        if not out:
            return None
        parts = [p.strip() for p in out.splitlines()[0].split(",")]
        used_mib = float(parts[1])
        total_mib = float(parts[2])
        return {
            "name": parts[0].replace("NVIDIA GeForce ", ""),
            "used_gb": round(used_mib / 1024, 2),
            "total_gb": round(total_mib / 1024, 2),
            "pct": round(min(100.0, max(0.0, (used_mib / total_mib) * 100.0)), 1) if total_mib > 0 else 0.0,
            "temp": int(float(parts[3])),
            "util": int(float(parts[4])),
        }
    except Exception:
        return None


def list_ollama_models() -> list[str]:
    try:
        data = ollama.list()
        cleaned: list[str] = []
        for m in data.models:
            if not m.model:
                continue
            short = m.model[:-7] if m.model.endswith(":latest") else m.model
            if short not in cleaned:
                cleaned.append(short)
        return cleaned
    except Exception:
        return []


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[ChatMessage] = []
    model: str = DEFAULT_MODEL
    study_mode: str = "Purple Team (Geral)"
    beginner_mode: bool = True
    use_rag: bool = True
    top_k: int = DEFAULT_TOP_K


class QuizGenerateRequest(BaseModel):
    model: str = DEFAULT_MODEL
    use_ai: bool = True


class QuizCompleteRequest(BaseModel):
    score: int
    total: int = 5


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(str(WEB_DIR / "index.html"))


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/status")
def api_status() -> dict[str, Any]:
    rag = get_rag()
    models = list_ollama_models()
    default_model = DEFAULT_MODEL if DEFAULT_MODEL in models else (FALLBACK_MODEL if FALLBACK_MODEL in models else (models[0] if models else DEFAULT_MODEL))
    files = rag.list_source_files()
    return {
        "ollama_online": len(models) > 0,
        "models": models,
        "default_model": default_model,
        "gpu": get_gpu_telemetry(),
        "rag_files": len(files),
        "rag_chunks": rag.count_chunks(),
    }


@app.get("/api/curriculum")
def api_curriculum() -> dict[str, Any]:
    return get_curriculum_state()


@app.post("/api/curriculum/{step_id}/toggle")
def api_toggle_step(step_id: str) -> dict[str, Any]:
    try:
        return toggle_step(step_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/curriculum/{step_id}/quiz")
def api_generate_quiz(step_id: str, req: QuizGenerateRequest) -> dict[str, Any]:
    found = find_step(step_id)
    if not found:
        raise HTTPException(status_code=404, detail=f"Etapa desconhecida: {step_id}")
    mod_id, step = found
    return generate_step_quiz(mod_id, step, get_rag(), model=req.model, use_ai=req.use_ai)


@app.post("/api/curriculum/{step_id}/complete")
def api_complete_with_quiz(step_id: str, req: QuizCompleteRequest) -> dict[str, Any]:
    try:
        return complete_step_with_quiz(step_id, score=req.score, total=req.total, pass_score=PASS_SCORE)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/glossary")
def api_glossary() -> dict[str, Any]:
    categories = list(dict.fromkeys(item["category"] for item in GLOSSARY))
    return {"categories": categories, "items": GLOSSARY}


@app.get("/api/knowledge")
def api_knowledge() -> dict[str, Any]:
    rag = get_rag()
    docs = []
    for f in rag.list_source_files():
        rel = str(f.relative_to(KNOWLEDGE_DIR)).replace("\\", "/")
        low = rel.lower()
        team = (
            "blueteam"
            if low.startswith("blueteam/")
            else ("redteam" if low.startswith("redteam/") else ("linux" if low.startswith("linux/") else "geral"))
        )
        docs.append(
            {
                "path": rel,
                "name": f.name,
                "team": team,
                "size_mb": round(f.stat().st_size / (1024 * 1024), 2),
                "ext": f.suffix.lower().lstrip("."),
            }
        )
    return {"files": docs, "total_files": len(docs), "total_chunks": rag.count_chunks()}


@app.post("/api/knowledge/upload")
async def api_upload(
    files: list[UploadFile] = File(...),
    category: str = Form("geral"),
) -> dict[str, Any]:
    dest_dir = KNOWLEDGE_DIR
    if category in {"blueteam", "redteam", "linux"}:
        dest_dir = KNOWLEDGE_DIR / category
    dest_dir.mkdir(parents=True, exist_ok=True)

    saved: list[str] = []
    for up in files:
        if not up.filename:
            continue
        safe_name = Path(up.filename).name
        if Path(safe_name).suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        content = await up.read()
        (dest_dir / safe_name).write_bytes(content)
        saved.append(safe_name)

    if not saved:
        raise HTTPException(status_code=400, detail="Nenhum arquivo valido (.pdf, .md, .txt) enviado.")

    rag = get_rag()
    nf, nc = rag.reindex()
    return {"saved": saved, "total_files": nf, "total_chunks": nc}


@app.post("/api/knowledge/reindex")
def api_reindex() -> dict[str, Any]:
    rag = get_rag()
    nf, nc = rag.reindex()
    return {"total_files": nf, "total_chunks": nc}


@app.post("/api/chat/stream")
def api_chat_stream(req: ChatRequest) -> StreamingResponse:
    rag = get_rag()

    team_filter = None
    if "Blue Team" in req.study_mode:
        team_filter = "blueteam"
    elif "Red Team" in req.study_mode:
        team_filter = "redteam"
    elif "Linux" in req.study_mode:
        team_filter = "linux"

    retrieved = rag.search(req.message, top_k=req.top_k, team_filter=team_filter) if req.use_rag else []
    if req.use_rag and not retrieved and team_filter:
        retrieved = rag.search(req.message, top_k=req.top_k, team_filter=None)

    augmented = build_rag_prompt(
        req.message,
        retrieved,
        study_mode=req.study_mode,
        beginner_mode=req.beginner_mode,
    )

    payload: list[dict[str, str]] = [
        {"role": m.role, "content": m.content}
        for m in req.history[-8:]
        if m.role in {"user", "assistant"}
    ]
    payload.append({"role": "user", "content": augmented})

    sources_meta = [
        {
            "source": c.source,
            "team": c.team,
            "preview": c.text[:260].replace("\n", " ") + ("..." if len(c.text) > 260 else ""),
        }
        for c in retrieved
    ]

    def event_generator() -> Iterator[str]:
        yield f"data: {json.dumps({'type': 'sources', 'sources': sources_meta}, ensure_ascii=False)}\n\n"
        t0 = time.perf_counter()
        tok_s = 0.0
        tokens = 0
        try:
            stream = ollama.chat(model=req.model, messages=payload, stream=True)
            for part in stream:
                token = part.get("message", {}).get("content", "")
                if token:
                    yield f"data: {json.dumps({'type': 'token', 'content': token}, ensure_ascii=False)}\n\n"
                if part.get("done"):
                    eval_count = part.get("eval_count") or 0
                    eval_duration = part.get("eval_duration") or 0
                    if eval_count and eval_duration:
                        tok_s = round(eval_count / (eval_duration / 1e9), 1)
                        tokens = int(eval_count)
            elapsed = round(time.perf_counter() - t0, 1)
            yield f"data: {json.dumps({'type': 'done', 'tok_s': tok_s, 'tokens': tokens, 'elapsed_s': elapsed}, ensure_ascii=False)}\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'type': 'error', 'message': str(exc)}, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


def run() -> None:
    import uvicorn

    uvicorn.run("cyber_mentor.server:app", host="127.0.0.1", port=8000, reload=False)


if __name__ == "__main__":
    run()
