"""Curriculo gamificado (6 modulos, 18 etapas, XP, patentes, conquistas) e Glossario interativo."""

from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from cyber_mentor.config import PROJECT_ROOT

PROGRESS_FILE = PROJECT_ROOT / ".user_progress.json"
DAILY_GOAL_TARGET = 20

ADAPTIVE_TIERS: dict[int, dict[str, Any]] = {
    1: {"tier": 1, "label": "Guiado", "desc": "Base guiada com foco em cenários visuais e reconhecimento."},
    2: {"tier": 2, "label": "Operacional", "desc": "Ritmo operacional equilibrando comandos, lacunas e defesa."},
    3: {"tier": 3, "label": "Desafio SOC/Pentest", "desc": "Alta exigência: prioriza construção ativa, resposta e diagnóstico."},
}

MODULES: list[dict[str, Any]] = [
    {
        "id": "mod1",
        "week": "Módulo 1",
        "title": "Sua Máquina, GPU e Terminal",
        "subtitle": "Entenda hardware de IA (VRAM/CUDA), Ollama e primeiros passos no Linux WSL2.",
        "team": "geral",
        "badge": {"id": "badge_hw", "icon": "⚡", "name": "Piloto de GPU", "desc": "Completou o Módulo 1 (Hardware & Terminal)"},
        "steps": [
            {
                "id": "m1_s1",
                "title": "Ver a RTX 4060 trabalhando ao vivo (VRAM & CUDA)",
                "xp": 100,
                "team": "geral",
                "summary": "Entenda a diferença entre CPU, GPU, RAM e VRAM e acompanhe sua RTX 4060 gerar respostas a ~45 tokens/s.",
                "command": "nvidia-smi",
                "chat_prompt": "Explique como se eu fosse iniciante o papel da minha RTX 4060 (8 GB VRAM + CUDA) versus meu processador Ryzen 5 5500X3D quando o CyberMentor AI responde uma pergunta.",
            },
            {
                "id": "m1_s2",
                "title": "Dominar os 3 comandos essenciais do Ollama",
                "xp": 100,
                "team": "geral",
                "summary": "Saiba listar modelos, testar o cyber-tutor pelo terminal e confirmar '100% GPU' no ollama ps.",
                "command": "ollama list && ollama ps",
                "chat_prompt": "Me explique o que é o Ollama, o que significa quantização (Q4_K_M / Q8_0) e por que ativamos Flash Attention e KV Cache na RTX 4060.",
            },
            {
                "id": "m1_s3",
                "title": "Primeiro acesso ao Linux (Ubuntu no WSL2)",
                "xp": 150,
                "team": "geral",
                "summary": "Crie seu usuário Linux no WSL2 e pratique 6 comandos fundamentais: pwd, ls -la, grep, ps aux, ss -tulnp e ip a.",
                "command": "wsl -d Ubuntu-24.04",
                "chat_prompt": "Sou iniciante no Linux. Explique para que servem os comandos pwd, ls -la, grep, chmod, ps aux e ss -tulnp com exemplos curtos de Cibersegurança.",
            },
        ],
    },
    {
        "id": "mod_linux",
        "week": "Módulo 2",
        "title": "Linux do Zero ao Terminal Confiante",
        "subtitle": "A base obrigatória antes de ataque e defesa: pastas, comandos, pipes, permissões, processos e Bash.",
        "team": "linux",
        "badge": {"id": "badge_linux", "icon": "🐧", "name": "Mestre do Terminal", "desc": "Completou o Módulo 2 (Linux do Zero)"},
        "steps": [
            {
                "id": "mlin_s1",
                "title": "Árvore de Diretórios (/ /etc /var/log) e os 12 Primeiros Comandos",
                "xp": 100,
                "team": "linux",
                "summary": "Perca o medo da tela preta: entenda onde ficam configurações e logs no Linux e navegue com pwd, ls -la, cd, mkdir, cat, cp, mv e nano.",
                "command": "pwd && ls -la ~ && ls /etc /var/log",
                "chat_prompt": "Sou iniciante absoluto em Linux. Me ensine de forma bem simples como funciona a árvore de diretórios (/, /home, /etc, /var/log, /tmp) e dê uma mini prática guiada com pwd, ls -la, cd, mkdir, touch, cat e nano.",
            },
            {
                "id": "mlin_s2",
                "title": "Buscas, Filtros e Pipes (|, >, grep, find, tail)",
                "xp": 150,
                "team": "linux",
                "summary": "Aprenda a conectar comandos com o pipe '|' para filtrar textos, achar arquivos escondidos e ler logs como um profissional.",
                "command": 'cat /etc/passwd | grep "/bin/bash"',
                "chat_prompt": "Explique para um iniciante o que são pipes (|), redirecionamentos (> e >>) e como usar grep, find e tail com 5 exemplos práticos que eu posso testar agora no meu Ubuntu WSL2.",
            },
            {
                "id": "mlin_s3",
                "title": "Usuários, sudo e Permissões Linux (rwx, chmod, chown, SUID)",
                "xp": 150,
                "team": "linux",
                "summary": "Decifre códigos como -rwxr-xr-- e chmod 600/755, entenda o poder do root/sudo e por que permissões mal feitas causam invasões.",
                "command": "whoami && id && ls -la ~/.ssh",
                "chat_prompt": "Me explique passo a passo como ler permissões no Linux (-rwxr-xr--), como calcular chmod 600 e 755, o que faz o sudo e o que é o bit SUID com exemplos simples.",
            },
            {
                "id": "mlin_s4",
                "title": "Processos, Serviços, Redes no Linux e Seu 1º Script Bash",
                "xp": 200,
                "team": "linux",
                "summary": "Veja processos e portas abertas (ps aux, ss -tulnp, ip a), gerencie pacotes com apt e escreva seu primeiro script executável .sh.",
                "command": "ip a && ss -tulnp && ps aux | head -n 15",
                "chat_prompt": "Me ensine os comandos essenciais de processos, serviços (systemctl), apt e redes no Linux (ip a, ss -tulnp, curl) e me ajude a criar e rodar meu primeiro script Bash (.sh) no Ubuntu WSL2.",
            },
        ],
    },
    {
        "id": "mod2",
        "week": "Módulo 3",
        "title": "Git, GitHub e Segurança no Código",
        "subtitle": "Versionamento profissional, portfólio público e proteção contra vazamento de segredos.",
        "team": "geral",
        "badge": {"id": "badge_git", "icon": "🔐", "name": "Guardião do Repo", "desc": "Completou o Módulo 2 (Git & DevSecOps)"},
        "steps": [
            {
                "id": "m2_s1",
                "title": "Entender Commit, Branch, Push e .gitignore",
                "xp": 100,
                "team": "geral",
                "summary": "Compreenda por que código/Modelfile vão para o GitHub enquanto .venv, .env e arquivos .gguf ficam fora.",
                "command": "git status && git log -n 3 --oneline",
                "chat_prompt": "Explique de forma simples o que é Git, GitHub, commit, branch, push e por que nunca subimos .env, chaves privadas ou pesos .gguf para o GitHub.",
            },
            {
                "id": "m2_s2",
                "title": "Testar a trava de segurança do comando git subir",
                "xp": 150,
                "team": "geral",
                "summary": "Crie uma anotação em knowledge_base/, use git subir para atualizar seu GitHub e entenda como a checagem pré-commit protege contra vazamentos.",
                "command": 'git subir "docs: minhas anotacoes de estudo"',
                "chat_prompt": "Por que vazar arquivos .env ou chaves SSH/API no GitHub é um dos incidentes mais comuns em empresas? Quais boas práticas evitam isso?",
            },
            {
                "id": "m2_s3",
                "title": "Autenticação OAuth vs Senhas em Texto Claro",
                "xp": 100,
                "team": "geral",
                "summary": "Entenda como o GitHub CLI (gh) autentica via OAuth no Cofre de Credenciais do Windows.",
                "command": "gh auth status",
                "chat_prompt": "Explique para um iniciante o que é OAuth e por que autenticar o GitHub CLI via OAuth no Cofre de Credenciais é mais seguro do que digitar senha no terminal.",
            },
        ],
    },
    {
        "id": "mod3",
        "week": "Módulo 4",
        "title": "Python, RAG e Engenharia de IA",
        "subtitle": "Entenda por dentro como este site funciona e ganhe autonomia para criar outro do zero.",
        "team": "geral",
        "badge": {"id": "badge_ai", "icon": "🧠", "name": "Construtor de IA", "desc": "Completou o Módulo 3 (Python & RAG)"},
        "steps": [
            {
                "id": "m3_s1",
                "title": "Entender uv, pyproject.toml e ambientes isolados (.venv)",
                "xp": 100,
                "team": "geral",
                "summary": "Saiba por que cada projeto Python tem sua própria caixa de ferramentas (.venv) recriável com uv sync.",
                "command": "uv sync",
                "chat_prompt": "Explique o que é um ambiente virtual Python (.venv), o que fazem uv e pyproject.toml, e por que isso evita conflitos entre projetos.",
            },
            {
                "id": "m3_s2",
                "title": "Dominar o fluxo do RAG (Chunking → Embeddings → ChromaDB)",
                "xp": 150,
                "team": "geral",
                "summary": "Entenda como rag.py lê os PDFs oficiais, gera vetores ONNX na CPU (poupando VRAM!) e injeta as fontes no prompt.",
                "command": "uv run python scripts/smoke_test.py",
                "chat_prompt": "Explique passo a passo como funciona o RAG (Chunking, Embeddings, Banco Vetorial ChromaDB) usando uma analogia simples, e por que rodamos embeddings na CPU e o LLM na RTX 4060.",
            },
            {
                "id": "m3_s3",
                "title": "Desafio Prático: Criar seu 2º mini-projeto com Ollama",
                "xp": 200,
                "team": "geral",
                "summary": "Crie uma pasta nova com uv init, instale ollama e faça um script de 25 linhas que analisa logs suspeitos. Depois suba no GitHub!",
                "command": "uv init meu-analisador-logs && uv add ollama",
                "chat_prompt": "Me guie passo a passo, como iniciante, para criar um script Python bem simples (25 linhas) usando a biblioteca ollama que lê um arquivo .log e aponta tentativas suspeitas de login.",
            },
        ],
    },
    {
        "id": "mod4",
        "week": "Módulo 5",
        "title": "Redes, Wireshark & Blue Team (Defesa)",
        "subtitle": "Aprenda a enxergar o tráfego de rede e responder a incidentes usando NIST e MITRE ATT&CK.",
        "team": "blueteam",
        "badge": {"id": "badge_blue", "icon": "🛡️", "name": "Sentinela Blue Team", "desc": "Completou o Módulo 4 (Defesa & Redes)"},
        "steps": [
            {
                "id": "m4_s1",
                "title": "Fundamentos de Redes (TCP/IP, Portas, DNS e Wireshark)",
                "xp": 150,
                "team": "blueteam",
                "summary": "Abra o Wireshark, capture 30s de tráfego na Ethernet e filtre consultas DNS, handshakes TLS e pacotes SYN.",
                "command": 'Filtro Wireshark: tcp.flags.syn == 1 and tcp.flags.ack == 0',
                "chat_prompt": "Explique a diferença entre TCP e UDP, o Three-Way Handshake e mostre 5 filtros práticos do Wireshark para um analista Blue Team iniciante.",
            },
            {
                "id": "m4_s2",
                "title": "NIST CSF 2.0 e Resposta a Incidentes (NIST SP 800-61)",
                "xp": 200,
                "team": "blueteam",
                "summary": "Estude os 2 PDFs oficiais do NIST carregados na sua IA: funções de defesa e ciclo completo de resposta a incidentes.",
                "command": "Modo Blue Team no Chat (PDFs NIST_CSF_2.0 e NIST_SP_800-61r3)",
                "chat_prompt": "Com base nos documentos oficiais NIST CSF 2.0 e NIST SP 800-61r3 da minha base, explique as funções principais do NIST CSF 2.0 e as etapas de Resposta a Incidentes com exemplos práticos.",
            },
            {
                "id": "m4_s3",
                "title": "MITRE ATT&CK: Táticas, Técnicas e Detecção",
                "xp": 150,
                "team": "blueteam",
                "summary": "Entenda como o MITRE ATT&CK conecta o comportamento de invasores às regras de detecção de um SOC.",
                "command": "PDF: blueteam/MITRE_ATTACK_Design_and_Philosophy.pdf",
                "chat_prompt": "Baseado no PDF MITRE ATT&CK Design and Philosophy da minha base, explique o que são Táticas e Técnicas no MITRE ATT&CK e como o Blue Team usa isso para melhorar detecções.",
            },
        ],
    },
    {
        "id": "mod5",
        "week": "Módulo 6",
        "title": "Red Team Ético & Laboratórios Isolados",
        "subtitle": "Teste vulnerabilidades reais em containers Docker e VMs isoladas sem nenhum risco ao host.",
        "team": "redteam",
        "badge": {"id": "badge_red", "icon": "🎯", "name": "Operador Red Team", "desc": "Completou o Módulo 5 (Pentest Ético & Labs)"},
        "steps": [
            {
                "id": "m5_s1",
                "title": "Subir o OWASP Juice Shop no Docker (Lab Web Isolado)",
                "xp": 150,
                "team": "redteam",
                "summary": "Rode uma aplicação web vulnerável oficial presa em 127.0.0.1:3000 e destrua tudo ao encerrar.",
                "command": "docker run --rm -p 127.0.0.1:3000:3000 bkimminich/juice-shop",
                "chat_prompt": "Explique o que é o OWASP Juice Shop no Docker, por que usamos 127.0.0.1:3000 para segurança, e dê um roteiro ético dos 3 primeiros conceitos do OWASP Top 10 (SQLi, IDOR e XSS) e como corrigir no código.",
            },
            {
                "id": "m5_s2",
                "title": "Metodologia de Pentest (NIST SP 800-115 & OWASP WSTG)",
                "xp": 200,
                "team": "redteam",
                "summary": "Domine as fases formais de um teste técnico de segurança: Revisão, Reconhecimento, Enumeração, Validação e Relatório.",
                "command": "PDFs: NIST_SP_800-115 e OWASP_WSTG",
                "chat_prompt": "Segundo o NIST SP 800-115 e o OWASP WSTG da minha base, quais são as fases de um teste técnico de segurança ético e o que é feito em cada fase?",
            },
            {
                "id": "m5_s3",
                "title": "Isolamento de VMs (VMware / Kali, NAT vs Host-Only e Snapshots)",
                "xp": 200,
                "team": "redteam",
                "summary": "Configure sua VM Kali em C:\\Users\\Administrator\\VMs com Snapshot limpo e teste o Windows Sandbox.",
                "command": "WindowsSandbox.exe / VMware Workstation Pro",
                "chat_prompt": "Explique a diferença entre rede NAT, Host-Only e Bridged no VMware/Hyper-V, por que nunca usar Bridged em VMs vulneráveis, e quando usar Windows Sandbox.",
            },
        ],
    },
    {
        "id": "mod6",
        "week": "Módulo 7",
        "title": "Segurança de IA & Apresentação Profissional",
        "subtitle": "Diferencial raro de mercado: OWASP LLM Top 10 + domínio para entrevistas e portfólio.",
        "team": "redteam",
        "badge": {"id": "badge_master", "icon": "🏆", "name": "Arquiteto AI-Cyber", "desc": "Completou toda a trilha do CyberMentor AI!"},
        "steps": [
            {
                "id": "m6_s1",
                "title": "OWASP Top 10 for LLM Applications (Prompt Injection & RAG)",
                "xp": 200,
                "team": "redteam",
                "summary": "Aprenda os principais riscos de sistemas de IA modernos (LLM01 Prompt Injection, vazamento de dados, envenenamento).",
                "command": "PDF: redteam/OWASP_Top10_for_LLM_Apps.pdf",
                "chat_prompt": "Baseado no PDF OWASP Top 10 for LLM Applications da minha base, explique os 5 riscos mais importantes (especialmente LLM01 Prompt Injection) e como proteger um sistema RAG como o meu CyberMentor AI.",
            },
            {
                "id": "m6_s2",
                "title": "Simulado de Entrevista Técnica com o CyberMentor",
                "xp": 200,
                "team": "geral",
                "summary": "Treine explicar sua arquitetura (RTX 4060, RAG na CPU, FastAPI, Ollama, Blue/Red Team) respondendo perguntas reais de entrevista.",
                "command": "Modo Quiz no Chat",
                "chat_prompt": "Atue como um recrutador técnico de Cibersegurança e IA Júnior. Faça 1 pergunta por vez sobre o meu projeto CyberMentor AI (RAG, Ollama, VRAM, Git, NIST, OWASP) e me dê feedback construtivo após cada resposta.",
            },
            {
                "id": "m6_s3",
                "title": "Publicar sua própria melhoria no GitHub",
                "xp": 250,
                "team": "geral",
                "summary": "Adicione um novo PDF ou melhoria pessoal ao projeto e publique seu próprio commit no GitHub com git subir!",
                "command": 'git subir "feat: minha primeira melhoria propria"',
                "chat_prompt": "Me sugira 3 melhorias simples e legais que eu (como iniciante em Python) posso adicionar no meu projeto CyberMentor AI para destacar ainda mais no GitHub.",
            },
        ],
    },
]

