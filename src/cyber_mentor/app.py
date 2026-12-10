"""Interface de Chat Web moderna (Streamlit) do CyberMentor AI."""

from __future__ import annotations

import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Iterator

import ollama
import streamlit as st

from cyber_mentor.config import DEFAULT_MODEL, DEFAULT_TOP_K, FALLBACK_MODEL, KNOWLEDGE_DIR
from cyber_mentor.rag import CyberRAG, RetrievedChunk, build_rag_prompt

st.set_page_config(
    page_title="CyberMentor AI — Estação de Estudos",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    /* Layout mais limpo e espacamento refinado */
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1120px;
    }

    /* Hero banner moderno */
    .cyber-hero {
        background: linear-gradient(135deg, rgba(17, 24, 39, 0.95) 0%, rgba(15, 32, 43, 0.95) 60%, rgba(10, 42, 38, 0.9) 100%);
        border: 1px solid rgba(0, 229, 160, 0.25);
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.35);
    }
    .cyber-hero h1 {
        margin: 0;
        font-size: 1.65rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: #F9FAFB;
    }
    .cyber-hero p {
        margin: 0.35rem 0 0.8rem 0;
        color: #9CA3AF;
        font-size: 0.95rem;
    }
    .pill-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid rgba(148, 163, 184, 0.22);
        color: #E2E8F0;
    }
    .pill-green {
        border-color: rgba(0, 229, 160, 0.45);
        color: #6EE7B7;
    }
    .pill-blue {
        border-color: rgba(56, 189, 248, 0.45);
        color: #7DD3FC;
    }
    .pill-red {
        border-color: rgba(248, 113, 113, 0.45);
        color: #FCA5A5;
    }
    .pill-purple {
        border-color: rgba(192, 132, 252, 0.45);
        color: #E9D5FF;
    }

    /* Cards na barra lateral */
    .gpu-card {
        background: rgba(15, 23, 42, 0.75);
        border: 1px solid rgba(56, 189, 248, 0.22);
        border-radius: 12px;
        padding: 0.8rem 0.9rem;
        margin-bottom: 0.6rem;
    }
    .gpu-title {
        font-size: 0.82rem;
        font-weight: 700;
        color: #7DD3FC;
        margin-bottom: 0.25rem;
    }
    .gpu-meta {
        font-size: 0.78rem;
        color: #CBD5E1;
    }

    /* Metricas discretas abaixo de cada resposta */
    .reply-stats {
        font-size: 0.76rem;
        color: #94A3B8;
        margin-top: 0.35rem;
        margin-bottom: 0.35rem;
    }

    /* Badges de fonte RAG */
    .source-badge {
        display: inline-block;
        padding: 0.12rem 0.48rem;
        border-radius: 6px;
        font-size: 0.7rem;
        font-weight: 700;
        margin-right: 0.4rem;
        text-transform: uppercase;
    }
    .badge-blueteam { background: rgba(56, 189, 248, 0.18); color: #7DD3FC; border: 1px solid rgba(56, 189, 248, 0.35); }
    .badge-redteam  { background: rgba(248, 113, 113, 0.18); color: #FCA5A5; border: 1px solid rgba(248, 113, 113, 0.35); }
    .badge-geral    { background: rgba(0, 229, 160, 0.16); color: #6EE7B7; border: 1px solid rgba(0, 229, 160, 0.35); }

    /* Botoes de sugestao mais elegantes */
    div[data-testid="stButton"] > button {
        border-radius: 10px;
        border: 1px solid rgba(148, 163, 184, 0.22);
        transition: all 0.18s ease;
    }
    div[data-testid="stButton"] > button:hover {
        border-color: rgba(0, 229, 160, 0.65);
        transform: translateY(-1px);
    }

    /* Esconde menu/rodape padrao do Streamlit para visual de produto */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
</style>
"""


@st.cache_resource
def get_rag() -> CyberRAG:
    rag = CyberRAG()
    rag.ensure_indexed()
    return rag


def get_gpu_telemetry() -> dict[str, Any] | None:
    """Lê VRAM usada, VRAM total e temperatura da RTX 4060 via nvidia-smi."""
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
            "pct": min(1.0, max(0.0, used_mib / total_mib)) if total_mib > 0 else 0.0,
            "temp": int(float(parts[3])),
            "util": int(float(parts[4])),
        }
    except Exception:
        return None


def list_ollama_models() -> list[str]:
    try:
        data = ollama.list()
        names = [m.model for m in data.models if m.model]
        cleaned: list[str] = []
        for n in names:
            short = n[:-7] if n.endswith(":latest") else n
            if short not in cleaned:
                cleaned.append(short)
        return cleaned
    except Exception:
        return []


def stream_ollama_reply(
    model_name: str,
    messages: list[dict[str, str]],
    metrics_out: dict[str, Any],
) -> Iterator[str]:
    t0 = time.perf_counter()
    stream = ollama.chat(model=model_name, messages=messages, stream=True)
    for part in stream:
        token = part.get("message", {}).get("content", "")
        if token:
            yield token
        if part.get("done"):
            eval_count = part.get("eval_count") or 0
            eval_duration = part.get("eval_duration") or 0
            if eval_count and eval_duration:
                metrics_out["tok_s"] = round(eval_count / (eval_duration / 1e9), 1)
                metrics_out["tokens"] = int(eval_count)
    metrics_out["elapsed_s"] = round(time.perf_counter() - t0, 1)


def export_chat_markdown(messages: list[dict[str, Any]], model_name: str, study_mode: str) -> str:
    lines = [
        f"# Sessão de Estudos — CyberMentor AI ({datetime.now().strftime('%d/%m/%Y %H:%M')})",
        f"- **Modelo:** `{model_name}`",
        f"- **Modo:** {study_mode}",
        "",
        "---",
        "",
    ]
    for m in messages:
        role = "Você" if m["role"] == "user" else "CyberMentor AI"
        lines.append(f"## {role}\n")
        lines.append(m["content"])
        if m.get("sources"):
            src_names = sorted({s["source"] for s in m["sources"]})
            lines.append("\n**Fontes RAG:** " + ", ".join(f"`{s}`" for s in src_names))
        lines.append("\n---\n")
    return "\n".join(lines)


def render_sources(sources: list[dict[str, str]]) -> None:
    if not sources:
        return
    with st.expander(f"📎 Fontes oficiais consultadas ({len(sources)} trechos)"):
        for s in sources:
            team = s.get("team", "geral")
            badge_cls = f"badge-{team}" if team in {"blueteam", "redteam"} else "badge-geral"
            label = "Blue Team" if team == "blueteam" else ("Red Team" if team == "redteam" else "Guia")
            st.markdown(
                f'<span class="source-badge {badge_cls}">{label}</span> **`{s["source"]}`**',
                unsafe_allow_html=True,
            )
            st.caption(s["preview"])


def main() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    rag = get_rag()
    models = list_ollama_models()
    gpu = get_gpu_telemetry()

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # ==========================================================
    # BARRA LATERAL (Controles, GPU ao vivo, Modos e Base RAG)
    # ==========================================================
    with st.sidebar:
        st.markdown("### 🛡️ Estação CyberMentor")

        # Card da GPU ao vivo
        if gpu:
            st.markdown(
                f"""
                <div class="gpu-card">
                    <div class="gpu-title">⚡ {gpu["name"]} (CUDA)</div>
                    <div class="gpu-meta">VRAM: <b>{gpu["used_gb"]} / {gpu["total_gb"]} GB</b> • {gpu["temp"]}°C • Uso {gpu["util"]}%</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.progress(gpu["pct"])

        # Seletor de modelo Ollama
        if not models:
            st.error("Ollama offline em `localhost:11434`. Abra o Ollama ou use `iniciar_chat.bat`.")
            selected_model = DEFAULT_MODEL
        else:
            default_idx = 0
            if DEFAULT_MODEL in models:
                default_idx = models.index(DEFAULT_MODEL)
            elif FALLBACK_MODEL in models:
                default_idx = models.index(FALLBACK_MODEL)
            selected_model = st.selectbox("🤖 Modelo Local", models, index=default_idx)

        # Modo de estudo (Blue / Red / Purple / Quiz)
        study_mode = st.selectbox(
            "🎯 Trilha / Modo de Estudo",
            [
                "🟣 Purple Team (Geral — Todos os Docs)",
                "🔵 Blue Team (Defesa / SOC / NIST)",
                "🔴 Red Team (Pentest Ético / OWASP)",
                "📝 Modo Quiz (Testar Conhecimentos)",
            ],
        )
        beginner_mode = st.toggle("🎓 Modo Iniciante (explicar siglas e analogias)", value=True)

        st.divider()
        st.markdown("#### 📚 Base de Conhecimento (RAG)")
        use_rag = st.toggle("Consultar meus PDFs e guias", value=True)
        top_k = st.slider("Trechos consultados (Top-K)", min_value=1, max_value=8, value=DEFAULT_TOP_K)

        source_files = rag.list_source_files()
        n_chunks = rag.count_chunks()
        c1, c2 = st.columns(2)
        c1.metric("Arquivos", len(source_files))
        c2.metric("Trechos", n_chunks)

        # Upload com destino organizado
        target_folder = st.selectbox(
            "Salvar novos arquivos em:",
            ["geral (raiz)", "blueteam", "redteam"],
            label_visibility="visible",
        )
        uploaded = st.file_uploader(
            "Adicionar PDF, Markdown ou TXT",
            type=["pdf", "md", "txt"],
            accept_multiple_files=True,
        )
        if uploaded:
            dest_dir = KNOWLEDGE_DIR if target_folder.startswith("geral") else KNOWLEDGE_DIR / target_folder
            dest_dir.mkdir(parents=True, exist_ok=True)
            for up in uploaded:
                safe_name = Path(up.name).name
                (dest_dir / safe_name).write_bytes(up.getvalue())
            with st.spinner("Extraindo texto e reindexando ChromaDB..."):
                nf, nc = rag.reindex()
            st.success(f"Base atualizada: {nf} arquivos ({nc} trechos).")

        col_reidx, col_clear = st.columns(2)
        if col_reidx.button("🔄 Reindexar", use_container_width=True):
            with st.spinner("Reindexando base..."):
                nf, nc = rag.reindex()
            st.success(f"{nf} docs • {nc} trechos")

        if col_clear.button("🗑️ Limpar", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

        with st.expander("📂 Ver documentos indexados"):
            for f in source_files:
                rel = str(f.relative_to(KNOWLEDGE_DIR)).replace("\\", "/")
                icon = "🔵" if rel.startswith("blueteam/") else ("🔴" if rel.startswith("redteam/") else "📄")
                st.write(f"{icon} `{rel}`")

        if st.session_state.messages:
            md_export = export_chat_markdown(st.session_state.messages, selected_model, study_mode)
            st.download_button(
                "💾 Exportar conversa (.md)",
                data=md_export,
                file_name=f"estudo_cybermentor_{datetime.now().strftime('%Y%m%d_%H%M')}.md",
                mime="text/markdown",
                use_container_width=True,
            )

    # ==========================================================
    # HERO HEADER NO TOPO
    # ==========================================================
    mode_pill_cls = (
        "pill-blue"
        if "Blue Team" in study_mode
        else ("pill-red" if "Red Team" in study_mode else "pill-purple")
    )
    gpu_pill = (
        f'<span class="status-pill pill-green">⚡ {gpu["name"]}: {gpu["used_gb"]}/{gpu["total_gb"]} GB VRAM ({gpu["temp"]}°C)</span>'
        if gpu
        else '<span class="status-pill">💻 Modo Local</span>'
    )
    st.markdown(
        f"""
        <div class="cyber-hero">
            <h1>🛡️ CyberMentor AI</h1>
            <p>Seu laboratório privado de estudos em Cibersegurança — 100% local, sem custos de API e baseado em padrões oficiais (NIST, MITRE ATT&CK e OWASP).</p>
            <div class="pill-row">
                <span class="status-pill pill-green">🤖 {selected_model}</span>
                {gpu_pill}
                <span class="status-pill {mode_pill_cls}">{study_mode.split(" (")[0]}</span>
                <span class="status-pill">📚 {len(source_files)} docs • {n_chunks} trechos RAG</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ==========================================================
    # SUGESTOES INICIAIS POR TRILHA (quando o chat esta vazio)
    # ==========================================================
    if not st.session_state.messages:
        st.markdown("##### Comece com um tópico prático (clique para perguntar):")
        r1c1, r1c2 = st.columns(2)
        r2c1, r2c2 = st.columns(2)
        starters = [
            (
                r1c1,
                "🔵 Blue Team • Resposta a Incidentes",
                "Segundo o NIST SP 800-61 e o NIST CSF 2.0, quais são as etapas de Resposta a Incidentes e como um iniciante estuda isso na prática?",
            ),
            (
                r1c2,
                "🔴 Red Team • Metodologia de Pentest",
                "Segundo o NIST SP 800-115 e o OWASP, quais são as fases de um teste de segurança ético e como começar em um lab Docker seguro?",
            ),
            (
                r2c1,
                "🤖 Segurança de IA • OWASP LLM Top 10",
                "O que é Prompt Injection (LLM01) segundo o OWASP Top 10 for LLM Applications e como proteger um chat com IA contra isso?",
            ),
            (
                r2c2,
                "🌐 Redes • Wireshark na Prática",
                "Quais filtros do Wireshark me ajudam a detectar um SYN scan e analisar requisições HTTP POST passo a passo?",
            ),
        ]
        for col, title, prompt_text in starters:
            if col.button(f"**{title}**\n\n{prompt_text}", use_container_width=True):
                st.session_state.pending_prompt = prompt_text
                st.rerun()

    # ==========================================================
    # HISTORICO DO CHAT
    # ==========================================================
    for msg in st.session_state.messages:
        avatar = "🧑‍💻" if msg["role"] == "user" else "🛡️"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])
            if msg.get("stats"):
                st.markdown(f'<div class="reply-stats">{msg["stats"]}</div>', unsafe_allow_html=True)
            render_sources(msg.get("sources", []))

    # ==========================================================
    # ENTRADA DO USUARIO E RESPOSTA COM STREAMING
    # ==========================================================
    user_input = st.chat_input("Digite sua dúvida de Blue Team, Red Team, Redes, Linux, OWASP ou peça um Quiz...")
    if not user_input and st.session_state.get("pending_prompt"):
        user_input = st.session_state.pop("pending_prompt")

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user", avatar="🧑‍💻"):
            st.markdown(user_input)

        # Determina filtro de area para o RAG
        team_filter = None
        if "Blue Team" in study_mode:
            team_filter = "blueteam"
        elif "Red Team" in study_mode:
            team_filter = "redteam"

        retrieved: list[RetrievedChunk] = (
            rag.search(user_input, top_k=top_k, team_filter=team_filter) if use_rag else []
        )
        # Se o filtro especifico nao retornou nada (ex.: pasta vazia), faz busca geral
        if use_rag and not retrieved and team_filter:
            retrieved = rag.search(user_input, top_k=top_k, team_filter=None)

        augmented_prompt = build_rag_prompt(
            user_input,
            retrieved,
            study_mode=study_mode,
            beginner_mode=beginner_mode,
        )

        history_payload = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.messages[-9:-1]
        ]
        history_payload.append({"role": "user", "content": augmented_prompt})

        metrics: dict[str, Any] = {}
        with st.chat_message("assistant", avatar="🛡️"):
            try:
                full_reply = st.write_stream(stream_ollama_reply(selected_model, history_payload, metrics))
            except Exception as exc:
                full_reply = (
                    f"⚠️ Não foi possível consultar o Ollama (`{selected_model}`): `{exc}`\n\n"
                    "Verifique se o Ollama está rodando ou inicie o projeto clicando em **`iniciar_chat.bat`**."
                )
                st.error(full_reply)

            stats_parts: list[str] = []
            if metrics.get("tok_s"):
                stats_parts.append(f"⚡ {metrics['tok_s']} tok/s")
            if metrics.get("elapsed_s"):
                stats_parts.append(f"⏱️ {metrics['elapsed_s']}s")
            if retrieved:
                stats_parts.append(f"📚 {len(retrieved)} trechos RAG")
            stats_line = " • ".join(stats_parts)
            if stats_line:
                st.markdown(f'<div class="reply-stats">{stats_line}</div>', unsafe_allow_html=True)

            source_meta = [
                {
                    "source": c.source,
                    "team": c.team,
                    "preview": c.text[:260].replace("\n", " ") + ("..." if len(c.text) > 260 else ""),
                }
                for c in retrieved
            ]
            render_sources(source_meta)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": str(full_reply),
                "sources": source_meta,
                "stats": stats_line,
            }
        )
        # Re-renderiza discretamente para atualizar telemetria de VRAM da GPU na sidebar
        st.rerun()


if __name__ == "__main__":
    main()
