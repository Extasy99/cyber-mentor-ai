"""Motor de Nivelamento Diagnostico em Ciberseguranca (35 questoes: 5 por modulo, formatos variados + SVGs)."""

from __future__ import annotations

import json
import random
import re
from datetime import date
from pathlib import Path
from typing import Any

from cyber_mentor.config import DEFAULT_MODEL
from cyber_mentor.curriculum import MODULES, get_curriculum_state, load_progress, save_progress
from cyber_mentor.lessons import _make_cloze_sentence, _resolve_scene_image, _tokenize_for_builder

LESSONS_DATA_DIR = Path(__file__).resolve().parent / "lessons_data"

MODULE_LEVEL_META: list[dict[str, Any]] = [
    {"module_id": "mod1", "label": "Fundamentos & IA Local", "start_step_index": 0},
    {"module_id": "mod_linux", "label": "Linux & Terminal", "start_step_index": 3},
    {"module_id": "mod2", "label": "Git & DevSecOps", "start_step_index": 7},
    {"module_id": "mod3", "label": "Python & RAG", "start_step_index": 10},
    {"module_id": "mod4", "label": "Redes & Blue Team / SOC", "start_step_index": 13},
    {"module_id": "mod5", "label": "Red Team & OWASP", "start_step_index": 16},
    {"module_id": "mod6", "label": "AI Security & Portfólio", "start_step_index": 19},
]

_EXAM_CACHE: list[dict[str, Any]] | None = None


def _load_module_items(module_id: str) -> list[dict[str, Any]]:
    path = LESSONS_DATA_DIR / f"{module_id}.json"
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    items: list[dict[str, Any]] = []
    for st in data.get("stages", {}).values():
        for it in st.get("items", []):
            items.append(it)
    return items


