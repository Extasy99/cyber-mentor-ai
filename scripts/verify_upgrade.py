"""Verificacao ponta-a-ponta do upgrade CyberMentor AI (RAG + TestClient + 132 SVGs)."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from cyber_mentor.curriculum import MODULES, PROGRESS_FILE
from cyber_mentor.lessons import LESSONS_DATA_DIR
from cyber_mentor.rag import CyberRAG
from cyber_mentor.server import app


def main() -> None:
    # 1. Re-index ChromaDB and verify new docs
    rag = CyberRAG()
    n_files, n_chunks = rag.reindex()
    print(f"[OK] ChromaDB reindexado: {n_files} arquivos, {n_chunks} trechos")
    hits = rag.search("Playbook SOC triagem de phishing SPF DKIM DMARC SIEM", top_k=3)
    hit_sources = [h.source for h in hits]
    print(f"[OK] Busca RAG nova base: {hit_sources}")
    assert n_files >= 13 and n_chunks > 0, "Falha na indexacao RAG"

    # Backup .user_progress.json so verification leaves clean state
    backup_text = PROGRESS_FILE.read_text(encoding="utf-8") if PROGRESS_FILE.exists() else None
    try:
        client = TestClient(app)

        # 2. /api/health
        r = client.get("/api/health")
        assert r.status_code == 200 and r.json()["status"] == "ok", r.text
        print("[OK] GET /api/health -> 200")

        # 3. /api/curriculum
        r = client.get("/api/curriculum")
        assert r.status_code == 200, r.text
        cur = r.json()
        assert len(cur["modules"]) == 7, f"Esperado 7 modulos, veio {len(cur['modules'])}"
        assert cur["total_steps"] == 22, f"Esperado 22 etapas, veio {cur['total_steps']}"
        assert cur["daily_goal"]["target"] == 20
        assert "readiness" in cur and "tracks" in cur["readiness"]
        print(f"[OK] GET /api/curriculum -> {len(cur['modules'])} modulos, {cur['total_steps']} etapas, readiness OK")

        # 4. /api/placement
        r = client.get("/api/placement")
        assert r.status_code == 200, r.text
        pl = r.json()
        assert pl["total_questions"] == 35, f"Esperado 35 questoes, veio {pl['total_questions']}"
        print(f"[OK] GET /api/placement -> {pl['total_questions']} questoes (7 modulos x 5)")

        # Enable free_mode temporarily to verify all 22 stages via API
        r = client.post("/api/curriculum/free-mode", json={"enabled": True})
        assert r.status_code == 200 and r.json()["free_mode"] is True

        # 5. /api/stage/<step_id> for all 22 stages + focused modes
        all_step_ids = [s["id"] for m in MODULES for s in m["steps"]]
        for sid in all_step_ids:
            rs = client.get(f"/api/stage/{sid}?mode=mixed")
            assert rs.status_code == 200, f"Falha em {sid}: {rs.text}"
            payload = rs.json()
            assert payload["total_exercises"] == 20, f"{sid} retornou {payload['total_exercises']} exercicios"
        for mode in ("visual", "cloze", "builder", "match"):
            rm = client.get(f"/api/stage/m1_s1?mode={mode}")
            assert rm.status_code == 200 and rm.json()["total_exercises"] >= 4
        print(f"[OK] GET /api/stage/<step_id> -> todas as {len(all_step_ids)} etapas com 20 questoes + 4 modos focados")

        # 6. /api/term/lookup
        rt = client.post("/api/term/lookup", json={"term": "SIEM", "context": "SIEM correlates logs"})
        assert rt.status_code == 200 and rt.json()["source"] == "local_dict", rt.text
        rt2 = client.post("/api/term/lookup", json={"term": "Wireshark", "context": "Filter Wireshark"})
        assert rt2.status_code == 200 and rt2.json()["source"] in {"glossary", "local_dict"}, rt2.text
        print("[OK] POST /api/term/lookup -> SIEM & Wireshark resolvidos instantaneamente")

        # 7. /api/srs/queue, /api/srs/mine, /api/srs/review
        rq = client.get("/api/srs/queue")
        assert rq.status_code == 200 and rq.json()["builtin_count"] == 36, rq.text
        rmine = client.post(
            "/api/srs/mine",
            json={"front": "Test Concept SSH Ed25519", "back": "Chave moderna", "category": "Linux", "tag": "Teste"},
        )
        assert rmine.status_code == 200 and rmine.json()["created"] is True, rmine.text
        mined_id = rmine.json()["card"]["id"]
        rrev = client.post("/api/srs/review", json={"card_id": mined_id, "rating": "good"})
        assert rrev.status_code == 200 and rrev.json()["interval"] == 1, rrev.text
        print(f"[OK] SRS SM-2 (/queue, /mine, /review) -> {rq.json()['builtin_count']} cards built-in + mining OK")

        # 8. All 132 SVG scene files return HTTP 200
        item_ids: list[str] = []
        for p in sorted(LESSONS_DATA_DIR.glob("mod*.json")):
            d = json.loads(p.read_text(encoding="utf-8"))
            for st in d.get("stages", {}).values():
                for it in st.get("items", []):
                    item_ids.append(it["id"])
        assert len(item_ids) == 132, f"Esperado 132 itens, veio {len(item_ids)}"
        for iid in item_ids:
            rsvg = client.get(f"/static/scenes/{iid}.svg?v=2")
            assert rsvg.status_code == 200 and "<svg" in rsvg.text, f"SVG ausente ou invalido: {iid}"
        print(f"[OK] GET /static/scenes/<item_id>.svg?v=2 -> todos os {len(item_ids)} SVGs retornaram HTTP 200!")

        # 9. Verify index.html & static assets ?v=3
        ri = client.get("/")
        assert ri.status_code == 200 and "/static/styles.css?v=3" in ri.text and "/static/app.js?v=3" in ri.text
        print("[OK] GET / -> index.html servido com ?v=3")

    finally:
        if backup_text is not None:
            PROGRESS_FILE.write_text(backup_text, encoding="utf-8")
        elif PROGRESS_FILE.exists():
            PROGRESS_FILE.unlink()
    print("\n=== TODAS AS VERIFICACOES PASSARAM 100%! ===")


if __name__ == "__main__":
    main()