GLOSSARY: list[dict[str, str]] = [
    # Hardware & GPU
    {"term": "VRAM", "category": "Hardware & GPU", "definition": "Memória dedicada ultrarrápida dentro da placa de vídeo (8 GB na sua RTX 4060). Um LLM só roda rápido quando cabe na VRAM.", "analogy": "A bancada da cozinha: se tudo couber nela, o prato sai voando; se precisar ir na despensa (RAM), fica 5× mais lento."},
    {"term": "CUDA", "category": "Hardware & GPU", "definition": "Plataforma da NVIDIA que permite a programas de IA (Ollama, PyTorch) executarem bilhões de cálculos em paralelo na GPU.", "analogy": "O idioma oficial que a RTX 4060 entende para fazer matemática de IA."},
    {"term": "Tensor Cores / FP16", "category": "Hardware & GPU", "definition": "Núcleos especializados da RTX 4060 em operações de matrizes de 16 bits para acelerar redes neurais.", "analogy": "Uma calculadora científica turbo dedicada só a multiplicações de IA."},
    {"term": "HAGS", "category": "Hardware & GPU", "definition": "Hardware-Accelerated GPU Scheduling — permite à GPU organizar sua própria fila de memória e tarefas no Windows.", "analogy": "A cozinha gerencia a própria fila de pedidos sem esperar o garçom."},
    {"term": "Pagefile", "category": "Hardware & GPU", "definition": "Arquivo de memória virtual no SSD usado como apoio automático caso a RAM física de 32 GB chegue perto do limite.", "analogy": "Uma mesa auxiliar de emergência para VMs e containers nunca travarem o PC."},
    {"term": "DNS (1.1.1.1 / 9.9.9.9)", "category": "Hardware & GPU", "definition": "Traduz nomes de sites (github.com) em endereços IP. Cloudflare (1.1.1.1) dá velocidade; Quad9 (9.9.9.9) bloqueia domínios maliciosos.", "analogy": "A agenda telefônica da internet com filtro contra números golpistas."},
    # IA & RAG
    {"term": "LLM", "category": "IA & RAG", "definition": "Large Language Model (ex.: qwen2.5:7b = 7 bilhões de parâmetros). Modelo treinado para entender e gerar texto/código.", "analogy": "Um especialista que leu milhões de livros e formula respostas palavra por palavra."},
    {"term": "Token & tokens/s", "category": "IA & RAG", "definition": "Pedaço de palavra (~3–4 letras em português). Sua RTX 4060 gera ~45 tokens/s (~30 palavras por segundo).", "analogy": "A velocidade de digitação da sua IA."},
    {"term": "Quantização (Q4_K_M / Q8_0)", "category": "IA & RAG", "definition": "Compressão inteligente dos números do modelo para caber em 8 GB de VRAM mantendo ~98% da qualidade.", "analogy": "Comprimir um áudio gigante de estúdio para um formato leve de altíssima fidelidade."},
    {"term": "Flash Attention & KV Cache", "category": "IA & RAG", "definition": "Otimizações da GPU que reduzem drasticamente o uso de VRAM em conversas e documentos longos.", "analogy": "Compactar suas anotações na bancada para caber mais contexto."},
    {"term": "Ollama & Modelfile", "category": "IA & RAG", "definition": "Motor que roda LLMs localmente via API (localhost:11434) e receita de texto que define personalidade/regras do cyber-tutor.", "analogy": "O motor do carro (Ollama) + o perfil de cargo do professor (Modelfile)."},
    {"term": "RAG", "category": "IA & RAG", "definition": "Retrieval-Augmented Generation: busca trechos nos seus próprios PDFs oficiais antes de responder, reduzindo alucinações.", "analogy": "Fazer uma prova com consulta aos livros oficiais (NIST/MITRE/OWASP) citando a página."},
    {"term": "Chunking", "category": "IA & RAG", "definition": "Dividir PDFs grandes em trechos menores (~900 caracteres) com sobreposição (overlap) para busca precisa.", "analogy": "Transformar um livro de 200 páginas em fichas de resumo numeradas."},
    {"term": "Embeddings & ChromaDB", "category": "IA & RAG", "definition": "Embeddings viram texto em vetores numéricos de significado; ChromaDB guarda e encontra os trechos mais próximos em milissegundos.", "analogy": "Um bibliotecário com GPS que acha exatamente as 4 fichas certas no meio de 2.500."},
    {"term": "ONNX (na CPU)", "category": "IA & RAG", "definition": "Motor leve usado nos embeddings para rodar na CPU (~15 ms), deixando 100% da VRAM da RTX 4060 livre para o LLM.", "analogy": "Um assistente busca os livros enquanto o especialista fica focado só em responder."},
    {"term": "PyTorch & QLoRA", "category": "IA & RAG", "definition": "Biblioteca de deep learning na GPU e técnica 4-bit para treinar/especializar adaptadores de LLMs em placas de 8 GB.", "analogy": "Enviar o modelo para uma pós-graduação dedicada (além da prova com consulta do RAG)."},
    # Git & Python
    {"term": "uv & .venv", "category": "Git & Python", "definition": "Gerenciador ultrarrápido de pacotes Python e pasta de ambiente virtual isolado para cada projeto.", "analogy": "Uma caixa de ferramentas exclusiva para cada projeto, sem misturar peças."},
    {"term": "FastAPI & SSE", "category": "Git & Python", "definition": "Framework web Python de alta performance que entrega a interface e faz streaming (Server-Sent Events) das respostas em tempo real.", "analogy": "O garçom expresso que entrega cada palavra da IA assim que ela fica pronta."},
    {"term": "Git & GitHub", "category": "Git & Python", "definition": "Git controla versões localmente; GitHub hospeda seu código na nuvem como portfólio público.", "analogy": "Sistema de saves do seu código (Git) + nuvem/vitrine profissional (GitHub)."},
    {"term": "Commit / Branch / Push", "category": "Git & Python", "definition": "Commit grava um ponto da história; Branch (main) é a linha do tempo; Push envia para o GitHub.", "analogy": "Salvar o jogo → escolher a linha do tempo → sincronizar na nuvem."},
    {"term": ".gitignore", "category": "Git & Python", "definition": "Lista de arquivos que o Git ignora sempre (.venv, .chroma_db, .env, pesos .gguf e chaves privadas).", "analogy": "Lista de itens proibidos na mala para nunca vazar segredos nem travar o upload."},
    {"term": "GitHub CLI (gh) & OAuth", "category": "Git & Python", "definition": "Ferramenta de terminal autenticada pelo navegador que permite ao comando 'git subir' criar e enviar repos automaticamente.", "analogy": "Crachá digital criptografado no Cofre do Windows sem precisar digitar senha."},
    # Linux & Terminal
    {"term": "Shell / Bash", "category": "Linux & Terminal", "definition": "Interpretador de comandos do Linux (a tela de texto onde você digita comandos e escreve scripts .sh de automação).", "analogy": "O tradutor que lê o que você digita e manda o sistema operacional executar."},
    {"term": "Root & sudo", "category": "Linux & Terminal", "definition": "root é o superadministrador com poder total no Linux; sudo permite executar 1 comando pontual com privilégio administrativo de forma segura.", "analogy": "A chave mestra do prédio: você só pega na portaria (sudo) quando precisa abrir uma sala restrita."},
    {"term": "Árvore Linux (/ /etc /var/log)", "category": "Linux & Terminal", "definition": "Estrutura única de pastas a partir da raiz '/': /etc guarda configurações, /var/log guarda registros de eventos e /home guarda arquivos dos usuários.", "analogy": "Um prédio organizado por andares fixos: configurações sempre no andar /etc e câmeras/registros no /var/log."},
    {"term": "Permissões (rwx / chmod)", "category": "Linux & Terminal", "definition": "Define quem pode Ler (r=4), Escrever (w=2) ou Executar (x=1) um arquivo: Dono, Grupo e Outros. chmod altera essas permissões (ex.: chmod 600 ou 755).", "analogy": "Crachás de acesso em cada pasta definindo quem só olha, quem altera e quem pode ligar a máquina."},
    {"term": "Pipe (|) & grep", "category": "Linux & Terminal", "definition": "O pipe '|' envia a saída de um comando direto para a entrada de outro; grep filtra linhas que contêm um texto específico.", "analogy": "Uma linha de montagem: o primeiro comando despeja os dados no tubo (|) e o grep separa só o que interessa."},
    {"term": "systemd & systemctl", "category": "Linux & Terminal", "definition": "Gerenciador de serviços em segundo plano no Linux (como SSH, banco de dados, servidor web). Usado para iniciar, parar e checar status.", "analogy": "O painel de disjuntores que liga, desliga e monitora os serviços do servidor."},
    {"term": "SSH (Porta 22)", "category": "Linux & Terminal", "definition": "Secure Shell — protocolo criptografado para controlar servidores e VMs Linux remotamente pelo terminal usando senha ou chaves públicas/privadas.", "analogy": "Um túnel blindado de controle remoto para administrar outro computador."},
    {"term": "Bit SUID", "category": "Linux & Terminal", "definition": "Permissão especial no Linux que faz um programa rodar com os privilégios do dono (geralmente root). Muito auditado em segurança.", "analogy": "Um funcionário comum autorizado a usar temporariamente o crachá do diretor só para uma tarefa específica."},
    # Cibersegurança & Labs
    {"term": "Blue Team", "category": "Cibersegurança & Labs", "definition": "Equipe de defesa: monitoramento (SIEM), hardening, análise de logs/pacotes e resposta a incidentes.", "analogy": "Os arquitetos, câmeras e bombeiros digitais que protegem a empresa."},
    {"term": "Red Team", "category": "Cibersegurança & Labs", "definition": "Equipe de ataque ético autorizado que testa sistemas (pentest) para descobrir falhas antes de criminosos.", "analogy": "Especialistas contratados pelo próprio banco para testar se o cofre tem brechas."},
    {"term": "Purple Team", "category": "Cibersegurança & Labs", "definition": "Integração entre ataque e defesa: cada técnica testada gera uma detecção melhor no Blue Team.", "analogy": "Treino conjunto onde ataque e defesa evoluem lado a lado."},
    {"term": "NIST CSF 2.0 & SP 800-61", "category": "Cibersegurança & Labs", "definition": "Frameworks internacionais de referência para gestão de riscos e Resposta a Incidentes.", "analogy": "Os manuais mundiais padrão-ouro de como organizar e defender uma empresa."},
    {"term": "MITRE ATT&CK", "category": "Cibersegurança & Labs", "definition": "Matriz global de táticas e técnicas usadas por invasores reais — linguagem comum de Blue e Red Team.", "analogy": "A enciclopédia oficial de jogadas de ataque e como detectá-las."},
    {"term": "OWASP Top 10 & WSTG", "category": "Cibersegurança & Labs", "definition": "Os 10 riscos mais críticos em aplicações web (SQLi, IDOR, XSS) e o guia completo de testes de segurança.", "analogy": "A bíblia de segurança para sites, APIs e sistemas web."},
    {"term": "OWASP LLM Top 10", "category": "Cibersegurança & Labs", "definition": "Principais vulnerabilidades de aplicações com IA, como Prompt Injection (LLM01) e vazamento de dados no RAG.", "analogy": "O manual de cibersegurança criado especificamente para proteger IAs."},
    {"term": "WSL2", "category": "Cibersegurança & Labs", "definition": "Windows Subsystem for Linux 2 — roda Ubuntu e Kali Linux nativos dentro do Windows com acesso à RTX 4060.", "analogy": "Um escritório Linux completo acoplado dentro da sua casa Windows."},
    {"term": "Docker (Container)", "category": "Cibersegurança & Labs", "definition": "Empacota apps/labs (ex.: OWASP Juice Shop) em caixas isoladas que sobem e somem em 1 comando.", "analogy": "Contêiner padronizado que roda limpo sem bagunçar seu Windows."},
    {"term": "NAT vs Host-Only vs Bridged", "category": "Cibersegurança & Labs", "definition": "NAT sai para internet protegido; Host-Only isola 100% no seu PC; Bridged expõe na rede doméstica (evitar em alvos vulneráveis).", "analogy": "Três níveis de porta trancada entre seu laboratório e a rede da sua casa."},
    {"term": "Snapshot & Windows Sandbox", "category": "Cibersegurança & Labs", "definition": "Snapshot salva o estado exato de uma VM para restaurar em segundos; Sandbox é um Windows descartável que zera ao fechar.", "analogy": "Checkpoint de videogame (Snapshot) e sala de quarentena descartável (Sandbox)."},
    {"term": "Wireshark", "category": "Cibersegurança & Labs", "definition": "Analisador de pacotes de rede que mostra TCP, UDP, DNS, HTTP e TLS passando em tempo real.", "analogy": "Um microscópio para enxergar exatamente o que trafega na rede."},
]