def _build_placement_questions() -> list[dict[str, Any]]:
    """Constroi 35 questoes deterministicas (5 por modulo x 7 modulos) nos 4 formatos interativos."""
    global _EXAM_CACHE
    if _EXAM_CACHE is not None:
        return _EXAM_CACHE

    questions: list[dict[str, Any]] = []
    rng = random.Random(20261211)

    for meta in MODULE_LEVEL_META:
        mod_id = meta["module_id"]
        mod_label = meta["label"]
        items = _load_module_items(mod_id)
        if len(items) < 6:
            continue

        # Seleciona itens espalhados pelas etapas do modulo
        step_stride = max(1, len(items) // 6)
        chosen = [items[(i * step_stride) % len(items)] for i in range(6)]

        def pick_distractors(target_it: dict[str, Any], k: int = 3) -> list[dict[str, Any]]:
            pool = [x for x in items if x["id"] != target_it["id"]]
            return rng.sample(pool, min(k, len(pool)))

        # 5 questoes por modulo:
        # 1. scenario_to_defense | 2. cloze | 3. order_steps | 4. match_concept | 5. scenario_to_defense
        plan = [
            ("scenario_to_defense", 0),
            ("cloze", 1),
            ("order_steps", 2),
            ("match_concept", 3),
            ("scenario_to_defense", 4),
        ]

        for q_num, (kind, c_idx) in enumerate(plan, start=1):
            it = chosen[c_idx]
            qid = f"pl_{mod_id}_{q_num}"

            if kind == "scenario_to_defense":
                dists = pick_distractors(it, 3)
                opts = [
                    {"text": it["text"], "text_pt": it.get("text_pt", it["text"]), "ok": True},
                    *[{"text": d["text"], "text_pt": d.get("text_pt", d["text"]), "ok": False} for d in dists],
                ]
                rng.shuffle(opts)
                questions.append(
                    {
                        "id": qid,
                        "module_id": mod_id,
                        "level": mod_label,
                        "skill": "Cenários & Defesa",
                        "kind": "scenario_to_defense",
                        "prompt": "Qual prática ou ação de cibersegurança corresponde a este cenário?",
                        "scene": it["scene"],
                        "scene_pt": it.get("scene_pt", it.get("scene_en", "")),
                        "image_url": _resolve_scene_image(it["id"]),
                        "options": [o["text"] for o in opts],
                        "options_pt": [o["text_pt"] for o in opts],
                        "correct_index": next(i for i, o in enumerate(opts) if o["ok"]),
                    }
                )
            elif kind == "cloze":
                opts = [it["key"], *it["distractors"][:3]]
                rng.shuffle(opts)
                questions.append(
                    {
                        "id": qid,
                        "module_id": mod_id,
                        "level": mod_label,
                        "skill": "Comandos & Lacunas",
                        "kind": "cloze",
                        "prompt": "Complete o comando ou conceito técnico que falta:",
                        "scene": it["scene"],
                        "scene_pt": it.get("scene_pt", it.get("scene_en", "")),
                        "image_url": _resolve_scene_image(it["id"]),
                        "sentence_blank": _make_cloze_sentence(it["text"], it["key"]),
                        "full_text_pt": it.get("text_pt", it["text"]),
                        "options": opts,
                        "correct_index": opts.index(it["key"]),
                    }
                )
            elif kind == "order_steps":
                tokens = _tokenize_for_builder(it["text"])
                shuffled = list(tokens)
                for _ in range(5):
                    rng.shuffle(shuffled)
                    if shuffled != tokens:
                        break
                questions.append(
                    {
                        "id": qid,
                        "module_id": mod_id,
                        "level": mod_label,
                        "skill": "Sequência de Defesa",
                        "kind": "order_steps",
                        "prompt": "Monte a afirmação técnica na ordem certa tocando nos blocos:",
                        "scene": it["scene"],
                        "scene_pt": it.get("scene_pt", it.get("scene_en", "")),
                        "image_url": _resolve_scene_image(it["id"]),
                        "target_tokens": tokens,
                        "bank_tokens": shuffled,
                        "text_pt": it.get("text_pt", it["text"]),
                        "correct_text": " ".join(tokens),
                    }
                )
            elif kind == "match_concept":
                pair_items = [chosen[0], chosen[1], chosen[3], chosen[5]]
                left = [
                    {
                        "pair_id": p["id"],
                        "scene": p["scene"],
                        "scene_pt": p.get("scene_pt", p.get("scene_en", "")),
                        "image_url": _resolve_scene_image(p["id"]),
                    }
                    for p in pair_items
                ]
                right = [{"pair_id": p["id"], "chunk": p["chunk"]} for p in pair_items]
                rng.shuffle(left)
                rng.shuffle(right)
                questions.append(
                    {
                        "id": qid,
                        "module_id": mod_id,
                        "level": mod_label,
                        "skill": "Conexão de Conceitos",
                        "kind": "match_concept",
                        "prompt": "Conecte cada cenário ilustrado ao conceito técnico correspondente:",
                        "left": left,
                        "right": right,
                        "expected_pairs": {p["id"]: p["id"] for p in pair_items},
                    }
                )

    _EXAM_CACHE = questions
    return questions


def get_placement_exam() -> dict[str, Any]:
    progress = load_progress()
    prev = progress.get("placement")
    qs = _build_placement_questions()
    safe_qs = [
        {k: v for k, v in q.items() if k not in {"correct_index", "correct_text", "target_tokens", "expected_pairs"}}
        for q in qs
    ]
    return {
        "total_questions": len(safe_qs),
        "per_module": 5,
        "modules": [m["label"] for m in MODULE_LEVEL_META],
        "questions": safe_qs,
        "previous_result": prev,
    }


def _norm_text(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[.?!…]+$", "", str(s or "").strip())).lower()


def _generate_roadmap(
    placed_label: str,
    score: int,
    total: int,
    skill_pcts: dict[str, int],
    model: str = DEFAULT_MODEL,
) -> str:
    weakest = min(skill_pcts.items(), key=lambda kv: kv[1])[0] if skill_pcts else "Comandos & Lacunas"
    strongest = max(skill_pcts.items(), key=lambda kv: kv[1])[0] if skill_pcts else "Cenários & Defesa"
    fallback = (
        f"Diagnóstico concluído no nível {placed_label} ({score}/{total} acertos). "
        f"Seu ponto mais forte foi {strongest} e vamos reforçar {weakest}. "
        f"Todas as etapas até {placed_label} foram desbloqueadas ZERADAS (0 XP grátis) para você acumular 100% dos pontos no seu estudo diário!"
    )
    try:
        import ollama

        prompt = (
            f"Um aluno concluiu o nivelamento diagnóstico de Cibersegurança (35 questões cobrindo Fundamentos, Linux, Git/DevSecOps, "
            f"Python/RAG, Redes/Blue Team, Red Team/OWASP e AI Security) e ficou no nível '{placed_label}' ({score}/{total} acertos). "
            f"Desempenho por formato: {json.dumps(skill_pcts, ensure_ascii=False)}.\n"
            "Escreva um feedback curto e motivador em português brasileiro (máximo 3 frases, sem markdown), lembrando que as etapas "
            "até o nível dele foram desbloqueadas zeradas para ganhar XP estudando na prática."
        )
        resp = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.35, "num_ctx": 1024},
        )
        txt = (resp.get("message", {}).get("content", "") or "").strip()
        if len(txt) >= 25:
            return txt[:480]
    except Exception:
        pass
    return fallback


