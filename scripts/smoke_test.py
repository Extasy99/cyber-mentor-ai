"""Teste rapido ponta-a-ponta do RAG local (ChromaDB) + modelo cyber-tutor no Ollama."""

import ollama

from cyber_mentor.rag import CyberRAG, build_rag_prompt


def main() -> None:
    rag = CyberRAG()
    n_files, n_chunks = rag.reindex()
    print(f"[OK] RAG indexado: {n_files} arquivos, {n_chunks} trechos")

    question = "Quais filtros do Wireshark ajudam a detectar um SYN scan e requisicoes HTTP POST?"
    hits = rag.search(question, top_k=3)
    print("[OK] Fontes recuperadas:", [h.source for h in hits])

    prompt = build_rag_prompt(question, hits)
    resp = ollama.chat(model="cyber-tutor", messages=[{"role": "user", "content": prompt}])
    print("\n=== RESPOSTA DO cyber-tutor (COM RAG) ===")
    print(resp["message"]["content"].strip())


if __name__ == "__main__":
    main()