BUILTIN_SRS_DECK: list[dict[str, str]] = [
    # Linux & Terminal
    {"id": "srs_lin_1", "front": "chmod 600 ~/.ssh/id_ed25519", "back": "Permissão leitura+escrita apenas para o dono (6=rw-, 0=---, 0=---). Obrigatório para chaves SSH privadas.", "category": "Linux", "tag": "Permissões"},
    {"id": "srs_lin_2", "front": "ss -tulnp", "back": "Lista portas TCP (-t) e UDP (-u) em escuta (-l), numéricas (-n) com o processo dono (-p).", "category": "Linux", "tag": "Redes Linux"},
    {"id": "srs_lin_3", "front": "grep -i 'Failed password' /var/log/auth.log", "back": "Filtra tentativas falhas de autenticação SSH ignorando maiúsculas/minúsculas nos logs do sistema.", "category": "Linux", "tag": "Logs"},
    {"id": "srs_lin_4", "front": "tail -f /var/log/syslog", "back": "Acompanha novas linhas de log em tempo real conforme os serviços gravam eventos.", "category": "Linux", "tag": "Logs"},
    {"id": "srs_lin_5", "front": "Bit SUID (Set User ID)", "back": "Permissão especial que executa um binário com os privilégios do dono (geralmente root). Vetor clássico de escalada local.", "category": "Linux", "tag": "Hardening"},
    {"id": "srs_lin_6", "front": "find / -perm -4000 2>/dev/null", "back": "Localiza binários com bit SUID no sistema descartando erros de permissão (stderr) em /dev/null.", "category": "Linux", "tag": "Auditoria"},
    {"id": "srs_lin_7", "front": "Diretórios /etc vs /var/log vs /tmp", "back": "/etc guarda configurações; /var/log guarda registros de eventos; /tmp é pasta temporária gravável por todos.", "category": "Linux", "tag": "Hierarquia"},
    {"id": "srs_lin_8", "front": "curl -I https://alvo", "back": "Faz requisição HTTP HEAD para inspecionar cabeçalhos de segurança (HSTS, CSP, Server) sem baixar o corpo.", "category": "Linux", "tag": "HTTP"},
    # Redes & Portas
    {"id": "srs_net_1", "front": "Portas 22, 53, 80 e 443", "back": "22 = SSH (acesso remoto seguro), 53 = DNS (nomes -> IP), 80 = HTTP (texto claro), 443 = HTTPS (TLS).", "category": "Redes", "tag": "Portas"},
    {"id": "srs_net_2", "front": "Three-Way Handshake (TCP)", "back": "Sequência SYN -> SYN-ACK -> ACK que estabelece uma conexão TCP confiável antes da troca de dados.", "category": "Redes", "tag": "TCP/IP"},
    {"id": "srs_net_3", "front": "Filtro Wireshark: tcp.flags.syn == 1 and tcp.flags.ack == 0", "back": "Isola pacotes iniciais SYN sem ACK, ideal para detectar varreduras de porta (SYN Scan) na rede.", "category": "Redes", "tag": "Wireshark"},
    {"id": "srs_net_4", "front": "Filtro Wireshark: dns || tls.handshake.type == 1", "back": "Exibe consultas DNS e pacotes Client Hello TLS (SNI), revelando domínios acessados mesmo sob HTTPS.", "category": "Redes", "tag": "Wireshark"},
    {"id": "srs_net_5", "front": "Segmentação de Rede (VLAN)", "back": "Separa zonas corporativas (usuários, servidores, IoT) para conter movimentação lateral em caso de invasão.", "category": "Redes", "tag": "Defesa"},
    {"id": "srs_net_6", "front": "DNS Seguro (Quad9 9.9.9.9)", "back": "Resolvedor DNS que bloqueia automaticamente domínios conhecidos de phishing, malware e C2.", "category": "Redes", "tag": "Defesa"},
    # Blue Team & SOC
    {"id": "srs_blue_1", "front": "NIST CSF 2.0 — 6 Funções", "back": "Govern (central), Identify, Protect, Detect, Respond e Recover — padrão mundial de gestão de cibersegurança.", "category": "Blue Team", "tag": "NIST"},
    {"id": "srs_blue_2", "front": "Ciclo NIST SP 800-61 (Resposta a Incidentes)", "back": "Preparação -> Detecção e Análise -> Contenção, Erradicação e Recuperação -> Atividade Pós-Incidente (Lições Aprendidas).", "category": "Blue Team", "tag": "IR"},
    {"id": "srs_blue_3", "front": "SIEM (Security Information and Event Management)", "back": "Plataforma que centraliza logs (firewall, EDR, AD, nuvem) e correlaciona eventos para disparar alertas no SOC.", "category": "Blue Team", "tag": "SOC"},
    {"id": "srs_blue_4", "front": "MITRE ATT&CK: Tática vs Técnica", "back": "Tática = objetivo do invasor (ex.: Persistence); Técnica = como ele executa (ex.: Scheduled Task) para guiar detecções.", "category": "Blue Team", "tag": "MITRE"},
    {"id": "srs_blue_5", "front": "Zero Trust Architecture", "back": "Nunca confie implicitamente na rede interna: valide identidade, dispositivo e menor privilégio em toda requisição.", "category": "Blue Team", "tag": "Arquitetura"},
    {"id": "srs_blue_6", "front": "Tríade CIA", "back": "Confidencialidade (sigilo), Integridade (não adulteração) e Disponibilidade (acesso contínuo aos sistemas).", "category": "Blue Team", "tag": "Fundamentos"},
    {"id": "srs_blue_7", "front": "Regra de Backup 3-2-1 Imutável", "back": "3 cópias dos dados, em 2 mídias diferentes, sendo 1 offline/imutável para resistir a ataques de ransomware.", "category": "Blue Team", "tag": "Recuperação"},
    {"id": "srs_blue_8", "front": "Playbook de Triagem de Phishing", "back": "Checar SPF/DKIM/DMARC, cabeçalhos Received, reputação de domínios/links em sandbox e bloquear remetente no gateway.", "category": "Blue Team", "tag": "SOC"},
    # Web / OWASP / AppSec
    {"id": "srs_web_1", "front": "SQL Injection (SQLi) — Correção", "back": "Usar consultas parametrizadas (Prepared Statements / ORM) para separar comandos SQL dos dados do usuário.", "category": "OWASP", "tag": "AppSec"},
    {"id": "srs_web_2", "front": "Cross-Site Scripting (XSS) — Correção", "back": "Aplicar Output Encoding contextual (escapar HTML/JS) e configurar cabeçalho Content-Security-Policy (CSP).", "category": "OWASP", "tag": "AppSec"},
    {"id": "srs_web_3", "front": "IDOR / Broken Access Control (OWASP #1)", "back": "Falha ao alterar IDs na URL/API acessando dados alheios. Correção: validar propriedade e autorização no backend sempre.", "category": "OWASP", "tag": "AppSec"},
    {"id": "srs_web_4", "front": "CSRF (Cross-Site Request Forgery)", "back": "Site malicioso induz navegador autenticado a enviar ação indesejada. Correção: token anti-CSRF + cookie SameSite.", "category": "OWASP", "tag": "AppSec"},
    {"id": "srs_web_5", "front": "Hash Seguro de Senhas", "back": "Usar Argon2id ou bcrypt com salt aleatório por usuário — nunca MD5, SHA-1 puro ou Base64.", "category": "OWASP", "tag": "Criptografia"},
    {"id": "srs_web_6", "front": "Defesa em Profundidade (Defense in Depth)", "back": "Empilhar múltiplas camadas independentes (MFA, WAF, rede segmentada, EDR, SIEM, backup) para eliminar ponto único de falha.", "category": "OWASP", "tag": "Arquitetura"},
    # Red Team & Labs
    {"id": "srs_red_1", "front": "Rules of Engagement (Escopo Autorizado)", "back": "Documento formal assinado antes de qualquer pentest definindo alvos permitidos, janela de horário e limites legais.", "category": "Red Team", "tag": "Ética"},
    {"id": "srs_red_2", "front": "Rede Host-Only vs NAT vs Bridged", "back": "Host-Only isola VMs no seu PC; NAT permite só saída; Bridged expõe na rede local (nunca usar em alvos vulneráveis).", "category": "Red Team", "tag": "Labs"},
    {"id": "srs_red_3", "front": "docker run --rm -p 127.0.0.1:3000:3000", "back": "Sobe lab local (Juice Shop) preso estritamente em localhost (127.0.0.1) e remove o container ao encerrar (--rm).", "category": "Red Team", "tag": "Docker"},
    {"id": "srs_red_4", "front": "Burp Suite Proxy", "back": "Proxy interceptador HTTP/HTTPS usado em laboratórios autorizados para inspecionar requisições, cookies e respostas.", "category": "Red Team", "tag": "Web Pentest"},
    # DevSecOps & AI Security
    {"id": "srs_ai_1", "front": "OWASP LLM01: Prompt Injection", "back": "Entrada maliciosa (direta ou via documento no RAG) tenta sobrescrever instruções de sistema do LLM.", "category": "AI Security", "tag": "OWASP LLM"},
    {"id": "srs_ai_2", "front": "OWASP LLM06: Excessive Agency", "back": "Dar ferramentas de escrita/execução irrestritas a agentes de IA. Correção: menor privilégio e aprovação humana.", "category": "AI Security", "tag": "OWASP LLM"},
    {"id": "srs_ai_3", "front": "Segredo Vazado no GitHub — Ação Imediata", "back": "Revogar e rotacionar a credencial imediatamente! Apagar em novo commit não remove o histórico do Git.", "category": "DevSecOps", "tag": "Git"},
    {"id": "srs_ai_4", "front": "Embeddings na CPU (ONNX) + LLM na GPU (VRAM)", "back": "Mantém 100% da VRAM livre para o modelo local gerar tokens rápido enquanto o RAG busca trechos em ~15 ms na CPU.", "category": "AI Security", "tag": "RAG Local"},
]


