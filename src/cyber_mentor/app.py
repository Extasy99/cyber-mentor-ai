"""Interface de Chat Web (Streamlit) do CyberMentor AI."""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

import ollama
import streamlit as st

from cyber_mentor.config import DEFAULT_MODEL, DEFAULT_TOP_K, FALLBACK_MODEL, KNOWLEDGE_DIR
from cyber_mentor.rag import CyberRAG, RetrievedChunk, build_rag_prompt

st.set_page_config(
    page_title="CyberMentor AI — Estudos de Cibersegurança",
    page_icon="🛡️",
    layout="wide",
)


@st.cache_resource
def get_rag() -> CyberRAG:
    rag = CyberRAG()
    rag.ensure_indexed()
    return rag


def list_ollama_models() -> list[str]:
    try:
        data = ollama.list()
        names = [m.model for m in data.models if m.model]
        # Normaliza removendo ':latest' apenas para exibicao mais limpa se existir
        cleaned: list[str] = []
        for n in names:
            short = n[:-7] if n.endswith(":latest") else n
            if short not in cleaned:
                cleaned.append(short)
        return cleaned
    except Exception:
        return []


def stream_ollama_reply(model_name: str, messages: list[dict[str, str]]) -> Iterator[str]:
    stream = ollama.chat(model=model_name, messages=messages, stream=True)
    for part in stream:
        token = part.get("message", {}).get("content", "")
        if token:
            yield token


def main() -> None:
    rag = get_rag()
    models = list_ollama_models()

    # Barra lateral de configuracoes e gestao da base RAG
    with st.sidebar:
        st.title("🛡️ CyberMentor AI")
        st.caption("LLM local na RTX 4060 + RAG sobre seus materiais")

        if not models:
            st.error(
                "Ollama não respondeu em `localhost:11434`.\n\n"
                "Abra o app do Ollama ou rode `ollama serve` no terminal."
            )
            selected_model = DEFAULT_MODEL
        else:
            default_idx = 0
            if DEFAULT_MODEL in models:
                default_idx = models.index(DEFAULT_MODEL)
            elif FALLBACK_MODEL in models:
                default_idx = models.index(FALLBACK_MODEL)
            selected_model = st.selectbox("Modelo Ollama", models, index=default_idx)

        st.divider()
        st.subheader("📚 Base de Conhecimento (RAG)")
        use_rag = st.toggle("Consultar meus documentos (RAG)", value=True)
        top_k = st.slider("Trechos consultados (Top-K)", min_value=1, max_value=8, value=DEFAULT_TOP_K)

        source_files = rag.list_source_files()
        st.info(f"**{len(source_files)}** arquivos indexados | **{rag.count_chunks()}** trechos")

        uploaded = st.file_uploader(
            "Adicionar material (.pdf, .md, .txt)",
            type=["pdf", "md", "txt"],
            accept_multiple_files=True,
        )
        if uploaded:
            KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
            for up in uploaded:
                safe_name = Path(up.name).name
                (KNOWLEDGE_DIR / safe_name).write_bytes(up.getvalue())
            with st.spinner("Reindexando base de conhecimento..."):
                n_files, n_chunks = rag.reindex()
            st.success(f"Base atualizada: {n_files} arquivos ({n_chunks} trechos).")

        if st.button("🔄 Reindexar pasta knowledge_base/", use_container_width=True):
            with st.spinner("Reindexando..."):
                n_files, n_chunks = rag.reindex()
            st.success(f"Reindexado: {n_files} arquivos ({n_chunks} trechos).")

        with st.expander("Ver arquivos na base"):
            for f in source_files:
                st.write(f"- `{f.relative_to(KNOWLEDGE_DIR)}`")

        st.divider()
        if st.button("🗑️ Limpar conversa", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    # Area principal do Chat
    st.header("🛡️ CyberMentor — Tutor Local de Cibersegurança")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Sugestoes iniciais quando o chat esta vazio
    if not st.session_state.messages:
        st.caption("Sugestões rápidas para testar o modelo + RAG:")
        cols = st.columns(3)
        suggestions = [
            "Quais filtros do Wireshark ajudam a detectar um SYN scan e requisições HTTP POST?",
            "Explique SQL Injection e IDOR segundo o OWASP Top 10 e como prevenir no código.",
            "Qual a diferença entre rede NAT, Host-Only e Bridged em labs no VMware?",
        ]
        for col, text in zip(cols, suggestions):
            if col.button(text, use_container_width=True):
                st.session_state.pending_prompt = text
                st.rerun()

    # Renderiza historico
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            sources: list[dict[str, str]] = msg.get("sources", [])
            if sources:
                with st.expander(f"📎 Fontes consultadas no RAG ({len(sources)})"):
                    for s in sources:
                        st.markdown(f"**`{s['source']}`**")
                        st.caption(s["preview"])

    # Entrada do usuario (ou clique na sugestao)
    user_input = st.chat_input("Pergunte sobre Redes, OWASP, Linux, Wireshark, Blue Team ou Labs...")
    if not user_input and st.session_state.get("pending_prompt"):
        user_input = st.session_state.pop("pending_prompt")

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Recupera contexto via RAG (roda na CPU/ONNX para nao disputar VRAM com a RTX 4060)
        retrieved: list[RetrievedChunk] = rag.search(user_input, top_k=top_k) if use_rag else []
        augmented_prompt = build_rag_prompt(user_input, retrieved) if retrieved else user_input

        # Monta historico de conversa (ultimas 8 mensagens + pergunta atual aumentada)
        history_payload = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.messages[-9:-1]
        ]
        history_payload.append({"role": "user", "content": augmented_prompt})

        with st.chat_message("assistant"):
            try:
                full_reply = st.write_stream(stream_ollama_reply(selected_model, history_payload))
            except Exception as exc:
                full_reply = (
                    f"⚠️ Não foi possível consultar o Ollama (`{selected_model}`): `{exc}`\n\n"
                    "Verifique se o Ollama está aberto e se o modelo foi criado com:\n"
                    "`ollama create cyber-tutor -f Modelfile`"
                )
                st.error(full_reply)

            source_meta = [
                {
                    "source": c.source,
                    "preview": c.text[:260].replace("\n", " ") + ("..." if len(c.text) > 260 else ""),
                }
                for c in retrieved
            ]
            if source_meta:
                with st.expander(f"📎 Fontes consultadas no RAG ({len(source_meta)})"):
                    for s in source_meta:
                        st.markdown(f"**`{s['source']}`**")
                        st.caption(s["preview"])

        st.session_state.messages.append(
            {"role": "assistant", "content": str(full_reply), "sources": source_meta}
        )


if __name__ == "__main__":
    main()
