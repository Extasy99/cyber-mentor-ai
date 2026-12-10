# 🛡️ CyberMentor AI — Linear Studio

Estação local de estudos em **IA e Cibersegurança (Blue Team & Red Team)** construída com **FastAPI**, interface **Linear Studio** (streaming SSE em tempo real), **Ollama** (`cyber-tutor` na RTX 4060), **RAG local** (ChromaDB + ONNX na CPU) e **Trilha Gamificada** (XP, patentes, barra de progresso e conquistas).

## Arquitetura

```mermaid
flowchart LR
    UI["Interface Linear Studio (HTML/CSS/JS + SSE)"] <--> API["FastAPI (src/cyber_mentor/server.py)"]
    API <--> Track["Trilha Gamificada + Glossário (curriculum.py)"]
    API <--> RAG["RAG Local ChromaDB + ONNX CPU (rag.py)"]
    Docs["knowledge_base/ (NIST, MITRE, OWASP PDFs)"] --> RAG
    API <--> Ollama["Ollama: cyber-tutor (qwen2.5:7b na RTX 4060)"]
```

## Recursos Principais
- **Trilha Gamificada (6 Módulos / 18 Etapas):** ganhe XP, suba de patente, desbloqueie 6 conquistas e clique em **"Estudar no Chat →"** para aprender cada tópico com a IA.
- **Chat Tutor com Streaming SSE & Telemetria GPU:** acompanhe VRAM e temperatura da RTX 4060 ao vivo, alterne entre **Blue Team**, **Red Team**, **Purple Team** e **Modo Quiz**, e exporte suas sessões em `.md`.
- **Base de Conhecimento (RAG) Oficial:** 6 PDFs oficiais (NIST CSF 2.0, NIST SP 800-61r3, MITRE ATT&CK, NIST SP 800-115, OWASP WSTG e OWASP LLM Top 10) + upload de novos PDFs/MDs pela interface.
- **Glossário Interativo Embutido:** 34 termos e siglas explicados com analogias práticas.

## Como Rodar Localmente

```powershell
# 1. Criar o modelo customizado no Ollama
ollama pull qwen2.5:7b
ollama create cyber-tutor -f Modelfile

# 2. Instalar dependências isoladas
uv sync

# 3. Iniciar a aplicação (ou dar 2 cliques em iniciar_chat.bat)
uv run python -m cyber_mentor.server
```
Acesse **`http://127.0.0.1:8000`** no navegador.