def get_ordered_step_ids() -> list[str]:
    return [s["id"] for m in MODULES for s in m["steps"]]


def _default_progress() -> dict[str, Any]:
    return {
        "completed": [],
        "study_days": [],
        "quiz_scores": {},
        "placement": None,
        "free_mode": False,
        "lessons_completed": [],
        "daily_activities": {},
        "recent_answers": [],
        "adaptive_tier": 1,
        "srs_state": {},
        "mined_cards": [],
        "srs_reviews": 0,
        "bonus_xp": 0,
    }


def _load_raw_progress() -> dict[str, Any]:
    base = _default_progress()
    if not PROGRESS_FILE.exists():
        return base
    try:
        data = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return base
        scores = data.get("quiz_scores", {})
        if not isinstance(scores, dict):
            scores = {}
        daily = data.get("daily_activities", {})
        if not isinstance(daily, dict):
            daily = {}
        srs_state = data.get("srs_state", {})
        if not isinstance(srs_state, dict):
            srs_state = {}
        mined = data.get("mined_cards", [])
        if not isinstance(mined, list):
            mined = []
        recent = data.get("recent_answers", [])
        if not isinstance(recent, list):
            recent = []
        placement = data.get("placement")
        if placement is not None and not isinstance(placement, dict):
            placement = None
        return {
            "completed": list(dict.fromkeys(data.get("completed", []))),
            "study_days": list(dict.fromkeys(data.get("study_days", []))),
            "quiz_scores": scores,
            "placement": placement,
            "free_mode": bool(data.get("free_mode", False)),
            "lessons_completed": list(dict.fromkeys(data.get("lessons_completed", []))),
            "daily_activities": daily,
            "recent_answers": [bool(x) for x in recent[-40:]],
            "adaptive_tier": max(1, min(3, int(data.get("adaptive_tier", 1) or 1))),
            "srs_state": srs_state,
            "mined_cards": mined,
            "srs_reviews": max(0, int(data.get("srs_reviews", 0) or 0)),
            "bonus_xp": max(0, int(data.get("bonus_xp", 0) or 0)),
        }
    except Exception:
        return base


