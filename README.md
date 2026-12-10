# 🛡️ CyberMentor AI

Assistente local de estudos em **Cibersegurança** construído com **Ollama** (modelo customizado `cyber-tutor`), **RAG local** (ChromaDB + embeddings ONNX em CPU) e interface de **Chat Web em Streamlit** — 100% privado, sem custos de API e otimizado para GPUs de 8 GB de VRAM (ex.: NVIDIA RTX 4060).

## Arquitetura

```mermaid
flowchart LR
    User["Estudante (Chat Web Streamlit)"] --> App["src/cyber_mentor/app.py"]
    Docs["knowledge_base/ (.md, .pdf, .txt)"] --> RAG["ChromaDB + ONNX Embeddings (CPU)"]
    App --> RAG
    RAG -- "Top-K trechos relevantes" --> App
    App -- "Prompt aumentado + streaming" --> Ollama["Ollama: cyber-tutor (qwen2.5:7b na RTX 4060)"]
    Ollama --> User
```

### Decisão de Engenharia (Por que Embeddings na CPU + LLM na GPU?)
Com `OLLAMA_MAX_LOADED_MODELS=1` em uma GPU de 8 GB, manter os embeddings leves (ONNX) rodando na CPU (~15 ms por busca) garante que o modelo `cyber-tutor` (`4,6 GB`) fique **100% residente na VRAM da RTX 4060** sem ser descarregado a cada pergunta.

## Estrutura do Repositório

```text
cyber-mentor-ai/
├── .gitignore                 # Bloqueia .venv, .chroma_db, .env e arquivos de pesos (.gguf/.safetensors)
├── Modelfile                  # Receita do modelo `cyber-tutor` no Ollama
├── pyproject.toml             # Dependências gerenciadas com `uv`
├── knowledge_base/            # Seus PDFs, anotações e cheatsheets de Cibersegurança
└── src/cyber_mentor/
    ├── config.py              # Configurações centralizadas
    ├── rag.py                 # Extração de texto, chunking, indexação e busca no ChromaDB
    └── app.py                 # Interface de Chat Web com streaming e citações de fontes
```

## Como Rodar Localmente

### Pré-requisitos
- [Ollama](https://ollama.com/) instalado e rodando
- [uv](https://docs.astral.sh/uv/) + Python 3.12+

### Passo a passo
1. Baixe o modelo base e crie o modelo customizado `cyber-tutor`:
   ```bash
   ollama pull qwen2.5:7b
   ollama create cyber-tutor -f Modelfile
   ```
2. Instale as dependências isoladas no `.venv`:
   ```bash
   uv sync
   ```
3. Inicie a interface de Chat:
   ```bash
   uv run streamlit run src/cyber_mentor/app.py
   ```

## Como Evoluir Este Projeto
- **Adicionar novos materiais:** jogue seus PDFs e anotações `.md` em `knowledge_base/` (ou envie pela barra lateral do chat) e clique em **Reindexar**.
- **Próximo nível (Fine-Tuning QLoRA):** crie uma pasta `training/` com scripts **PEFT/Unsloth** para treinar adaptadores LoRA 4-bit na RTX 4060 e publique os pesos treinados no **Hugging Face Hub**, mantendo apenas o código leve no GitHub.

## Uso Ético
Este projeto tem finalidade estritamente **educacional e defensiva** (estudos de Redes, OWASP, Blue Team e laboratórios isolados/autorizados). Nunca suba credenciais, chaves de API ou documentos confidenciais no Git.
