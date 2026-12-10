"""Gerador de Quiz de Validacao (5 perguntas) usando Ollama + RAG com fallback curado."""

from __future__ import annotations

import json
import random
import re
from typing import Any

import ollama

from cyber_mentor.rag import CyberRAG

PASS_SCORE = 4  # Minimo de 4 acertos em 5 (80%) para validar a etapa

# Banco curado de reserva por modulo (garante que o Quiz sempre funcione mesmo com Ollama offline)
FALLBACK_BY_MODULE: dict[str, list[dict[str, Any]]] = {
    "mod1": [
        {
            "question": "Qual é o principal papel da VRAM da sua RTX 4060 (8 GB) ao usar o CyberMentor AI?",
            "options": [
                "Armazenar os arquivos PDF permanentemente quando o PC é desligado",
                "Manter os pesos do LLM carregados na GPU para gerar respostas rapidamente via CUDA",
                "Substituir o DNS na tradução de nomes de domínio",
                "Controlar as permissões de arquivos do Linux no WSL2",
            ],
            "correct_index": 1,
            "explanation": "A VRAM é a memória ultrarrápida dentro da placa de vídeo onde o modelo fica carregado para os Tensor Cores/CUDA gerarem tokens a ~45 tok/s.",
        },
        {
            "question": "Por que configuramos os embeddings do RAG (ChromaDB/ONNX) para rodar na CPU e não na GPU?",
            "options": [
                "Porque a RTX 4060 não suporta Python",
                "Para poupar 100% da VRAM da GPU e evitar descarregar o cyber-tutor a cada pergunta",
                "Porque a CPU é 10 vezes mais rápida que a GPU para treinar LLMs",
                "Porque o Windows proíbe usar GPU e CPU no mesmo programa",
            ],
            "correct_index": 1,
            "explanation": "Em GPUs de 8 GB com OLLAMA_MAX_LOADED_MODELS=1, deixar os embeddings leves na CPU (~15 ms) mantém o LLM residente na VRAM sem troca de modelo.",
        },
        {
            "question": "O que o comando 'ollama ps' mostra na prática?",
            "options": [
                "A lista de portas TCP abertas na internet",
                "Quais modelos estão carregados no momento e se estão rodando 100% na GPU",
                "Os commits pendentes do repositório Git",
                "A temperatura do SSD NVMe",
            ],
            "correct_index": 1,
            "explanation": "'ollama ps' exibe o modelo ativo, tamanho em memória, contexto e a porcentagem executada em GPU vs CPU.",
        },
        {
            "question": "Para que servem Flash Attention e KV Cache quantizado (q8_0) no Ollama?",
            "options": [
                "Aumentar a resolução do monitor em jogos",
                "Reduzir o uso de VRAM em contextos longos e acelerar a inferência na GPU",
                "Desativar o firewall do Windows",
                "Criptografar senhas de usuários no Linux",
            ],
            "correct_index": 1,
            "explanation": "Essas otimizações compactam a memória de contexto (KV Cache) e usam os Tensor Cores de forma mais eficiente em placas de 8 GB.",
        },
        {
            "question": "Qual comando do terminal permite acompanhar ao vivo o uso de VRAM e temperatura da sua RTX 4060?",
            "options": ["ipconfig /all", "nvidia-smi", "git status", "chmod 755"],
            "correct_index": 1,
            "explanation": "'nvidia-smi' (NVIDIA System Management Interface) mostra memória usada/total, utilização da GPU, temperatura e driver.",
        },
    ],
    "mod_linux": [
        {
            "question": "No sistema de diretórios do Linux, qual pasta guarda os logs do sistema e autenticação — sendo o primeiro lugar que o Blue Team investiga?",
            "options": ["/tmp", "/var/log", "/bin", "/home"],
            "correct_index": 1,
            "explanation": "/var/log armazena logs de serviços, sistema e autenticação (como auth.log), essenciais para investigação e resposta a incidentes.",
        },
        {
            "question": "O que o operador pipe '|' faz no comando: cat /etc/passwd | grep '/bin/bash'?",
            "options": [
                "Apaga o arquivo /etc/passwd após a leitura",
                "Envia a saída do comando da esquerda como entrada para o comando da direita",
                "Executa os dois comandos apenas se o primeiro falhar",
                "Cria um backup comprimido em /tmp",
            ],
            "correct_index": 1,
            "explanation": "O pipe '|' conecta fluxos: a saída de 'cat' alimenta diretamente o filtro 'grep'.",
        },
        {
            "question": "O que significa a permissão 'chmod 600 ~/.ssh/id_ed25519' no Linux?",
            "options": [
                "Todos os usuários podem ler, escrever e executar o arquivo",
                "Apenas o dono pode ler e escrever (4+2=6); grupo e outros não têm nenhum acesso (0 e 0)",
                "Apenas o grupo pode executar o arquivo",
                "O arquivo fica somente leitura para o dono e aberto para outros",
            ],
            "correct_index": 1,
            "explanation": "Na notação octal, r=4, w=2, x=1. Portanto 600 garante leitura+escrita apenas para o dono — exigido em chaves SSH privadas.",
        },
        {
            "question": "Qual comando Linux lista as portas TCP/UDP abertas em escuta e qual processo abriu cada uma?",
            "options": ["mkdir -p", "ss -tulnp", "touch ports", "pwd -a"],
            "correct_index": 1,
            "explanation": "'ss -tulnp' mostra sockets TCP (-t) e UDP (-u) em escuta (-l), numéricos (-n) com o processo (-p).",
        },
        {
            "question": "Por que auditores de segurança verificam binários com o bit SUID (find / -perm -4000) no Linux?",
            "options": [
                "Porque arquivos SUID ocupam sempre mais de 10 GB",
                "Porque programas com SUID executam com os privilégios do dono (geralmente root), podendo ser vetor de escalação de privilégio se mal configurados",
                "Porque o SUID desliga a placa de rede automaticamente",
                "Porque o SUID apaga arquivos do diretório /etc",
            ],
            "correct_index": 1,
            "explanation": "O bit SUID permite executar um binário com a identidade do proprietário; se um binário SUID tiver falhas, pode permitir escalação para root.",
        },
    ],
    "mod2": [
        {
            "question": "Por que arquivos de pesos de modelos (.gguf / .safetensors) e a pasta .venv NÃO devem subir para o GitHub?",
            "options": [
                "Porque o Git não aceita código Python",
                "Porque são gigantes (ultrapassam limites do GitHub) e o .venv é recriado localmente via uv sync",
                "Porque o GitHub apaga automaticamente repositórios de IA",
                "Porque arquivos .gguf só funcionam no Windows",
            ],
            "correct_index": 1,
            "explanation": "O GitHub limita arquivos a 100 MB; versionamos código, Modelfile e pyproject.toml/uv.lock no Git, enquanto pesos grandes ficam no Ollama ou Hugging Face.",
        },
        {
            "question": "Qual arquivo instrui o Git a nunca rastrear segredos (.env), bancos locais (.chroma_db) e ambientes virtuais (.venv)?",
            "options": ["Modelfile", ".gitignore", "pyproject.toml", "README.md"],
            "correct_index": 1,
            "explanation": "O .gitignore define padrões de arquivos e pastas que o Git ignora automaticamente.",
        },
        {
            "question": "Qual é a sequência correta de conceitos no fluxo básico do Git?",
            "options": [
                "push → init → commit",
                "Alterar código → git add (preparar) → git commit (salvar marco) → git push (enviar ao GitHub)",
                "delete → merge → clone",
                "chmod → pull → format",
            ],
            "correct_index": 1,
            "explanation": "Primeiro preparamos as mudanças (add), salvamos um ponto no histórico local (commit) e enviamos ao remoto (push).",
        },
        {
            "question": "Por que autenticar o GitHub CLI (gh) via OAuth no navegador é superior a colocar senhas em scripts?",
            "options": [
                "Porque não precisa de conexão com a internet",
                "Porque evita senhas em texto claro no código e guarda tokens revogáveis no Cofre de Credenciais do Windows",
                "Porque permite subir arquivos de 50 GB no GitHub",
                "Porque desativa a necessidade de .gitignore",
            ],
            "correct_index": 1,
            "explanation": "OAuth concede tokens com escopo limitado e revogáveis armazenados com segurança pelo sistema operacional.",
        },
        {
            "question": "Qual risco grave o nosso comando personalizado 'git subir' bloqueia automaticamente antes do commit?",
            "options": [
                "Comentar demais o código",
                "Vazamento acidental de arquivos .env, chaves privadas (.pem/.key) e arquivos maiores que 50 MB",
                "Usar a branch main em vez de master",
                "Criar arquivos Markdown na pasta docs/",
            ],
            "correct_index": 1,
            "explanation": "A checagem pré-commit do git-subir.ps1 impede vazamentos clássicos de segredos e uploads gigantes acidentais.",
        },
    ],
    "mod3": [
        {
            "question": "Para que serve a técnica RAG (Retrieval-Augmented Generation) no CyberMentor AI?",
            "options": [
                "Treinar um modelo de 7 bilhões de parâmetros do zero toda vez que você faz login",
                "Buscar trechos relevantes nos seus PDFs oficiais antes de responder, reduzindo alucinações e citando fontes",
                "Comprimir vídeos em MP4 na pasta Pictures",
                "Substituir o navegador por um terminal",
            ],
            "correct_index": 1,
            "explanation": "O RAG funciona como uma 'prova com consulta': recupera os trechos certos no ChromaDB e entrega junto com a pergunta para o LLM.",
        },
        {
            "question": "O que é 'Chunking' com 'overlap' no arquivo rag.py?",
            "options": [
                "Apagar páginas duplicadas do PDF",
                "Dividir textos longos em blocos menores (~900 caracteres) mantendo um pequeno trecho em comum entre blocos vizinhos para não perder contexto",
                "Converter arquivos .py em .exe",
                "Criptografar o banco vetorial com SHA-256",
            ],
            "correct_index": 1,
            "explanation": "O chunking permite buscar apenas os parágrafos relevantes, e o overlap evita cortar uma explicação importante exatamente na fronteira.",
        },
        {
            "question": "Qual é o papel dos 'Embeddings' e do 'ChromaDB'?",
            "options": [
                "Embeddings transformam significado de texto em vetores numéricos e o ChromaDB encontra os vetores mais próximos da sua pergunta",
                "Ambos servem apenas para estilizar cores CSS no navegador",
                "São drivers da placa de vídeo NVIDIA",
                "São comandos do Wireshark para capturar pacotes",
            ],
            "correct_index": 0,
            "explanation": "Embeddings mapeiam textos semanticamente parecidos para vetores próximos, e o ChromaDB realiza a busca vetorial em milissegundos.",
        },
        {
            "question": "Qual a vantagem prática de usar 'uv' e 'pyproject.toml' em projetos Python?",
            "options": [
                "Dispensa a instalação do Python",
                "Isola dependências no .venv e permite que qualquer pessoa recrie o ambiente exato com um único 'uv sync'",
                "Traduz código Python automaticamente para C++",
                "Impede o uso de bibliotecas open-source",
            ],
            "correct_index": 1,
            "explanation": "uv resolve e instala dependências de forma muito rápida e reproduzível graças ao pyproject.toml e uv.lock.",
        },
        {
            "question": "Por que escolhemos 'temperature 0.3' no Modelfile do cyber-tutor?",
            "options": [
                "Para resfriar a placa de vídeo em 30 graus",
                "Para deixar as respostas técnicas mais precisas, consistentes e menos propensas a inventar comandos",
                "Para impedir o modelo de responder em português",
                "Para limitar o tamanho da resposta a 3 linhas",
            ],
            "correct_index": 1,
            "explanation": "Temperaturas baixas reduzem aleatoriedade na escolha de tokens, ideal para explicações técnicas e segurança.",
        },
    ],
    "mod4": [
        {
            "question": "Qual filtro no Wireshark ajuda um analista Blue Team a identificar tentativas de SYN scan (início de conexão sem ACK)?",
            "options": [
                "dns.qry.name",
                "tcp.flags.syn == 1 and tcp.flags.ack == 0",
                "http.response.code == 200",
                "icmp.type == 0",
            ],
            "correct_index": 1,
            "explanation": "Um pacote SYN sem ACK indica o primeiro passo do Three-Way Handshake TCP; muitos pacotes assim para várias portas sugerem varredura.",
        },
        {
            "question": "Qual é o objetivo central do NIST SP 800-61 na rotina de um Blue Team?",
            "options": [
                "Ensinar design de interfaces CSS",
                "Fornecer diretrizes estruturadas para preparação, detecção, análise, contenção, erradicação e recuperação de incidentes de segurança",
                "Substituir firewalls por antivírus gratuitos",
                "Aumentar a velocidade da internet doméstica",
            ],
            "correct_index": 1,
            "explanation": "O NIST SP 800-61 é a referência mundial de Resposta a Incidentes integrada à gestão de riscos do NIST CSF 2.0.",
        },
        {
            "question": "Qual a principal diferença entre os protocolos de transporte TCP e UDP?",
            "options": [
                "TCP é orientado a conexão com confirmação de entrega (handshake); UDP é sem conexão e mais rápido/leve (ex.: DNS)",
                "UDP é sempre criptografado e TCP nunca pode usar TLS",
                "TCP só funciona em Wi-Fi e UDP só em cabo Ethernet",
                "Não existe diferença prática entre eles",
            ],
            "correct_index": 0,
            "explanation": "TCP garante ordenação e entrega confiável após o handshake; UDP prioriza baixa latência sem estado de conexão.",
        },
        {
            "question": "Como o framework MITRE ATT&CK ajuda na prática o Blue Team e o Purple Team?",
            "options": [
                "Catalogando táticas e técnicas reais de adversários para mapear lacunas de detecção e criar alertas mais eficazes",
                "Vendendo licenças de sistemas operacionais",
                "Compactando arquivos de backup no Windows",
                "Substituindo a necessidade de atualizar softwares",
            ],
            "correct_index": 0,
            "explanation": "MITRE ATT&CK fornece uma linguagem comum baseada em comportamento real de atacantes para melhorar detecções e emulações.",
        },
        {
            "question": "Qual a nova 6ª função transversal adicionada no NIST Cybersecurity Framework (CSF) 2.0?",
            "options": ["Attack (Atacar)", "Govern (Governar)", "Compile (Compilar)", "Encrypt (Criptografar)"],
            "correct_index": 1,
            "explanation": "O NIST CSF 2.0 expandiu as 5 funções originais (Identify, Protect, Detect, Respond, Recover) incluindo 'Govern' no centro da gestão de risco.",
        },
    ],
    "mod5": [
        {
            "question": "Por que ao subir o lab vulnerável OWASP Juice Shop no Docker usamos '-p 127.0.0.1:3000:3000' em vez de '-p 3000:3000'?",
            "options": [
                "Para o container rodar mais devagar",
                "Para expor o lab vulnerável APENAS localmente na sua máquina, impedindo que outros dispositivos na rede acessem",
                "Porque a porta 3000 não existe sem 127.0.0.1",
                "Para salvar os dados no GitHub automaticamente",
            ],
            "correct_index": 1,
            "explanation": "Vincular ao loopback 127.0.0.1 garante que a aplicação propositalmente vulnerável fique inacessível para o restante da rede local.",
        },
        {
            "question": "Qual é a forma mais eficaz e padrão de mercado para prevenir SQL Injection no código?",
            "options": [
                "Esconder o nome do banco de dados no HTML",
                "Usar Prepared Statements (consultas parametrizadas) em vez de concatenar entradas do usuário em strings SQL",
                "Trocar a cor do botão de login",
                "Desativar o HTTPS no servidor",
            ],
            "correct_index": 1,
            "explanation": "Consultas parametrizadas separam estritamente a estrutura do comando SQL dos dados fornecidos pelo usuário.",
        },
        {
            "question": "Qual modo de rede no VMware/Hyper-V você NUNCA deve usar para uma VM propositalmente vulnerável?",
            "options": ["Host-Only", "LAN Segment isolado", "Bridged (ponte direta com o roteador da casa)", "Sem placa de rede"],
            "correct_index": 2,
            "explanation": "No modo Bridged, a VM vulnerável ganha um IP direto na sua rede doméstica e fica exposta a outros dispositivos.",
        },
        {
            "question": "Segundo o NIST SP 800-115, qual é a ordem lógica em uma avaliação técnica de segurança?",
            "options": [
                "Apagar logs → Formatar disco → Entregar relatório",
                "Planejamento/Revisão → Identificação e Análise de Alvos (reconhecimento/varredura) → Validação de Vulnerabilidades → Relatório",
                "Explorar produção sem autorização → Avisar depois",
                "Instalar jogos → Desativar antivírus → Testar DNS",
            ],
            "correct_index": 1,
            "explanation": "O NIST SP 800-115 estrutura testes éticos com escopo claro, revisão, descoberta/análise e validação controlada.",
        },
        {
            "question": "Para que serve tirar um 'Snapshot' da sua VM Kali Linux limpa no VMware?",
            "options": [
                "Tirar um print da tela em PNG",
                "Salvar o estado exato da VM para restaurar em segundos caso algum experimento quebre o sistema",
                "Aumentar a memória RAM física do computador",
                "Enviar a VM inteira para o GitHub",
            ],
            "correct_index": 1,
            "explanation": "Snapshots funcionam como pontos de restauração instantâneos para laboratórios seguros e repetíveis.",
        },
    ],
    "mod6": [
        {
            "question": "O que é 'Prompt Injection' (LLM01) segundo o OWASP Top 10 for LLM Applications?",
            "options": [
                "Quando a placa de vídeo esquenta acima de 80°C",
                "Quando entradas manipuladas (diretas ou via documentos externos) levam o LLM a ignorar suas instruções originais e executar ações indesejadas",
                "Quando o modelo responde rápido demais",
                "Quando o arquivo pyproject.toml tem erro de sintaxe",
            ],
            "correct_index": 1,
            "explanation": "Prompt Injection é o risco #1 em aplicações com LLMs: texto malicioso tenta sequestrar o comportamento do modelo ou vazar contexto/ferramentas.",
        },
        {
            "question": "Qual risco específico existe quando conectamos um sistema RAG a documentos externos não confiáveis?",
            "options": [
                "O monitor desligar",
                "Indirect Prompt Injection — instruções maliciosas escondidas dentro de um PDF/página recuperada tentam manipular a resposta da IA",
                "O GitHub mudar o nome da branch",
                "A CPU virar GPU",
            ],
            "correct_index": 1,
            "explanation": "Em sistemas RAG, documentos indexados entram no prompt do modelo; por isso é essencial tratar fontes externas como dados, não instruções confiáveis.",
        },
        {
            "question": "Ao explicar o CyberMentor AI em uma entrevista, qual é o melhor argumento técnico para ter usado RAG + Ollama local?",
            "options": [
                "Porque não existia internet no dia",
                "Privacidade total (dados locais), custo zero de API, respostas fundamentadas em padrões oficiais (NIST/MITRE/OWASP) com citação de fontes e atualização instantânea sem retreinar",
                "Porque o RAG aumenta o FPS dos jogos",
                "Porque dispensa completamente Python",
            ],
            "correct_index": 1,
            "explanation": "Essa resposta mostra domínio de trade-offs reais de engenharia: privacidade, custo, redução de alucinação e arquitetura otimizada para 8 GB VRAM.",
        },
        {
            "question": "Qual a diferença entre usar RAG e fazer Fine-Tuning (QLoRA)?",
            "options": [
                "RAG consulta documentos externos em tempo real (ideal para fatos atualizáveis e citações); Fine-Tuning ajusta os pesos do modelo (ideal para estilo/formato específico)",
                "Fine-Tuning não usa placa de vídeo e RAG só roda na nuvem",
                "Ambos são exatamente a mesma coisa",
                "RAG apaga os pesos do modelo original",
            ],
            "correct_index": 0,
            "explanation": "Na indústria, RAG resolve conhecimento atualizável e verificável, enquanto QLoRA/Fine-Tuning especializa comportamento ou domínio profundo.",
        },
        {
            "question": "Como você resumiria a relação entre Blue Team, Red Team e Purple Team em uma entrevista?",
            "options": [
                "Blue Team defende/detecta, Red Team simula ataques éticos autorizados para achar falhas e Purple Team integra os dois para transformar achados em melhores detecções",
                "São apenas nomes de temas escuros e claros de interface",
                "Red Team só usa Windows e Blue Team só usa Linux",
                "Purple Team substitui backups e senhas",
            ],
            "correct_index": 0,
            "explanation": "Essa tríade define como organizações maduras testam e elevam continuamente sua postura de cibersegurança.",
        },
    ],
}