def load_progress() -> dict[str, Any]:
    return _load_raw_progress()


def _save_raw_progress(data: dict[str, Any]) -> None:
    PROGRESS_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def save_progress(data: dict[str, Any]) -> None:
    _save_raw_progress(data)


def find_step(step_id: str) -> tuple[str, dict[str, Any]] | None:
    for mod in MODULES:
        for s in mod["steps"]:
            if s["id"] == step_id:
                return mod["id"], s
    return None


def is_step_unlocked(step_id: str, raw: dict[str, Any] | None = None) -> bool:
    data = raw if raw is not None else _load_raw_progress()
    if data.get("free_mode"):
        return True
    ordered = get_ordered_step_ids()
    if step_id not in ordered:
        return False
    idx = ordered.index(step_id)
    if idx == 0:
        return True
    placement = data.get("placement") or {}
    if placement.get("completed"):
        unlocked_until = int(placement.get("unlocked_until_index", 0) or 0)
        if idx <= unlocked_until:
            return True
    completed_set = set(data.get("completed", []))
    if step_id in completed_set:
        return True
    return ordered[idx - 1] in completed_set


def _compute_rank(xp: int) -> dict[str, Any]:
    tiers = [
        (0, 1, "Recruta Cyber", 400),
        (400, 2, "Operador Linux & IA", 1000),
        (1000, 3, "Analista Jr.", 1750),
        (1750, 4, "Especialista Purple", 2600),
        (2600, 5, "Arquiteto AI-Cyber", 3450),
    ]
    current = tiers[0]
    for t in tiers:
        if xp >= t[0]:
            current = t
    return {
        "level": current[1],
        "title": current[2],
        "next_xp": current[3],
    }


