"""Motor de Licoes Interativas estilo Duolingo para Ciberseguranca (20 questoes por etapa + modos focados + Click-a-Term)."""

from __future__ import annotations

import json
import random
import re
from pathlib import Path
from typing import Any

from cyber_mentor.config import DEFAULT_MODEL, PROJECT_ROOT
from cyber_mentor.curriculum import GLOSSARY, find_step, load_progress

LESSONS_DATA_DIR = Path(__file__).resolve().parent / "lessons_data"
WEB_SCENES_DIR = Path(__file__).resolve().parent / "web" / "scenes"
TERM_CACHE_FILE = PROJECT_ROOT / ".term_cache.json"
VALID_LESSON_MODES = {"mixed", "visual", "cloze", "builder", "match"}

_CACHE: dict[str, dict[str, Any]] | None = None

# Dicionario tecnico local instantaneo (complementa o GLOSSARY do curriculum.py)
LOCAL_CYBER_TERMS: dict[str, dict[str, str]] = {
    "tcp": {
        "title": "TCP (Transmission Control Protocol)",
        "summary_pt": "Protocolo orientado a conexão com entrega confiável via Three-Way Handshake (SYN, SYN-ACK, ACK).",
        "example": "Wireshark: tcp.flags.syn == 1 and tcp.flags.ack == 0",
    },
    "udp": {
        "title": "UDP (User Datagram Protocol)",
        "summary_pt": "Protocolo rápido e sem handshake usado em DNS (porta 53), streaming e VPNs como WireGuard.",
        "example": "ss -ulnp (lista portas UDP abertas no Linux)",
    },
    "siem": {
        "title": "SIEM (Security Information and Event Management)",
        "summary_pt": "Centraliza e correlaciona logs de firewalls, endpoints e identidade para gerar alertas acionáveis no SOC.",
        "example": "Regra SIEM: >10 falhas SSH em 2 min seguidas de login bem-sucedido.",
    },
    "soc": {
        "title": "SOC (Security Operations Center)",
        "summary_pt": "Centro de operações de segurança 24/7 responsável por monitorar, triar alertas e responder a incidentes.",
        "example": "Analista SOC N1 faz triagem de alertas no SIEM usando playbooks.",
    },
    "sqli": {
        "title": "SQL Injection (SQLi)",
        "summary_pt": "Falha em que entrada do usuário manipula consultas SQL. Mitigação: consultas parametrizadas (Prepared Statements).",
        "example": "Use cursor.execute('SELECT * FROM users WHERE id = ?', (uid,))",
    },
    "xss": {
        "title": "Cross-Site Scripting (XSS)",
        "summary_pt": "Injeção de scripts maliciosos no navegador da vítima. Mitigação: Output Encoding contextual + Content-Security-Policy (CSP).",
        "example": "Escape HTML (&lt; &gt;) e habilite cabeçalho Content-Security-Policy.",
    },
    "csrf": {
        "title": "CSRF (Cross-Site Request Forgery)",
        "summary_pt": "Ataque que força o navegador autenticado a enviar ações sem consentimento. Mitigação: token anti-CSRF + cookie SameSite.",
        "example": "Set-Cookie: session=...; HttpOnly; Secure; SameSite=Lax",
    },
    "idor": {
        "title": "IDOR (Insecure Direct Object Reference)",
        "summary_pt": "Tipo de Broken Access Control (OWASP #1) onde alterar um ID na URL expõe dados de outro usuário.",
        "example": "Sempre valide no backend: if invoice.owner_id != current_user.id: abort(403)",
    },
    "nmap": {
        "title": "Nmap (Network Mapper)",
        "summary_pt": "Ferramenta padrão para descoberta de hosts, portas abertas e versões de serviço em redes autorizadas.",
        "example": "nmap -sV -p 22,80,443 127.0.0.1",
    },
    "burp": {
        "title": "Burp Suite",
        "summary_pt": "Proxy interceptador HTTP/HTTPS usado em laboratórios e pentests autorizados para analisar requisições web.",
        "example": "Intercepte requisições do OWASP Juice Shop em 127.0.0.1:3000.",
    },
    "mfa": {
        "title": "MFA (Multi-Factor Authentication)",
        "summary_pt": "Exige dois ou mais fatores independentes (senha + app autenticador/passkey) para bloquear invasões por credencial roubada.",
        "example": "Ative Passkeys / FIDO2 ou TOTP no GitHub e contas administrativas.",
    },
    "oauth": {
        "title": "OAuth 2.0",
        "summary_pt": "Protocolo de autorização que concede tokens temporários com escopo limitado sem expor sua senha principal.",
        "example": "gh auth status (verifica token OAuth do GitHub CLI)",
    },
    "suid": {
        "title": "Bit SUID (Set User ID)",
        "summary_pt": "Permissão Linux que executa um programa com privilégios do dono (geralmente root). Sempre auditado em hardening.",
        "example": "find / -perm -4000 2>/dev/null",
    },
    "chmod": {
        "title": "chmod (Change Mode)",
        "summary_pt": "Altera permissões de leitura (4), escrita (2) e execução (1) no Linux para Dono, Grupo e Outros.",
        "example": "chmod 600 ~/.ssh/id_ed25519 (somente dono lê/escreve)",
    },
    "chown": {
        "title": "chown (Change Owner)",
        "summary_pt": "Altera o usuário dono e o grupo proprietário de arquivos ou diretórios no Linux.",
        "example": "sudo chown www-data:www-data /var/www/app",
    },
    "grep": {
        "title": "grep (Global Regular Expression Print)",
        "summary_pt": "Filtra linhas que combinam com um texto ou expressão regular — indispensável na análise de logs.",
        "example": "grep -i 'Failed password' /var/log/auth.log",
    },
    "argon2": {
        "title": "Argon2id",
        "summary_pt": "Algoritmo moderno vencedor do Password Hashing Competition, resistente a ataques de GPU/ASIC com salt.",
        "example": "Substitui MD5/SHA-1 no armazenamento seguro de senhas.",
    },
    "phishing": {
        "title": "Phishing",
        "summary_pt": "Engenharia social via e-mail, SMS ou página falsa para roubar credenciais ou entregar malware.",
        "example": "Verifique SPF/DKIM/DMARC e domínio real antes de clicar em links.",
    },
    "firewall": {
        "title": "Firewall Stateful",
        "summary_pt": "Controla tráfego de entrada e saída monitorando o estado das conexões para bloquear portas não autorizadas.",
        "example": "Política padrão: Default Deny na entrada, liberar apenas portas necessárias.",
    },
    "vlan": {
        "title": "VLAN (Virtual LAN)",
        "summary_pt": "Segmentação lógica de rede que isola departamentos e servidores para conter movimentação lateral.",
        "example": "Separar VLAN de estações de trabalho da VLAN de bancos de dados.",
    },
    "zero trust": {
        "title": "Zero Trust",
        "summary_pt": "Modelo de segurança 'nunca confie, sempre verifique': valida identidade, dispositivo e privilégio mínimo a cada acesso.",
        "example": "Acesso interno exige MFA + verificação de postura do endpoint.",
    },
    "prompt injection": {
        "title": "LLM01: Prompt Injection",
        "summary_pt": "Entrada maliciosa (direta ou via RAG) que tenta sobrescrever as regras do sistema do modelo de IA.",
        "example": "Separe dados externos com delimitadores e restrinja ferramentas do agente.",
    },
    "nvidia-smi": {
        "title": "nvidia-smi",
        "summary_pt": "Utilitário oficial da NVIDIA que exibe uso de VRAM, temperatura, processos CUDA e carga da GPU em tempo real.",
        "example": "nvidia-smi --query-gpu=memory.used,memory.total --format=csv",
    },
    "ss": {
        "title": "ss (Socket Statistics)",
        "summary_pt": "Substituto moderno do netstat no Linux para listar sockets e portas TCP/UDP abertas.",
        "example": "ss -tulnp",
    },
    "ed25519": {
        "title": "Ed25519",
        "summary_pt": "Algoritmo de curva elíptica moderno, rápido e seguro para chaves SSH.",
        "example": "ssh-keygen -t ed25519 -C 'meu-lab'",
    },
}