def _extract_json_block(text: str) -> dict[str, Any] | None:
    text = text.strip()
    try:
        return json.loads(text)
    except Exception:
        pass
    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            return None
    return None


def _validate_questions(raw_questions: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_questions, list):
        return []
    valid: list[dict[str, Any]] = []
    for q in raw_questions:
        if not isinstance(q, dict):
            continue
        question = str(q.get("question", "")).strip()
        options = q.get("options")
        explanation = str(q.get("explanation", "")).strip()
        try:
            idx = int(q.get("correct_index"))
        except Exception:
            continue
        if (
            len(question) >= 12
            and isinstance(options, list)
            and len(options) == 4
            and all(isinstance(o, str) and len(o.strip()) >= 2 for o in options)
            and 0 <= idx <= 3
            and len(explanation) >= 8
        ):
            valid.append(
                {
                    "question": question,
                    "options": [o.strip() for o in options],
                    "correct_index": idx,
                    "explanation": explanation,
                }
            )
    return valid[:5]


def generate_step_quiz(
    module_id: str,
    step: dict[str, Any],
    rag: CyberRAG,
    model: str = "cyber-tutor",
    use_ai: bool = True,
) -> dict[str, Any]:
    """Gera 5 perguntas de validacao sobre a etapa (via RTX 4060 + RAG, com fallback curado)."""
    fallback_pool = FALLBACK_BY_MODULE.get(module_id, FALLBACK_BY_MODULE["mod1"])

    if use_ai:
        team_filter = step.get("team") if step.get("team") in {"blueteam", "redteam", "linux"} else None
        query = f"{step['title']} {step['summary']}"
        chunks = rag.search(query, top_k=3, team_filter=team_filter)
        context = "\n\n".join(f"[{c.source}]\n{c.text[:600]}" for c in chunks)

        prompt = (
            "Crie EXATAMENTE 5 perguntas de multipla escolha em portugues para validar se um estudante iniciante "
            "entendeu a etapa abaixo. Cada pergunta deve ter 4 alternativas claras (apenas 1 correta) e uma explicacao curta.\n\n"
            f"ETAPA: {step['title']}\n"
            f"RESUMO: {step['summary']}\n"
            f"COMANDO/REFERENCIA: {step['command']}\n\n"
            f"TRECHOS DA BASE OFICIAL (RAG):\n{context}\n\n"
            "Responda APENAS com um objeto JSON valido neste formato exato:\n"
            '{"questions":[{"question":"...","options":["A","B","C","D"],"correct_index":0,"explanation":"..."}]}'
        )
        try:
            resp = ollama.chat(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                format="json",
                options={"temperature": 0.4, "num_ctx": 4096},
            )
            content = resp.get("message", {}).get("content", "")
            parsed = _extract_json_block(content)
            if parsed:
                qs = _validate_questions(parsed.get("questions"))
                if len(qs) == 5:
                    return {
                        "step_id": step["id"],
                        "step_title": step["title"],
                        "xp": step["xp"],
                        "pass_score": PASS_SCORE,
                        "source": "ai",
                        "model": model,
                        "questions": qs,
                    }
        except Exception:
            pass

    # Fallback curado garantido (embaralha a ordem das perguntas para ficar dinamico)
    curated = list(fallback_pool)
    random.shuffle(curated)
    return {
        "step_id": step["id"],
        "step_title": step["title"],
        "xp": step["xp"],
        "pass_score": PASS_SCORE,
        "source": "curated",
        "model": "Banco Curado",
        "questions": curated[:5],
    }