def _compute_readiness_metrics(raw: dict[str, Any]) -> dict[str, Any]:
    completed_set = set(raw.get("completed", []))
    lessons_set = set(raw.get("lessons_completed", []))
    recent = raw.get("recent_answers", [])
    rolling_accuracy = round((sum(1 for x in recent if x) / len(recent)) * 100) if recent else 0

    srs_state = raw.get("srs_state", {})
    mastered_srs = sum(1 for st in srs_state.values() if int(st.get("reps", 0) or 0) >= 2)
    concepts_mastered = len(completed_set) * 6 + len(lessons_set - completed_set) * 3 + mastered_srs

    def track_pct(step_ids: list[str]) -> int:
        if not step_ids:
            return 0
        pts = 0.0
        for sid in step_ids:
            if sid in completed_set:
                pts += 1.0
            elif sid in lessons_set:
                pts += 0.5
        return min(100, round((pts / len(step_ids)) * 100))

    soc_pct = track_pct(["mlin_s1", "mlin_s2", "mlin_s3", "mlin_s4", "m4_s1", "m4_s2", "m4_s3"])
    appsec_pct = track_pct(["m2_s1", "m2_s2", "m2_s3", "m3_s1", "m5_s1", "m6_s1"])
    pentest_pct = track_pct(["mlin_s3", "mlin_s4", "m4_s1", "m5_s1", "m5_s2", "m5_s3"])
    overall_pct = round((soc_pct + appsec_pct + pentest_pct) / 3)

    return {
        "concepts_mastered": concepts_mastered,
        "mined_cards_count": len(raw.get("mined_cards", [])),
        "srs_reviews": int(raw.get("srs_reviews", 0) or 0),
        "rolling_accuracy": rolling_accuracy,
        "readiness_pct": overall_pct,
        "tracks": {
            "soc": soc_pct,
            "appsec": appsec_pct,
            "pentest": pentest_pct,
        },
    }


