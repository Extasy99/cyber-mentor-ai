# Trilha Completa de Treinamento — Do Zero ao Domínio em IA Local & Cibersegurança

Este guia foi criado para você aprender **passo a passo** cada conceito, termo, sigla, comando e arquivo usado na construção do **CyberMentor AI** e do seu laboratório de **IA + Cibersegurança (Blue Team & Red Team)**.

---

## 1. Glossário Essencial (Termos e Siglas)

### Hardware & GPU
- **VRAM:** memória dedicada dentro da GPU (`8 GB` na RTX 4060). Quanto mais livre, maior o modelo/contexto que roda 100% na GPU.
- **CUDA:** plataforma da NVIDIA que permite ao Ollama e PyTorch executarem cálculos de IA diretamente na GPU.
- **Tensor Cores / FP16:** unidades especializadas da RTX 4060 para matemática de matrizes em 16 bits.
- **HAGS:** *Hardware-Accelerated GPU Scheduling* — otimiza a fila de tarefas da GPU no Windows.
- **DNS (`1.1.1.1` / `9.9.9.9`):** traduz domínios em IPs; Quad9 (`9.9.9.9`) adiciona bloqueio contra domínios maliciosos.

### IA, LLMs & RAG
- **LLM:** *Large Language Model* (ex.: `qwen2.5:7b` = 7 bilhões de parâmetros).
- **Token (`tokens/s`):** fragmento de palavra (~3–4 caracteres). Mede velocidade de geração do modelo.
- **Quantização (`Q4_K_M`, `Q8_0`):** compressão dos pesos/cache para caber em 8 GB de VRAM com altíssima fidelidade.
- **`num_ctx` (Janela de Contexto):** limite de memória de curto prazo na conversa (`8192` tokens no `cyber-tutor`).
- **Flash Attention & KV Cache:** otimizações de memória e velocidade para conversas longas.
- **Ollama & `Modelfile`:** motor local de LLMs + arquivo de receita que define parâmetros e *System Prompt*.
- **RAG (*Retrieval-Augmented Generation*):** busca trechos relevantes em seus PDFs/anotações (NIST, MITRE, OWASP) antes de gerar a resposta, reduzindo alucinações e citando fontes.
- **Chunking, Embeddings & ChromaDB:** dividir PDFs em blocos (`900` chars), converter significado em vetores numéricos (via ONNX na CPU para poupar VRAM) e buscar semanticamente no banco vetorial local.
- **PyTorch & QLoRA:** biblioteca de deep learning na GPU e técnica de *fine-tuning* 4-bit para treinar adaptadores na RTX 4060.

### Engenharia, Python & Git
- **`uv` & `.venv`:** gerenciador ultrarrápido de dependências Python e ambiente virtual isolado por projeto.
- **`pyproject.toml` & `uv.lock`:** garantem que qualquer pessoa recrie o projeto exatamente igual com `uv sync`.
- **Streamlit:** framework Python que cria a interface web de Chat (`src/cyber_mentor/app.py`).
- **Git, GitHub, Commit, Branch, Push & `.gitignore`:** versionamento local, portfólio na nuvem e bloqueio de arquivos grandes (`.gguf`, `.venv`) ou segredos (`.env`, chaves privadas).
- **`gh` (GitHub CLI) + `git subir`:** criação e envio de repositórios autenticados via OAuth com trava pré-commit contra vazamentos.

### Cibersegurança & Virtualização
- **Blue Team:** defesa, monitoramento (SIEM), hardening e resposta a incidentes (NIST CSF 2.0, NIST SP 800-61).
- **Red Team:** simulação ética autorizada de ataques, pentest e validação técnica (NIST SP 800-115, OWASP Top 10 / WSTG).
- **Purple Team:** colaboração entre ataque e defesa guiada por **MITRE ATT&CK**.
- **WSL2:** Linux nativo (Ubuntu / Kali) integrado ao Windows e à RTX 4060, limitado via `.wslconfig`.
- **Docker:** containers isolados e descartáveis (ex.: OWASP Juice Shop em `127.0.0.1:3000`).
- **VM (VMware / Hyper-V), NAT, Host-Only & Snapshot:** isolamento completo de máquinas virtuais e restauração rápida.
- **Windows Sandbox:** ambiente Windows descartável para testar arquivos/links suspeitos.

---

## 2. Trilha Prática em 6 Semanas (30–60 min/dia)

1. **Semana 1 — Terminal, Hardware & IA Local:** rodar `uv run streamlit run src/cyber_mentor/app.py`, observar `nvidia-smi` em tempo real e praticar 10 comandos essenciais no Ubuntu WSL2 (`pwd`, `ls -la`, `grep`, `chmod`, `ps aux`, `ss -tulnp`, `ip a`).
2. **Semana 2 — Git & GitHub Sem Medo:** adicionar anotações próprias em `knowledge_base/`, inspecionar `git status`/`git diff`, subir com `git subir` e testar o bloqueio automático de `.env`.
3. **Semana 3 — Python & Reconstrução do Zero:** ler `config.py`, `rag.py` e `app.py` pedindo explicações ao `cyber-tutor`, e criar um 2º mini-projeto do zero (`uv init` + analisador de `.log` com Ollama) subindo no GitHub.
4. **Semana 4 — Redes, Wireshark & Blue Team:** estudar **NIST CSF 2.0**, **NIST SP 800-61** e **MITRE ATT&CK** consultando sua IA, capturar pacotes no Wireshark (`dns`, `tcp.flags.syn == 1 and tcp.flags.ack == 0`) e praticar topologias no Packet Tracer.
5. **Semana 5 — Red Team Ético & Labs Isolados:** subir **OWASP Juice Shop** no Docker, consultar **NIST SP 800-115** e **OWASP Top 10/WSTG** no `cyber-tutor`, montar a VM Kali no VMware com *Snapshot* e rede *NAT / Host-Only*.
6. **Semana 6 — Segurança de IA & Apresentação:** estudar **OWASP Top 10 for LLM Applications**, implementar 1 melhoria própria no `cyber-mentor-ai` (ex.: modo Quiz ou exportar conversa) e treinar seu pitch técnico para portfólio/entrevistas.

---

## 3. Como Explicar Este Projeto em Entrevistas (Resumo)
- **O que é:** assistente de estudos de Cibersegurança 100% local (privado, zero custo de API), combinando `Modelfile` no Ollama (`qwen2.5:7b` na RTX 4060) + **RAG local** em ChromaDB com documentos oficiais Blue Team e Red Team.
- **Decisões técnicas:** Flash Attention + KV Cache `q8_0` na GPU (8 GB VRAM), embeddings ONNX leves na CPU (evitando troca de modelos na VRAM), `.gitignore` + trava pré-commit contra vazamento de segredos/pesos grandes, e labs de cibersegurança isolados via Docker (`127.0.0.1`), WSL2 (`.wslconfig`), Windows Sandbox e VMs `Host-Only`.
