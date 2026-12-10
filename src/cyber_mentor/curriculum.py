"""Curriculo gamificado (6 modulos, 18 etapas, XP, patentes, conquistas) e Glossario interativo."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

from cyber_mentor.config import PROJECT_ROOT

PROGRESS_FILE = PROJECT_ROOT / ".user_progress.json"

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


def _load_raw_progress() -> dict[str, Any]:
    if not PROGRESS_FILE.exists():
        return {"completed": [], "study_days": [], "quiz_scores": {}}
    try:
        data = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
        scores = data.get("quiz_scores", {})
        if not isinstance(scores, dict):
            scores = {}
        return {
            "completed": list(dict.fromkeys(data.get("completed", []))),
            "study_days": list(dict.fromkeys(data.get("study_days", []))),
            "quiz_scores": scores,
        }
    except Exception:
        return {"completed": [], "study_days": [], "quiz_scores": {}}


def find_step(step_id: str) -> tuple[str, dict[str, Any]] | None:
    for mod in MODULES:
        for s in mod["steps"]:
            if s["id"] == step_id:
                return mod["id"], s
    return None


def _save_raw_progress(data: dict[str, Any]) -> None:
    PROGRESS_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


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


def get_curriculum_state() -> dict[str, Any]:
    raw = _load_raw_progress()
    completed_set = set(raw["completed"])
    quiz_scores: dict[str, int] = raw.get("quiz_scores", {})

    total_steps = 0
    done_steps = 0
    total_xp = 0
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
            if is_done:
                done_steps += 1
                mod_done += 1
                total_xp += s["xp"]
            mod_steps.append({**s, "done": is_done, "best_score": quiz_scores.get(s["id"])})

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