def _recompute_adaptive_tier(raw: dict[str, Any]) -> int:
    recent = raw.get("recent_answers", [])
    if len(recent) < 6:
        return int(raw.get("adaptive_tier", 1) or 1)
    acc = (sum(1 for x in recent if x) / len(recent)) * 100
    if acc >= 85:
        return 3
    if acc >= 65:
        return 2
    return 1


def get_curriculum_state() -> dict[str, Any]:
    raw = _load_raw_progress()
    completed_set = set(raw["completed"])
    lessons_set = set(raw.get("lessons_completed", []))
    quiz_scores: dict[str, int] = raw.get("quiz_scores", {})
    today = date.today().isoformat()
    daily_done = int(raw.get("daily_activities", {}).get(today, 0) or 0)

    total_steps = 0
    done_steps = 0
    total_xp = int(raw.get("bonus_xp", 0) or 0)
    max_xp = 0
    unlocked_badges: list[dict[str, Any]] = []
    enriched_modules: list[dict[str, Any]] = []

    for mod in MODULES:
        mod_steps = []
        mod_done = 0
        for s in mod["steps"]:
            total_steps += 1
            max_xp += s["xp"]
            is_done = s["id"] in completed_set
            unlocked = is_step_unlocked(s["id"], raw)
            if is_done:
                done_steps += 1
                mod_done += 1
                total_xp += s["xp"]
            mod_steps.append(
                {
                    **s,
                    "done": is_done,
                    "unlocked": unlocked,
                    "lesson_done": s["id"] in lessons_set,
                    "best_score": quiz_scores.get(s["id"]),
                }
            )

        mod_complete = mod_done == len(mod["steps"])
        badge_info = {**mod["badge"], "unlocked": mod_complete}
        unlocked_badges.append(badge_info)

        enriched_modules.append(
            {
                "id": mod["id"],
                "week": mod["week"],
                "title": mod["title"],
                "subtitle": mod["subtitle"],
                "team": mod["team"],
                "done_count": mod_done,
                "total_count": len(mod["steps"]),
                "pct": round((mod_done / len(mod["steps"])) * 100) if mod["steps"] else 0,
                "badge": badge_info,
                "steps": mod_steps,
            }
        )

    rank = _compute_rank(total_xp)
    pct = round((done_steps / total_steps) * 100) if total_steps else 0
    tier_num = int(raw.get("adaptive_tier", 1) or 1)
    tier_info = ADAPTIVE_TIERS.get(tier_num, ADAPTIVE_TIERS[1])
    readiness = _compute_readiness_metrics(raw)

    # Count due SRS cards
    srs_q = get_srs_queue(raw=raw)

    return {
        "xp": total_xp,
        "max_xp": max_xp,
        "done_steps": done_steps,
        "total_steps": total_steps,
        "pct": pct,
        "rank": rank,
        "study_days": len(raw["study_days"]),
        "badges": unlocked_badges,
        "unlocked_badge_count": sum(1 for b in unlocked_badges if b["unlocked"]),
        "modules": enriched_modules,
        "placement": raw.get("placement"),
        "placement_completed": bool((raw.get("placement") or {}).get("completed")),
        "free_mode": bool(raw.get("free_mode", False)),
        "daily_goal": {
            "done": daily_done,
            "target": DAILY_GOAL_TARGET,
            "pct": min(100, round((daily_done / DAILY_GOAL_TARGET) * 100)),
        },
        "adaptive_tier": tier_info,
        "readiness": readiness,
        "srs_due_count": srs_q["due_count"],
    }


def set_free_mode(enabled: bool) -> dict[str, Any]:
    raw = _load_raw_progress()
    raw["free_mode"] = bool(enabled)
    _save_raw_progress(raw)
    return get_curriculum_state()


def record_activity_answer(step_id: str, correct: bool = True) -> dict[str, Any]:
    if not find_step(step_id):
        raise ValueError(f"Etapa desconhecida: {step_id}")
    raw = _load_raw_progress()
    if not is_step_unlocked(step_id, raw):
        raise PermissionError("Etapa bloqueada! Passe no Quiz (4/5) da etapa anterior para desbloquear.")

    today = date.today().isoformat()
    if today not in raw["study_days"]:
        raw["study_days"].append(today)

    raw["daily_activities"][today] = int(raw["daily_activities"].get(today, 0) or 0) + 1
    raw["recent_answers"].append(bool(correct))
    raw["recent_answers"] = raw["recent_answers"][-40:]
    raw["adaptive_tier"] = _recompute_adaptive_tier(raw)
    if correct:
        raw["bonus_xp"] = int(raw.get("bonus_xp", 0) or 0) + 5

    _save_raw_progress(raw)
    return get_curriculum_state()


def record_lesson_completion(step_id: str, accuracy_pct: int = 100) -> dict[str, Any]:
    if not find_step(step_id):
        raise ValueError(f"Etapa desconhecida: {step_id}")
    raw = _load_raw_progress()
    if not is_step_unlocked(step_id, raw):
        raise PermissionError("Etapa bloqueada! Passe no Quiz (4/5) da etapa anterior para desbloquear.")

    first_time = step_id not in raw["lessons_completed"]
    if first_time:
        raw["lessons_completed"].append(step_id)
    awarded_xp = 50 if first_time else 15
    raw["bonus_xp"] = int(raw.get("bonus_xp", 0) or 0) + awarded_xp

    today = date.today().isoformat()
    if today not in raw["study_days"]:
        raw["study_days"].append(today)

    _save_raw_progress(raw)
    state = get_curriculum_state()
    state["awarded_xp"] = awarded_xp
    state["accuracy_pct"] = max(0, min(100, int(accuracy_pct)))
    return state