def _resolve_scene_image(item_id: str) -> str | None:
    """Retorna URL estatica da ilustracao SVG (/static/scenes/<id>.svg?v=2) se existir."""
    if not item_id or not WEB_SCENES_DIR.exists():
        return None
    for ext in (".svg", ".png", ".webp", ".jpg"):
        if (WEB_SCENES_DIR / f"{item_id}{ext}").exists():
            return f"/static/scenes/{item_id}{ext}?v=2"
    return None


def _load_all_stages(force: bool = False) -> dict[str, dict[str, Any]]:
    global _CACHE
    if _CACHE is not None and not force:
        return _CACHE

    stages: dict[str, dict[str, Any]] = {}
    if LESSONS_DATA_DIR.exists():
        for path in sorted(LESSONS_DATA_DIR.glob("mod*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                mod_stages = data.get("stages", {})
                if isinstance(mod_stages, dict):
                    for sid, payload in mod_stages.items():
                        stages[sid] = payload
            except Exception:
                continue
    _CACHE = stages
    return stages


def _tokenize_for_builder(sentence: str) -> list[str]:
    cleaned = sentence.strip()
    cleaned = re.sub(r"[.?!…]+$", "", cleaned).strip()
    return [tok for tok in cleaned.split() if tok]


def _make_cloze_sentence(text: str, key: str) -> str:
    idx = text.lower().find(key.lower())
    if idx == -1:
        return text + " [_____]"
    return text[:idx] + "_____" + text[idx + len(key):]


def _pick_distractor_items(
    items: list[dict[str, Any]], target_idx: int, rng: random.Random, count: int = 3
) -> list[dict[str, Any]]:
    others = [it for i, it in enumerate(items) if i != target_idx]
    rng.shuffle(others)
    return others[:count]


def _ex_scenario_to_defense(
    step_id: str, items: list[dict[str, Any]], idx: int, rng: random.Random, tag: str
) -> dict[str, Any]:
    it = items[idx]
    dists = _pick_distractor_items(items, idx, rng, 3)
    opts = [
        {"text": it["text"], "text_pt": it.get("text_pt", it["text"]), "correct": True},
        *[{"text": d["text"], "text_pt": d.get("text_pt", d["text"]), "correct": False} for d in dists],
    ]
    rng.shuffle(opts)
    return {
        "id": f"{step_id}_s2d_{tag}",
        "kind": "scenario_to_defense",
        "modality": "🖼️ Cenário & Ameaça",
        "prompt_pt": "Qual prática técnica ou ação de defesa corresponde a este cenário?",
        "scene": it["scene"],
        "scene_en": it.get("scene_en", ""),
        "scene_pt": it.get("scene_pt", it.get("scene_en", "")),
        "image_url": _resolve_scene_image(it["id"]),
        "chunk": it["chunk"],
        "tip_pt": it["tip_pt"],
        "options": [o["text"] for o in opts],
        "options_pt": [o["text_pt"] for o in opts],
        "correct_index": next(i for i, o in enumerate(opts) if o["correct"]),
    }


def _ex_cloze(
    step_id: str, items: list[dict[str, Any]], idx: int, rng: random.Random, tag: str
) -> dict[str, Any]:
    it = items[idx]
    opts = [it["key"], *it["distractors"][:3]]
    rng.shuffle(opts)
    return {
        "id": f"{step_id}_cloze_{tag}",
        "kind": "cloze",
        "modality": "⌨️ Comandos & Lacunas",
        "prompt_pt": "Complete o comando ou termo técnico que resolve este cenário:",
        "scene": it["scene"],
        "scene_en": it.get("scene_en", ""),
        "scene_pt": it.get("scene_pt", it.get("scene_en", "")),
        "image_url": _resolve_scene_image(it["id"]),
        "sentence_blank": _make_cloze_sentence(it["text"], it["key"]),
        "full_text": it["text"],
        "full_text_pt": it.get("text_pt", it["text"]),
        "chunk": it["chunk"],
        "options": opts,
        "correct_index": opts.index(it["key"]),
        "tip_pt": it["tip_pt"],
    }


def _ex_order_steps(
    step_id: str, items: list[dict[str, Any]], idx: int, rng: random.Random, tag: str
) -> dict[str, Any]:
    it = items[idx]
    tokens = _tokenize_for_builder(it["text"])
    shuffled = list(tokens)
    for _ in range(5):
        rng.shuffle(shuffled)
        if shuffled != tokens:
            break
    return {
        "id": f"{step_id}_build_{tag}",
        "kind": "order_steps",
        "modality": "🧩 Sequência de Defesa",
        "prompt_pt": "Monte a afirmação técnica na ordem correta tocando nos blocos:",
        "scene": it["scene"],
        "scene_en": it.get("scene_en", ""),
        "scene_pt": it.get("scene_pt", it.get("scene_en", "")),
        "image_url": _resolve_scene_image(it["id"]),
        "chunk": it["chunk"],
        "target_tokens": tokens,
        "bank_tokens": shuffled,
        "text_pt": it.get("text_pt", it["text"]),
        "tip_pt": it["tip_pt"],
    }


def _ex_match_concept(
    step_id: str, items: list[dict[str, Any]], indices: list[int], rng: random.Random, tag: str
) -> dict[str, Any]:
    chosen = [items[i] for i in indices]
    left = [
        {
            "pair_id": it["id"],
            "scene": it["scene"],
            "scene_pt": it.get("scene_pt", it.get("scene_en", "")),
            "image_url": _resolve_scene_image(it["id"]),
        }
        for it in chosen
    ]
    right = [{"pair_id": it["id"], "chunk": it["chunk"], "text": it["text"], "text_pt": it.get("text_pt", it["text"])} for it in chosen]
    rng.shuffle(left)
    rng.shuffle(right)
    return {
        "id": f"{step_id}_match_{tag}",
        "kind": "match_concept",
        "modality": "🔗 Conexão de Conceitos",
        "prompt_pt": "Conecte cada cenário ilustrado ao conceito ou comando de segurança correspondente:",
        "left": left,
        "right": right,
    }


def build_stage_lesson(step_id: str, mode: str = "mixed") -> dict[str, Any]:
    """Monta a sessao interativa de uma etapa (20 perguntas variadas no modo 'mixed')."""
    found = find_step(step_id)
    if not found:
        raise ValueError(f"Etapa desconhecida: {step_id}")
    mod_id, step = found

    clean_mode = mode if mode in VALID_LESSON_MODES else "mixed"
    stages = _load_all_stages()
    st = stages.get(step_id)
    if not st or not st.get("items"):
        stages = _load_all_stages(force=True)
        st = stages.get(step_id)

    if not st or len(st.get("items", [])) < 4:
        raise ValueError(f"Conteudo interativo ainda nao disponivel para a etapa: {step_id}")

    items: list[dict[str, Any]] = st["items"]
    n = len(items)
    rng = random.Random()
    order = list(range(n))
    rng.shuffle(order)

    def pick(k: int) -> int:
        return order[k % n]

    progress = load_progress()
    adaptive_tier = int(progress.get("adaptive_tier", 1) or 1)
    exercises: list[dict[str, Any]] = []

    if clean_mode == "mixed":
        # EXATAMENTE 20 questoes variadas cobrindo todas as 4 modalidades!
        exercises = [
            _ex_scenario_to_defense(step_id, items, pick(0), rng, "1"),
            _ex_cloze(step_id, items, pick(1), rng, "2"),
            _ex_order_steps(step_id, items, pick(2), rng, "3"),
            _ex_match_concept(step_id, items, [pick(0), pick(1), pick(2), pick(3)], rng, "4"),
            _ex_scenario_to_defense(step_id, items, pick(3), rng, "5"),
            _ex_cloze(step_id, items, pick(4), rng, "6"),
            _ex_order_steps(step_id, items, pick(5), rng, "7"),
            _ex_scenario_to_defense(step_id, items, pick(4), rng, "8"),
            _ex_cloze(step_id, items, pick(0), rng, "9"),
            _ex_match_concept(step_id, items, [pick(2), pick(3), pick(4), pick(5)], rng, "10"),
            _ex_scenario_to_defense(step_id, items, pick(5), rng, "11"),
            _ex_cloze(step_id, items, pick(2), rng, "12"),
            _ex_order_steps(step_id, items, pick(0), rng, "13"),
            _ex_scenario_to_defense(step_id, items, pick(1), rng, "14"),
            _ex_cloze(step_id, items, pick(3), rng, "15"),
            _ex_order_steps(step_id, items, pick(4), rng, "16"),
            _ex_match_concept(step_id, items, [pick(0), pick(2), pick(4), pick(5)], rng, "17"),
            _ex_scenario_to_defense(step_id, items, pick(2), rng, "18"),
            _ex_cloze(step_id, items, pick(5), rng, "19"),
            _ex_order_steps(step_id, items, pick(1), rng, "20"),
        ]
        if adaptive_tier >= 3:
            # Modo Desafio SOC/Pentest comeca direto por construcao ativa e lacunas
            exercises = exercises[1:3] + [exercises[0]] + exercises[3:]
    elif clean_mode == "visual":
        exercises = [
            _ex_scenario_to_defense(step_id, items, pick(0), rng, "v1"),
            _ex_scenario_to_defense(step_id, items, pick(1), rng, "v2"),
            _ex_scenario_to_defense(step_id, items, pick(2), rng, "v3"),
            _ex_scenario_to_defense(step_id, items, pick(3), rng, "v4"),
            _ex_scenario_to_defense(step_id, items, pick(4), rng, "v5"),
            _ex_scenario_to_defense(step_id, items, pick(5), rng, "v6"),
        ]
    elif clean_mode == "cloze":
        exercises = [
            _ex_cloze(step_id, items, pick(i), rng, f"c{i + 1}")
            for i in range(min(6, n))
        ]
    elif clean_mode == "builder":
        exercises = [
            _ex_order_steps(step_id, items, pick(i), rng, f"b{i + 1}")
            for i in range(min(6, n))
        ]
    elif clean_mode == "match":
        exercises = [
            _ex_match_concept(step_id, items, [pick(0), pick(1), pick(2), pick(3)], rng, "m1"),
            _ex_match_concept(step_id, items, [pick(2), pick(3), pick(4), pick(5)], rng, "m2"),
            _ex_match_concept(step_id, items, [pick(0), pick(2), pick(4), pick(5)], rng, "m3"),
            _ex_match_concept(step_id, items, [pick(1), pick(3), pick(4), pick(5)], rng, "m4"),
        ]

    return {
        "step_id": step_id,
        "module_id": mod_id,
        "step_title": step["title"],
        "team": step["team"],
        "command": step["command"],
        "chat_prompt": step["chat_prompt"],
        "mode": clean_mode,
        "concept_pt": st.get("concept_pt", step["summary"]),
        "pattern": st.get("pattern", step["command"]),
        "study_cards": [
            {
                "id": it["id"],
                "scene": it["scene"],
                "scene_en": it.get("scene_en", ""),
                "scene_pt": it.get("scene_pt", it.get("scene_en", "")),
                "image_url": _resolve_scene_image(it["id"]),
                "text": it["text"],
                "text_pt": it.get("text_pt", it["text"]),
                "chunk": it["chunk"],
                "key": it["key"],
                "tip_pt": it["tip_pt"],
            }
            for it in items
        ],
        "xp_lesson": 50,
        "xp_quiz": step["xp"],
        "adaptive_tier": adaptive_tier,
        "total_exercises": len(exercises),
        "exercises": exercises,
    }


def _load_term_cache() -> dict[str, Any]:
    if not TERM_CACHE_FILE.exists():
        return {}
    try:
        data = json.loads(TERM_CACHE_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_term_cache(cache: dict[str, Any]) -> None:
    try:
        TERM_CACHE_FILE.write_text(json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def _lookup_in_local_dict(term: str) -> dict[str, Any] | None:
    low = term.lower().strip()
    if low in LOCAL_CYBER_TERMS:
        entry = LOCAL_CYBER_TERMS[low]
        return {
            "term": entry["title"],
            "explanation_pt": entry["summary_pt"],
            "example": entry["example"],
            "source": "local_dict",
            "cached": False,
        }
    for g in GLOSSARY:
        g_term = g["term"].lower()
        if low == g_term or (len(low) >= 3 and low in g_term.split()):
            return {
                "term": g["term"],
                "explanation_pt": f"{g['definition']} Analogia: {g['analogy']}",
                "example": f"Categoria: {g['category']}",
                "source": "glossary",
                "cached": False,
            }
    return None


def lookup_term_in_context(
    term: str,
    context_sentence: str = "",
    model: str = DEFAULT_MODEL,
) -> dict[str, Any]:
    """Click-a-Term: explica qualquer termo/comando tecnico clicado (dicionario local -> cache -> Ollama)."""
    clean_term = re.sub(r"^[^A-Za-z0-9./_-]+|[^A-Za-z0-9./_-]+$", "", (term or "").strip())
    if not clean_term:
        raise ValueError("Termo técnico inválido.")

    local_hit = _lookup_in_local_dict(clean_term)
    if local_hit:
        return local_hit

    ctx = (context_sentence or "").strip()[:240]
    cache_key = f"{clean_term.lower()}|{ctx.lower()[:60]}"
    cache = _load_term_cache()
    if cache_key in cache:
        return {**cache[cache_key], "cached": True}

    prompt = (
        f'O aluno de Cibersegurança clicou no termo/comando "{clean_term}" '
        + (f'no contexto: "{ctx}".\n' if ctx else ".\n")
        + "Retorne APENAS um JSON válido com estas 3 chaves exatas:\n"
        '{"term": "' + clean_term + '", '
        '"explanation_pt": "explicação didática curta em português brasileiro (1-2 frases) focada em cibersegurança", '
        '"example": "1 exemplo prático curto de comando, regra ou uso em defesa/segurança"}'
    )

    try:
        import ollama

        resp = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            format="json",
            options={"temperature": 0.25, "num_ctx": 2048},
        )
        raw = (resp.get("message", {}).get("content", "") or "").strip()
        parsed = json.loads(raw)
        result = {
            "term": str(parsed.get("term") or clean_term).strip(),
            "explanation_pt": str(parsed.get("explanation_pt") or "").strip()
            or f"Termo técnico usado em cibersegurança no contexto de {ctx or 'segurança ofensiva e defensiva'}.",
            "example": str(parsed.get("example") or ctx or f"Estude '{clean_term}' na etapa atual ou no Chat Tutor.").strip(),
            "source": "ai",
        }
        cache[cache_key] = result
        _save_term_cache(cache)
        return {**result, "cached": False}
    except Exception:
        return {
            "term": clean_term,
            "explanation_pt": f"Termo técnico de cibersegurança no contexto: {ctx or 'prática de segurança'}. (Ollama offline para consulta estendida.)",
            "example": f"Salve '{clean_term}' no seu baralho SRS ou pergunte ao Chat Tutor com RAG.",
            "source": "fallback",
            "cached": False,
        }