def evaluate_placement(answers: dict[str, Any], model: str = DEFAULT_MODEL) -> dict[str, Any]:
    """Avalia as 35 questoes e desbloqueia ate o modulo avaliado com 0 XP gratis e 0 etapas auto-concluidas."""
    qs = _build_placement_questions()
    by_mod_hits: dict[str, int] = {m["module_id"]: 0 for m in MODULE_LEVEL_META}
    by_mod_total: dict[str, int] = {m["module_id"]: 0 for m in MODULE_LEVEL_META}
    by_skill_hits: dict[str, int] = {}
    by_skill_total: dict[str, int] = {}

    total_correct = 0
    for q in qs:
        qid = q["id"]
        mid = q["module_id"]
        sk = q["skill"]
        by_mod_total[mid] += 1
        by_skill_total[sk] = by_skill_total.get(sk, 0) + 1

        ans = answers.get(qid)
        is_ok = False
        if q["kind"] == "order_steps":
            built = " ".join(str(x) for x in ans) if isinstance(ans, list) else str(ans or "")
            is_ok = _norm_text(built) == _norm_text(q["correct_text"])
        elif q["kind"] == "match_concept":
            if isinstance(ans, dict):
                expected = q["expected_pairs"]
                is_ok = len(ans) >= len(expected) and all(ans.get(k) == v for k, v in expected.items())
            elif ans is True:
                is_ok = True
        else:
            try:
                is_ok = ans is not None and int(ans) == int(q["correct_index"])
            except Exception:
                is_ok = False

        if is_ok:
            total_correct += 1
            by_mod_hits[mid] += 1
            by_skill_hits[sk] = by_skill_hits.get(sk, 0) + 1

    module_pcts = {
        m["label"]: round((by_mod_hits[m["module_id"]] / max(1, by_mod_total[m["module_id"]])) * 100)
        for m in MODULE_LEVEL_META
    }
    skill_pcts = {
        sk: round((by_skill_hits.get(sk, 0) / max(1, tot)) * 100)
        for sk, tot in by_skill_total.items()
    }

    # Avanca enquanto o aluno pontuar >= 60% (3/5) no modulo atual
    placed_idx = 0
    for i in range(len(MODULE_LEVEL_META) - 1):
        mid = MODULE_LEVEL_META[i]["module_id"]
        pct_i = round((by_mod_hits[mid] / max(1, by_mod_total[mid])) * 100)
        if pct_i >= 60:
            placed_idx = i + 1
        else:
            break

    placed_meta = MODULE_LEVEL_META[placed_idx]
    unlocked_until_index = int(placed_meta["start_step_index"])
    pct_overall = round((total_correct / max(1, len(qs))) * 100)
    roadmap_pt = _generate_roadmap(
        placed_label=placed_meta["label"],
        score=total_correct,
        total=len(qs),
        skill_pcts=skill_pcts,
        model=model,
    )

    # ZERO XP gratis e ZERO etapas auto-concluidas!
    progress = load_progress()
    adaptive_tier = 3 if pct_overall >= 85 else (2 if pct_overall >= 65 else 1)
    progress["adaptive_tier"] = adaptive_tier
    progress["placement"] = {
        "completed": True,
        "date": date.today().isoformat(),
        "placed_module": placed_meta["module_id"],
        "placed_level": placed_meta["label"],
        "unlocked_until_index": unlocked_until_index,
        "score": total_correct,
        "total": len(qs),
        "pct": pct_overall,
        "skill_pcts": skill_pcts,
        "module_pcts": module_pcts,
        "roadmap_pt": roadmap_pt,
    }
    save_progress(progress)

    return {
        "placement": progress["placement"],
        "curriculum": get_curriculum_state(),
    }