def _all_srs_cards(raw: dict[str, Any]) -> list[dict[str, Any]]:
    cards: list[dict[str, Any]] = []
    for c in BUILTIN_SRS_DECK:
        cards.append({**c, "mined": False})
    for mc in raw.get("mined_cards", []):
        if isinstance(mc, dict) and mc.get("id") and mc.get("front"):
            cards.append({**mc, "mined": True})
    return cards


def get_srs_queue(raw: dict[str, Any] | None = None) -> dict[str, Any]:
    data = raw if raw is not None else _load_raw_progress()
    today_str = date.today().isoformat()
    srs_state = data.get("srs_state", {})
    all_cards = _all_srs_cards(data)

    due_cards: list[dict[str, Any]] = []
    upcoming_cards: list[dict[str, Any]] = []
    mastered_count = 0

    for card in all_cards:
        st = srs_state.get(card["id"], {})
        due = str(st.get("due") or today_str)
        reps = int(st.get("reps", 0) or 0)
        interval = int(st.get("interval", 0) or 0)
        ease = float(st.get("ease", 2.5) or 2.5)
        if reps >= 2:
            mastered_count += 1
        enriched = {
            **card,
            "due": due,
            "reps": reps,
            "interval": interval,
            "ease": round(ease, 2),
            "is_due": due <= today_str,
        }
        if due <= today_str:
            due_cards.append(enriched)
        else:
            upcoming_cards.append(enriched)

    # Prioritize mined cards and cards with fewer reps
    due_cards.sort(key=lambda c: (0 if c.get("mined") else 1, c["reps"], c["due"]))
    upcoming_cards.sort(key=lambda c: c["due"])

    return {
        "total_cards": len(all_cards),
        "builtin_count": len(BUILTIN_SRS_DECK),
        "mined_count": len(data.get("mined_cards", [])),
        "due_count": len(due_cards),
        "mastered_count": mastered_count,
        "total_reviews": int(data.get("srs_reviews", 0) or 0),
        "queue": due_cards,
        "upcoming": upcoming_cards[:12],
    }


def review_srs_card(card_id: str, rating: str) -> dict[str, Any]:
    clean_rating = rating.lower().strip()
    if clean_rating not in {"again", "hard", "good", "easy"}:
        raise ValueError("rating invalido (use again, hard, good ou easy).")

    raw = _load_raw_progress()
    all_ids = {c["id"] for c in _all_srs_cards(raw)}
    if card_id not in all_ids:
        raise ValueError(f"Card SRS desconhecido: {card_id}")

    st = raw["srs_state"].get(card_id, {"interval": 0, "ease": 2.5, "reps": 0})
    interval = int(st.get("interval", 0) or 0)
    ease = float(st.get("ease", 2.5) or 2.5)
    reps = int(st.get("reps", 0) or 0)

    # Algoritmo SM-2
    if clean_rating == "again":
        reps = 0
        interval = 0
        ease = max(1.3, ease - 0.2)
    elif clean_rating == "hard":
        reps = max(1, reps)
        interval = 1 if interval == 0 else max(1, round(interval * 1.2))
        ease = max(1.3, ease - 0.15)
    elif clean_rating == "good":
        reps += 1
        if reps == 1:
            interval = 1
        elif reps == 2:
            interval = 6
        else:
            interval = max(1, round(interval * ease))
    elif clean_rating == "easy":
        reps += 1
        if reps == 1:
            interval = 4
        else:
            interval = max(2, round(interval * ease * 1.3))
        ease = min(3.0, ease + 0.15)

    next_due = (date.today() + timedelta(days=interval)).isoformat()
    raw["srs_state"][card_id] = {
        "interval": interval,
        "ease": round(ease, 2),
        "reps": reps,
        "due": next_due,
        "last_rating": clean_rating,
    }
    raw["srs_reviews"] = int(raw.get("srs_reviews", 0) or 0) + 1
    raw["bonus_xp"] = int(raw.get("bonus_xp", 0) or 0) + 5

    today = date.today().isoformat()
    if today not in raw["study_days"]:
        raw["study_days"].append(today)
    raw["daily_activities"][today] = int(raw["daily_activities"].get(today, 0) or 0) + 1

    _save_raw_progress(raw)
    return {
        "card_id": card_id,
        "rating": clean_rating,
        "next_due": next_due,
        "interval": interval,
        "ease": round(ease, 2),
        "reps": reps,
        "awarded_xp": 5,
        "srs": get_srs_queue(raw=raw),
        "curriculum": get_curriculum_state(),
    }


def mine_concept_to_srs(
    front: str,
    back: str,
    category: str = "Mineração",
    tag: str = "Conceito",
) -> dict[str, Any]:
    clean_front = (front or "").strip()[:160]
    clean_back = (back or "").strip()[:420]
    if not clean_front:
        raise ValueError("Conceito/termo obrigatório para minerar no SRS.")
    if not clean_back:
        clean_back = "Revise este conceito técnico de cibersegurança no contexto prático."

    raw = _load_raw_progress()
    for existing in raw.get("mined_cards", []):
        if str(existing.get("front", "")).strip().lower() == clean_front.lower():
            return {
                "created": False,
                "card": existing,
                "srs": get_srs_queue(raw=raw),
                "curriculum": get_curriculum_state(),
            }

    card_id = f"mined_{len(raw.get('mined_cards', [])) + 1}_{abs(hash(clean_front)) % 100000}"
    new_card = {
        "id": card_id,
        "front": clean_front,
        "back": clean_back,
        "category": (category or "Mineração").strip()[:40],
        "tag": (tag or "Conceito").strip()[:40],
        "created_at": date.today().isoformat(),
    }
    raw["mined_cards"].append(new_card)
    raw["bonus_xp"] = int(raw.get("bonus_xp", 0) or 0) + 10
    _save_raw_progress(raw)
    return {
        "created": True,
        "card": new_card,
        "awarded_xp": 10,
        "srs": get_srs_queue(raw=raw),
        "curriculum": get_curriculum_state(),
    }


def toggle_step(step_id: str) -> dict[str, Any]:
    valid_ids = {s["id"] for m in MODULES for s in m["steps"]}
    if step_id not in valid_ids:
        raise ValueError(f"Etapa desconhecida: {step_id}")

    raw = _load_raw_progress()
    completed = list(raw["completed"])
    if step_id in completed:
        completed.remove(step_id)
        action = "unchecked"
    else:
        completed.append(step_id)
        action = "completed"
        today = date.today().isoformat()
        if today not in raw["study_days"]:
            raw["study_days"].append(today)

    raw["completed"] = completed
    _save_raw_progress(raw)

    state = get_curriculum_state()
    state["last_action"] = action
    state["step_id"] = step_id
    return state


def complete_step_with_quiz(step_id: str, score: int, total: int = 5, pass_score: int = 4) -> dict[str, Any]:
    found = find_step(step_id)
    if not found:
        raise ValueError(f"Etapa desconhecida: {step_id}")

    raw = _load_raw_progress()
    prev_best = int(raw["quiz_scores"].get(step_id, 0) or 0)
    raw["quiz_scores"][step_id] = max(prev_best, int(score))

    passed = score >= pass_score and total >= 5
    if passed:
        if step_id not in raw["completed"]:
            raw["completed"].append(step_id)
        today = date.today().isoformat()
        if today not in raw["study_days"]:
            raw["study_days"].append(today)

    _save_raw_progress(raw)
    state = get_curriculum_state()
    state["passed"] = passed
    state["score"] = score
    state["total"] = total
    state["step_id"] = step_id
    return state
