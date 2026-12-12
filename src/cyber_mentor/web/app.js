/* CyberMentor AI — Linear Studio + Duolingo-Style Cybersecurity Frontend Controller */

const PLACEMENT_DRAFT_KEY = "cyber_placement_draft_v1";
const LANG_MODE_KEY = "cyber_lang_mode_v1";

const state = {
  view: "track",
  filter: "all",
  glossaryCat: "Todos",
  langMode: localStorage.getItem(LANG_MODE_KEY) || "flip", // "flip" | "both" | "pt"
  flippedItems: {},
  curriculum: null,
  glossary: null,
  messages: [],
  streaming: false,
  quiz: {
    step: null,
    data: null,
    answers: {},
    graded: false,
    loading: false,
  },
  stage: {
    step: null,
    mode: "mixed",
    data: null,
    idx: 0,
    correctCount: 0,
    sessionXp: 0,
    answered: false,
    wasCorrect: false,
    builderPicked: [],
    matchLeftSel: null,
    matchPairsDone: {},
    finished: false,
  },
  placement: {
    data: null,
    idx: 0,
    answers: {},
    retaking: false,
    submitting: false,
    matchLeftSel: null,
  },
  srs: {
    data: null,
    revealed: false,
  },
  popover: {
    term: "",
    explanation: "",
  },
};

// ================= UTILITIES =================
function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function renderClickableTerms(text, contextStr = "") {
  const safeCtx = escapeHtml(contextStr || text || "");
  return String(text || "")
    .split(/(\s+)/)
    .map((part) => {
      if (/^\s+$/.test(part)) return part;
      const clean = part.replace(/^[^A-Za-z0-9./_-]+|[^A-Za-z0-9./_-]+$/g, "");
      if (clean.length < 2) return escapeHtml(part);
      return `<span class="click-term" data-term="${escapeHtml(clean)}" data-ctx="${safeCtx}">${escapeHtml(part)}</span>`;
    })
    .join("");
}

function renderMarkdown(raw) {
  let text = escapeHtml(raw || "");
  const codeBlocks = [];
  text = text.replace(/```([\w-]*)\n([\s\S]*?)```/g, (_, lang, code) => {
    const idx = codeBlocks.length;
    codeBlocks.push(
      `<pre><button class="copy-code-btn" onclick="copyCodeBlock(this)">Copiar</button><code>${code.trim()}</code></pre>`
    );
    return `@@CODEBLOCK_${idx}@@`;
  });
  text = text.replace(/`([^`\n]+)`/g, "<code>$1</code>");
  text = text.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  text = text.replace(/\*([^*\n]+)\*/g, "<em>$1</em>");
  text = text.replace(/^### (.+)$/gm, "<h3>$1</h3>");
  text = text.replace(/^## (.+)$/gm, "<h2>$1</h2>");
  text = text.replace(/^# (.+)$/gm, "<h1>$1</h1>");

  const lines = text.split("\n");
  let html = "";
  let inUl = false;
  let inOl = false;

  const closeLists = () => {
    if (inUl) { html += "</ul>"; inUl = false; }
    if (inOl) { html += "</ol>"; inOl = false; }
  };

  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed) { closeLists(); continue; }
    if (trimmed.startsWith("@@CODEBLOCK_") || trimmed.startsWith("<h")) {
      closeLists();
      html += trimmed;
      continue;
    }
    const ulMatch = trimmed.match(/^[-*•]\s+(.+)$/);
    const olMatch = trimmed.match(/^\d+\.\s+(.+)$/);
    if (ulMatch) {
      if (inOl) { html += "</ol>"; inOl = false; }
      if (!inUl) { html += "<ul>"; inUl = true; }
      html += `<li>${ulMatch[1]}</li>`;
    } else if (olMatch) {
      if (inUl) { html += "</ul>"; inUl = false; }
      if (!inOl) { html += "<ol>"; inOl = true; }
      html += `<li>${olMatch[1]}</li>`;
    } else {
      closeLists();
      html += `<p>${trimmed}</p>`;
    }
  }
  closeLists();
  codeBlocks.forEach((blk, idx) => {
    html = html.replace(`@@CODEBLOCK_${idx}@@`, blk);
  });
  return html;
}

window.copyCodeBlock = function (btn) {
  const code = btn.nextElementSibling?.innerText || "";
  navigator.clipboard.writeText(code).then(() => {
    const old = btn.textContent;
    btn.textContent = "Copiado!";
    setTimeout(() => (btn.textContent = old), 1400);
  });
};

window.copyCommand = function (cmd) {
  navigator.clipboard.writeText(cmd).then(() => showToast(`Comando copiado: ${cmd}`));
};

function showToast(msg) {
  const container = document.getElementById("toast-container");
  const el = document.createElement("div");
  el.className = "toast";
  el.textContent = msg;
  container.appendChild(el);
  setTimeout(() => el.remove(), 3400);
}

function getSelectedModel() {
  const sel = document.getElementById("model-select");
  return sel && sel.value ? sel.value : "cyber-tutor";
}

// ================= NAVIGATION & STRICT PLACEMENT GATE =================
function isPlacementLocked() {
  return state.curriculum && !state.curriculum.placement_completed;
}

function updateNavGate() {
  const locked = isPlacementLocked();
  document.querySelectorAll(".nav-item").forEach((btn) => {
    const v = btn.dataset.view;
    const lockThis = locked && v !== "placement";
    btn.classList.toggle("locked", lockThis);
    btn.disabled = lockThis;
  });
  const badge = document.getElementById("nav-placement-badge");
  if (state.curriculum?.placement_completed) {
    badge.textContent = state.curriculum.placement?.placed_level || "Concluído";
  } else {
    badge.textContent = "Obrigatório";
  }
  const banner = document.getElementById("placement-gate-banner");
  if (banner) banner.classList.toggle("hidden", !locked);
}

window.switchView = function (viewName) {
  if (isPlacementLocked() && viewName !== "placement") {
    showToast("🔒 Conclua o Nivelamento Diagnóstico primeiro para liberar a plataforma.");
    viewName = "placement";
  }
  hideTermPopover();
  state.view = viewName;
  document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
  const targetEl = document.getElementById(`view-${viewName}`);
  if (targetEl) targetEl.classList.add("active");

  document.querySelectorAll(".nav-item").forEach((btn) => {
    const activeMatch = btn.dataset.view === viewName || (viewName === "stage" && btn.dataset.view === "track");
    btn.classList.toggle("active", activeMatch);
  });

  if (viewName === "placement") loadPlacement();
  if (viewName === "srs") loadSrsQueue();
  if (viewName === "knowledge") loadKnowledge();
  if (viewName === "glossary" && !state.glossary) loadGlossary();
};

document.querySelectorAll(".nav-item").forEach((btn) => {
  btn.addEventListener("click", () => switchView(btn.dataset.view));
});

// ================= CLICK-A-TERM POPOVER & 1-CLICK MINING =================
function hideTermPopover() {
  document.getElementById("term-popover")?.classList.add("hidden");
}

async function openTermPopover(targetEl, term, contextStr) {
  const pop = document.getElementById("term-popover");
  const rect = targetEl.getBoundingClientRect();
  const top = Math.min(window.innerHeight - 230, Math.max(12, rect.bottom + 8));
  const left = Math.min(window.innerWidth - 385, Math.max(12, rect.left));
  pop.style.top = `${top}px`;
  pop.style.left = `${left}px`;
  pop.classList.remove("hidden");

  document.getElementById("tp-title").textContent = term;
  document.getElementById("tp-body").textContent = "Consultando glossário técnico e cyber-tutor...";
  document.getElementById("tp-example").textContent = "";
  document.getElementById("tp-source").textContent = "";
  state.popover = { term, explanation: "" };

  try {
    const res = await fetch("/api/term/lookup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ term, context: contextStr, model: getSelectedModel() }),
    });
    const data = await res.json();
    document.getElementById("tp-title").textContent = data.term || term;
    document.getElementById("tp-body").textContent = data.explanation_pt || "";
    document.getElementById("tp-example").textContent = data.example || "";
    const srcMap = {
      local_dict: "⚡ Dicionário Cyber",
      glossary: "📚 Glossário Local",
      ai: data.cached ? "💾 Cache IA" : "🤖 cyber-tutor",
      fallback: "📌 Contexto local",
    };
    document.getElementById("tp-source").textContent = srcMap[data.source] || "";
    state.popover = {
      term: data.term || term,
      explanation: `${data.explanation_pt || ""}${data.example ? " | Ex.: " + data.example : ""}`.trim(),
    };
  } catch (err) {
    document.getElementById("tp-body").textContent = `Erro ao consultar termo: ${err.message}`;
  }
}

document.addEventListener("click", (e) => {
  const termEl = e.target.closest(".click-term");
  if (termEl) {
    e.stopPropagation();
    openTermPopover(termEl, termEl.dataset.term, termEl.dataset.ctx || "");
    return;
  }
  const pop = document.getElementById("term-popover");
  if (pop && !pop.classList.contains("hidden") && !pop.contains(e.target)) {
    hideTermPopover();
  }
});

document.getElementById("tp-close").addEventListener("click", hideTermPopover);
document.getElementById("tp-mine-btn").addEventListener("click", async () => {
  if (!state.popover.term) return;
  await mineConceptToSrs(state.popover.term, state.popover.explanation, "Click-a-Term", "Termo");
  hideTermPopover();
});

async function mineConceptToSrs(front, back, category = "Mineração", tag = "Conceito") {
  try {
    const res = await fetch("/api/srs/mine", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ front, back, category, tag }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Falha ao minerar conceito");
    if (data.curriculum) {
      state.curriculum = data.curriculum;
      renderCurriculum();
    }
    if (data.srs) {
      state.srs.data = data.srs;
      if (state.view === "srs") renderSrs();
    }
    showToast(data.created ? `⛏️ Salvo no SRS SM-2! (+10 XP): ${front}` : `ℹ️ Já está no seu baralho SRS: ${front}`);
  } catch (err) {
    showToast(`⚠️ ${err.message}`);
  }
}

// ================= STATUS & GPU TELEMETRY =================
async function refreshStatus(populateModels = false) {
  try {
    const res = await fetch("/api/status");
    const data = await res.json();

    const dot = document.getElementById("ollama-dot");
    const lbl = document.getElementById("ollama-label");
    dot.className = "status-dot " + (data.ollama_online ? "online" : "offline");
    lbl.textContent = data.ollama_online ? "Ollama Online • Local" : "Ollama Offline";
    document.getElementById("nav-kb-badge").textContent = data.rag_files;

    if (data.gpu) {
      document.getElementById("gpu-name").textContent = data.gpu.name;
      document.getElementById("gpu-temp").textContent = `${data.gpu.temp}°C`;
      document.getElementById("gpu-bar").style.width = `${data.gpu.pct}%`;
      document.getElementById("gpu-vram").textContent = `VRAM ${data.gpu.used_gb} / ${data.gpu.total_gb} GB`;
      document.getElementById("gpu-util").textContent = `GPU ${data.gpu.util}%`;
    }

    if (populateModels) {
      const sel = document.getElementById("model-select");
      sel.innerHTML = "";
      const list = data.models.length ? data.models : [data.default_model];
      list.forEach((m) => {
        const opt = document.createElement("option");
        opt.value = m;
        opt.textContent = `🤖 ${m}`;
        if (m === data.default_model) opt.selected = true;
        sel.appendChild(opt);
      });
    }
  } catch {
    document.getElementById("ollama-dot").className = "status-dot offline";
    document.getElementById("ollama-label").textContent = "Servidor desconectado";
  }
}

// ================= CURRICULUM (GAMIFIED TRACK) =================
async function loadCurriculum(isBoot = false) {
  const res = await fetch("/api/curriculum");
  state.curriculum = await res.json();
  renderCurriculum();
  updateNavGate();
  if (isBoot && !state.curriculum.placement_completed) {
    switchView("placement");
  }
}

function renderCurriculum() {
  const c = state.curriculum;
  if (!c) return;

  // Sidebar XP card
  document.getElementById("sb-rank").textContent = c.rank.title;
  document.getElementById("sb-level").textContent = `Nv. ${c.rank.level}`;
  document.getElementById("sb-bar").style.width = `${c.pct}%`;
  document.getElementById("sb-xp").textContent = `${c.xp} XP`;
  document.getElementById("sb-pct").textContent = `${c.pct}% concluído`;
  document.getElementById("nav-track-badge").textContent = `${c.pct}%`;
  document.getElementById("nav-srs-badge").textContent = c.srs_due_count ?? 0;

  const dg = c.daily_goal || { done: 0, target: 20, pct: 0 };
  const tier = c.adaptive_tier || { tier: 1, label: "Guiado" };
  document.getElementById("sb-daily").textContent = `Meta: ${dg.done}/${dg.target} hoje`;
  document.getElementById("sb-tier").textContent = `${tier.tier}: ${tier.label}`;

  // Free mode checkbox
  const freeToggle = document.getElementById("free-mode-toggle");
  if (freeToggle) freeToggle.checked = !!c.free_mode;

  // KPI cards
  document.getElementById("kpi-xp").textContent = `${c.xp} XP`;
  document.getElementById("kpi-xp-sub").textContent = `de ${c.max_xp} XP da trilha • Próx. nível: ${c.rank.next_xp} XP`;
  document.getElementById("kpi-daily").textContent = `${dg.done} / ${dg.target}`;
  document.getElementById("kpi-daily-sub").textContent = dg.done >= dg.target ? "🎉 Meta diária batida!" : `${dg.pct}% da meta diária de atividades`;
  document.getElementById("kpi-tier").textContent = `${tier.tier}: ${tier.label}`;
  const rd = c.readiness || { concepts_mastered: 0, mined_cards_count: 0, srs_reviews: 0, rolling_accuracy: 0, tracks: { soc: 0, appsec: 0, pentest: 0 } };
  document.getElementById("kpi-tier-sub").textContent = `Acurácia móvel: ${rd.rolling_accuracy}%`;
  document.getElementById("kpi-pct").textContent = `${c.pct}%`;
  document.getElementById("kpi-steps-sub").textContent = `${c.done_steps}/${c.total_steps} etapas • ${c.study_days} ${c.study_days === 1 ? "dia" : "dias"}`;
  document.getElementById("kpi-badges").textContent = `${c.unlocked_badge_count} / ${c.badges.length} desbloqueadas`;

  // Readiness Banner
  document.getElementById("rd-concepts").textContent = `${rd.concepts_mastered} conceitos dominados`;
  document.getElementById("rd-mined").textContent = `⛏️ ${rd.mined_cards_count} minerados`;
  document.getElementById("rd-srs").textContent = `🧠 ${rd.srs_reviews} revisões SRS`;
  const tracks = rd.tracks || { soc: 0, appsec: 0, pentest: 0 };
  document.getElementById("rd-soc-pct").textContent = `${tracks.soc}%`;
  document.getElementById("rd-soc-bar").style.width = `${tracks.soc}%`;
  document.getElementById("rd-appsec-pct").textContent = `${tracks.appsec}%`;
  document.getElementById("rd-appsec-bar").style.width = `${tracks.appsec}%`;
  document.getElementById("rd-pentest-pct").textContent = `${tracks.pentest}%`;
  document.getElementById("rd-pentest-bar").style.width = `${tracks.pentest}%`;

  // Badges
  const badgesGrid = document.getElementById("badges-grid");
  badgesGrid.innerHTML = c.badges
    .map(
      (b) => `
      <div class="badge-item ${b.unlocked ? "unlocked" : ""}" title="${escapeHtml(b.desc)}">
        <div class="badge-icon">${b.icon}</div>
        <div class="badge-name">${escapeHtml(b.name)}</div>
      </div>`
    )
    .join("");

  // Modules & Steps
  const container = document.getElementById("modules-container");
  container.innerHTML = "";

  c.modules.forEach((mod) => {
    const filteredSteps = mod.steps.filter((s) => {
      if (state.filter === "all") return true;
      if (state.filter === "pending") return !s.done;
      return s.team === state.filter;
    });
    if (!filteredSteps.length) return;

    const teamTag =
      mod.team === "blueteam"
        ? '<span class="tag tag-blue">Blue Team</span>'
        : mod.team === "redteam"
        ? '<span class="tag tag-red">Red Team</span>'
        : mod.team === "linux"
        ? '<span class="tag tag-amber">🐧 Linux</span>'
        : '<span class="tag tag-accent">Fundamentos &amp; IA</span>';

    const card = document.createElement("div");
    card.className = "card module-card";
    card.innerHTML = `
      <div class="module-header">
        <div>
          <div class="module-title-row">
            <span class="mono muted-label">${escapeHtml(mod.week)}</span>
            <span class="module-title">${escapeHtml(mod.title)}</span>
            ${teamTag}
          </div>
          <div class="module-sub">${escapeHtml(mod.subtitle)}</div>
        </div>
        <div class="module-progress-box">
          <div class="mono muted-label">${mod.done_count}/${mod.total_count} etapas • ${mod.pct}%</div>
          <div class="progress-track progress-sm" style="width:150px">
            <div class="progress-fill" style="width:${mod.pct}%"></div>
          </div>
        </div>
      </div>
      <div class="steps-list"></div>
    `;

    const listEl = card.querySelector(".steps-list");
    filteredSteps.forEach((s) => {
      const unlocked = s.unlocked !== false;
      const row = document.createElement("div");
      row.className = `step-row ${s.done ? "done" : ""} ${unlocked ? "clickable" : "locked"}`;
      const scoreBadge = s.best_score != null ? `<span class="tag tag-green">✓ Quiz ${s.best_score}/5</span>` : "";
      const lessonBadge = s.lesson_done ? `<span class="tag tag-blue">🎯 Lição Feita</span>` : "";
      const lockBadge = !unlocked ? `<span class="tag tag-neutral">🔒 Passe no Quiz anterior</span>` : "";

      row.innerHTML = `
        <div class="step-main">
          <button class="step-check ${s.done ? "checked" : ""}" title="${s.done ? "Desmarcar etapa" : unlocked ? "Abrir Lição Interativa" : "Etapa bloqueada"}">${s.done ? "✓" : unlocked ? "▶" : "🔒"}</button>
          <div style="min-width:0;flex:1">
            <div class="step-title">${escapeHtml(s.title)}</div>
            <div class="step-summary">${escapeHtml(s.summary)}</div>
            <div class="step-meta">
              <span class="pill pill-accent">+${s.xp} XP</span>
              ${lessonBadge}
              ${scoreBadge}
              ${lockBadge}
              <span class="cmd-chip" title="Clique para copiar comando">${escapeHtml(s.command)}</span>
            </div>
          </div>
        </div>
        <div class="step-actions">
          <button class="btn btn-primary btn-sm open-stage-btn" ${unlocked ? "" : "disabled"}>
            ${unlocked ? "🎯 Praticar (20)" : "🔒 Bloqueada"}
          </button>
          <button class="btn btn-ghost btn-sm study-btn" ${unlocked ? "" : "disabled"}>💬 Chat</button>
          <button class="btn btn-sm ${s.done ? "btn-done" : "btn-ghost"} quiz-btn" ${unlocked ? "" : "disabled"}>
            ${s.done ? "✓ Quiz" : "Quiz (4/5)"}
          </button>
        </div>
      `;

      row.querySelector(".cmd-chip").addEventListener("click", (e) => {
        e.stopPropagation();
        copyCommand(s.command);
      });
      row.querySelector(".step-check").addEventListener("click", (e) => {
        e.stopPropagation();
        if (!unlocked) {
          showToast("🔒 Passe no Quiz (4/5) da etapa anterior ou ative o Modo Livre.");
          return;
        }
        if (s.done) handleUncheckStep(s);
        else openStageView(s);
      });
      row.querySelector(".open-stage-btn").addEventListener("click", (e) => {
        e.stopPropagation();
        if (unlocked) openStageView(s);
      });
      row.querySelector(".quiz-btn").addEventListener("click", (e) => {
        e.stopPropagation();
        if (unlocked) openQuizModal(s, true);
      });
      row.querySelector(".study-btn").addEventListener("click", (e) => {
        e.stopPropagation();
        if (unlocked) launchLessonInChat(s);
      });
      row.addEventListener("click", () => {
        if (unlocked) openStageView(s);
        else showToast("🔒 Conclua o Quiz (4/5) da etapa anterior para desbloquear.");
      });
      listEl.appendChild(row);
    });

    container.appendChild(card);
  });
}

document.getElementById("free-mode-toggle").addEventListener("change", async (e) => {
  const res = await fetch("/api/curriculum/free-mode", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ enabled: e.target.checked }),
  });
  state.curriculum = await res.json();
  renderCurriculum();
  showToast(e.target.checked ? "🔓 Modo Livre ativado: todas as etapas abertas!" : "🔒 Modo Sequencial Duolingo reativado.");
});

async function handleUncheckStep(step) {
  const res = await fetch(`/api/curriculum/${step.id}/toggle`, { method: "POST" });
  state.curriculum = await res.json();
  renderCurriculum();
  showToast(`Etapa reaberta: ${step.title}`);
}

// ================= DEDICATED INTERACTIVE STAGE VIEW (20 QUESTIONS) =================
async function openStageView(step, mode = "mixed") {
  state.stage = {
    step,
    mode,
    data: null,
    idx: 0,
    correctCount: 0,
    sessionXp: 0,
    answered: false,
    wasCorrect: false,
    builderPicked: [],
    matchLeftSel: null,
    matchPairsDone: {},
    finished: false,
  };
  switchView("stage");

  document.querySelectorAll("#stage-mode-tabs .filter-chip").forEach((b) => {
    b.classList.toggle("active", b.dataset.mode === mode);
  });

  document.getElementById("stage-title").textContent = step.title;
  document.getElementById("stage-arena").innerHTML = `<div class="quiz-loading"><div class="quiz-spinner"></div><div>Montando atividades interativas da etapa...</div></div>`;

  try {
    const res = await fetch(`/api/stage/${step.id}?mode=${encodeURIComponent(mode)}`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Falha ao carregar lição");
    state.stage.data = data;

    document.getElementById("stage-eyebrow").textContent = `Lição Interativa • ${data.total_exercises} Questões • Nível Adaptativo ${data.adaptive_tier}`;
    document.getElementById("stage-concept").textContent = data.concept_pt || "";
    document.getElementById("stage-pattern").textContent = data.pattern || step.command;

    renderStageStudyCards(data.study_cards || []);
    renderStageExercise();
  } catch (err) {
    document.getElementById("stage-arena").innerHTML = `<div class="quiz-banner fail">⚠️ ${escapeHtml(err.message)}</div>`;
  }
}

document.querySelectorAll("#stage-mode-tabs .filter-chip").forEach((btn) => {
  btn.addEventListener("click", () => {
    if (state.stage.step) openStageView(state.stage.step, btn.dataset.mode);
  });
});

document.getElementById("stage-chat-btn").addEventListener("click", () => {
  if (state.stage.step) launchLessonInChat(state.stage.step);
});

document.getElementById("stage-quiz-btn").addEventListener("click", () => {
  if (state.stage.step) openQuizModal(state.stage.step, true);
});

function renderStageStudyCards(cards) {
  const grid = document.getElementById("stage-study-cards");
  grid.innerHTML = cards
    .map((c, i) => {
      const fKey = `sc_${c.id}`;
      const isFlipped = !!state.flippedItems[fKey];
      const textHtml = buildBilingualHtml(c.text, c.text_pt || c.text, fKey, true);
      return `
      <div class="study-mini-card">
        ${c.image_url ? `<img src="${c.image_url}" alt="${escapeHtml(c.scene_pt)}" loading="lazy" />` : ""}
        <div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">
          <div class="mono accent-text">${escapeHtml(c.chunk)}</div>
          ${c.text_pt ? `<button type="button" class="flip-btn ${isFlipped ? "active" : ""}" data-flip="${fKey}">${state.langMode === "pt" ? "🔄 EN" : "🔄 PT"}</button>` : ""}
        </div>
        <div style="font-size:13px">${textHtml}</div>
        <div class="muted-label">${escapeHtml(c.tip_pt)}</div>
        <button class="btn btn-ghost btn-sm mine-study-btn" data-idx="${i}">⛏️ Salvar no SRS (+10 XP)</button>
      </div>`;
    })
    .join("");
  grid.querySelectorAll("[data-flip]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const k = btn.dataset.flip;
      state.flippedItems[k] = !state.flippedItems[k];
      renderStageStudyCards(cards);
    });
  });
  grid.querySelectorAll(".mine-study-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const c = cards[Number(btn.dataset.idx)];
      if (c) mineConceptToSrs(c.chunk, `${c.text} — ${c.tip_pt}`, "Etapa", state.stage.step?.id || "Cyber");
    });
  });
}

function getLangModeLabel(mode) {
  if (mode === "both") return "🇧🇷🇺🇸 Bilíngue (EN + PT)";
  if (mode === "pt") return "🇧🇷 Português (+ 🔄 EN)";
  return "🌐 EN + 🔄 Virar PT";
}

function syncLangToggleButtons() {
  const lbl = getLangModeLabel(state.langMode);
  document.querySelectorAll(".lang-mode-btn").forEach((b) => {
    b.textContent = lbl;
  });
}

function cycleLangMode() {
  const order = ["flip", "both", "pt"];
  const idx = order.indexOf(state.langMode);
  state.langMode = order[(idx + 1) % order.length];
  localStorage.setItem(LANG_MODE_KEY, state.langMode);
  syncLangToggleButtons();
  if (state.view === "stage" && state.stage.data) {
    renderStageStudyCards(state.stage.data.study_cards || []);
    renderStageExercise();
  } else if (state.view === "placement" && state.placement.data) {
    renderPlacement();
  }
}

function buildBilingualHtml(enText, ptText, flipKey, clickable = true) {
  const enHtml = clickable ? renderClickableTerms(enText, enText) : escapeHtml(enText);
  const ptHtml = escapeHtml(ptText || enText);
  const flipped = !!state.flippedItems[flipKey];
  if (state.langMode === "both") {
    return `<div class="ex-opt-texts"><span>${enHtml}</span>${ptText && ptText !== enText ? `<span class="bilingual-sub">🇧🇷 ${ptHtml}</span>` : ""}</div>`;
  }
  if (state.langMode === "pt") {
    return `<div class="ex-opt-texts"><span>${ptHtml}</span>${flipped ? `<span class="bilingual-sub">🇺🇸 ${enHtml}</span>` : ""}</div>`;
  }
  return `<div class="ex-opt-texts"><span>${enHtml}</span>${flipped && ptText ? `<span class="bilingual-sub">🇧🇷 ${ptHtml}</span>` : ""}</div>`;
}

function renderStageExercise() {
  const st = state.stage;
  const data = st.data;
  if (!data) return;
  const total = data.exercises.length;
  const pct = st.finished ? 100 : Math.round((st.idx / Math.max(1, total)) * 100);
  document.getElementById("stage-progress-bar").style.width = `${pct}%`;
  document.getElementById("stage-progress-label").textContent = st.finished
    ? `Sessão concluída (${total}/${total})`
    : `Questão ${st.idx + 1} / ${total}`;
  document.getElementById("stage-score-label").textContent = `Acertos: ${st.correctCount} • +${st.sessionXp} XP`;

  const arena = document.getElementById("stage-arena");
  if (st.finished) {
    const acc = Math.round((st.correctCount / Math.max(1, total)) * 100);
    arena.innerHTML = `
      <div style="text-align:center; padding: 14px 6px;">
        <div style="font-size:40px; margin-bottom:8px;">🏆</div>
        <h2>Etapa Praticada com Sucesso!</h2>
        <p class="page-desc" style="margin:8px auto 16px;">
          Você acertou <b>${st.correctCount}/${total} (${acc}%)</b> e acumulou <b>+${st.sessionXp} XP</b> nesta sessão.
          Agora valide seu domínio no <b>Quiz (4/5)</b> para concluir a etapa e desbloquear a próxima!
        </p>
        <div style="display:flex; gap:10px; justify-content:center; flex-wrap:wrap;">
          <button class="btn btn-primary" onclick="openQuizModal(state.stage.step, true)">✅ Fazer Quiz de Validação (4/5)</button>
          <button class="btn btn-ghost" onclick="openStageView(state.stage.step, state.stage.mode)">🔄 Praticar Novamente</button>
          <button class="btn btn-ghost" onclick="switchView('track')">← Voltar à Trilha</button>
        </div>
      </div>`;
    return;
  }

  const ex = data.exercises[st.idx];
  let bodyHtml = `
    <div class="ex-head">
      <span class="pill pill-accent">${escapeHtml(ex.modality)}</span>
      <span class="mono muted-label">${escapeHtml(ex.chunk || "")}</span>
    </div>
    <div class="ex-prompt">${escapeHtml(ex.prompt_pt)}</div>
  `;

  if (ex.image_url) {
    bodyHtml += `
      <div class="scene-artboard">
        <img src="${ex.image_url}" alt="${escapeHtml(ex.scene_pt || "")}" />
        <div class="scene-caption">${escapeHtml(ex.scene || "")} ${escapeHtml(ex.scene_pt || "")}</div>
      </div>`;
  }

  if (ex.kind === "scenario_to_defense") {
    bodyHtml += `<div class="ex-options-grid single-col">`;
    ex.options.forEach((opt, oi) => {
      const pt = ex.options_pt?.[oi] || "";
      const fKey = `${ex.id}_opt_${oi}`;
      const isFlipped = !!state.flippedItems[fKey];
      bodyHtml += `
        <button class="ex-opt-btn" data-oi="${oi}" ${st.answered ? "disabled" : ""}>
          <div class="ex-opt-main">
            <span class="quiz-letter">${["A", "B", "C", "D"][oi]})</span>
            ${buildBilingualHtml(opt, pt, fKey, true)}
          </div>
          ${pt && state.langMode !== "both" ? `<span class="flip-btn ${isFlipped ? "active" : ""}" data-flip="${fKey}" role="button" tabindex="0">${state.langMode === "pt" ? "🔄 EN" : "🔄 PT"}</span>` : ""}
        </button>`;
    });
    bodyHtml += `</div>`;
  } else if (ex.kind === "cloze") {
    const fKey = `${ex.id}_cloze`;
    const isFlipped = !!state.flippedItems[fKey];
    bodyHtml += `<div class="cloze-flip-row"><div class="cloze-sentence" style="margin:0; flex:1;">${renderClickableTerms(ex.sentence_blank, ex.full_text)}</div>${ex.full_text_pt && state.langMode !== "both" ? `<button type="button" class="flip-btn ${isFlipped ? "active" : ""}" data-flip="${fKey}">🔄 Traduzir frase</button>` : ""}</div>`;
    if (ex.full_text_pt && (state.langMode === "both" || state.langMode === "pt" || isFlipped)) {
      bodyHtml += `<div class="bilingual-sub" style="margin-bottom:10px;">🇧🇷 ${escapeHtml(ex.full_text_pt)}</div>`;
    }
    bodyHtml += `<div class="ex-options-grid">`;
    ex.options.forEach((opt, oi) => {
      bodyHtml += `
        <button class="ex-opt-btn mono" data-oi="${oi}" ${st.answered ? "disabled" : ""}>
          <div class="ex-opt-main">
            <span class="quiz-letter">${["A", "B", "C", "D"][oi]})</span>
            <span>${escapeHtml(opt)}</span>
          </div>
        </button>`;
    });
    bodyHtml += `</div>`;
  } else if (ex.kind === "order_steps") {
    const fKey = `${ex.id}_order`;
    const isFlipped = !!state.flippedItems[fKey];
    if (ex.text_pt) {
      bodyHtml += `<div class="cloze-flip-row"><span class="muted-label">${state.langMode === "both" || state.langMode === "pt" || isFlipped ? `🇧🇷 ${escapeHtml(ex.text_pt)}` : "Dica: clique em 🔄 para ver o sentido em português"}</span>${state.langMode !== "both" ? `<button type="button" class="flip-btn ${isFlipped ? "active" : ""}" data-flip="${fKey}">🔄 PT</button>` : ""}</div>`;
    }
    bodyHtml += `
      <div class="builder-zone" id="stage-builder-zone">
        ${st.builderPicked.length ? st.builderPicked.map((p, i) => `<button class="token-chip" data-remove="${i}" ${st.answered ? "disabled" : ""}>${escapeHtml(p.tok)}</button>`).join("") : '<span class="muted-label">Toque nos blocos abaixo na ordem correta...</span>'}
      </div>
      <div class="builder-bank" id="stage-builder-bank">
        ${ex.bank_tokens
          .map((tok, bi) => {
            const used = st.builderPicked.some((p) => p.bi === bi);
            return `<button class="token-chip ${used ? "used" : ""}" data-bi="${bi}" ${st.answered ? "disabled" : ""}>${escapeHtml(tok)}</button>`;
          })
          .join("")}
      </div>
      ${!st.answered ? `<div style="display:flex; gap:8px;"><button id="stage-check-builder" class="btn btn-primary btn-sm" ${st.builderPicked.length < ex.target_tokens.length ? "disabled" : ""}>Verificar Ordem ✓</button><button id="stage-clear-builder" class="btn btn-ghost btn-sm">Limpar</button></div>` : ""}
    `;
  } else if (ex.kind === "match_concept") {
    bodyHtml += `<div class="match-grid"><div class="match-col">`;
    ex.left.forEach((l) => {
      const matched = !!st.matchPairsDone[l.pair_id];
      const sel = st.matchLeftSel === l.pair_id;
      bodyHtml += `
        <button class="match-card ${matched ? "matched" : ""} ${sel ? "selected" : ""}" data-left="${escapeHtml(l.pair_id)}" ${matched || st.answered ? "disabled" : ""}>
          ${l.image_url ? `<img src="${l.image_url}" alt="" />` : `<span>${escapeHtml(l.scene)}</span>`}
          <span>${escapeHtml(l.scene_pt)}</span>
        </button>`;
    });
    bodyHtml += `</div><div class="match-col">`;
    ex.right.forEach((r) => {
      const matched = !!st.matchPairsDone[r.pair_id];
      bodyHtml += `
        <button class="match-card ${matched ? "matched" : ""}" data-right="${escapeHtml(r.pair_id)}" ${matched || st.answered ? "disabled" : ""}>
          <strong>${escapeHtml(r.chunk)}</strong>
        </button>`;
    });
    bodyHtml += `</div></div>`;
  }

  if (st.answered) {
    const mineText = ex.chunk || ex.options?.[ex.correct_index] || "Conceito";
    const mineBack = ex.tip_pt || ex.full_text || "";
    bodyHtml += `
      <div class="ex-feedback ${st.wasCorrect ? "ok" : "err"}">
        <strong>${st.wasCorrect ? "✅ Excelente! +5 XP" : "❌ Quase! Veja a explicação:"}</strong>
        ${ex.tip_pt ? `<div>${escapeHtml(ex.tip_pt)}</div>` : ""}
        ${ex.kind === "order_steps" ? `<div class="mono" style="font-size:12.5px; color:var(--green)">Ordem correta: ${escapeHtml(ex.target_tokens.join(" "))}</div>` : ""}
      </div>
      <div class="ex-footer">
        <button id="stage-mine-ex-btn" class="btn btn-ghost btn-sm">⛏️ Salvar no SRS (+10 XP)</button>
        <button id="stage-next-btn" class="btn btn-primary">${st.idx + 1 >= total ? "Finalizar Sessão (+50 XP) →" : "Próxima Questão →"}</button>
      </div>`;
  }

  arena.innerHTML = bodyHtml;

  arena.querySelectorAll("[data-flip]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const k = btn.dataset.flip;
      state.flippedItems[k] = !state.flippedItems[k];
      renderStageExercise();
    });
  });

  // Bind events
  if (ex.kind === "scenario_to_defense" || ex.kind === "cloze") {
    arena.querySelectorAll(".ex-opt-btn").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        if (e.target.closest(".click-term") || e.target.closest("[data-flip]")) return;
        const oi = Number(btn.dataset.oi);
        const ok = oi === ex.correct_index;
        handleStageAnswer(ok);
        arena.querySelectorAll(".ex-opt-btn").forEach((b) => {
          const idx = Number(b.dataset.oi);
          if (idx === ex.correct_index) b.classList.add("correct");
          else if (idx === oi && !ok) b.classList.add("wrong");
        });
      });
    });
  } else if (ex.kind === "order_steps") {
    arena.querySelectorAll("[data-bi]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const bi = Number(btn.dataset.bi);
        st.builderPicked.push({ bi, tok: ex.bank_tokens[bi] });
        renderStageExercise();
      });
    });
    arena.querySelectorAll("[data-remove]").forEach((btn) => {
      btn.addEventListener("click", () => {
        st.builderPicked.splice(Number(btn.dataset.remove), 1);
        renderStageExercise();
      });
    });
    document.getElementById("stage-clear-builder")?.addEventListener("click", () => {
      st.builderPicked = [];
      renderStageExercise();
    });
    document.getElementById("stage-check-builder")?.addEventListener("click", () => {
      const built = st.builderPicked.map((p) => p.tok).join(" ").toLowerCase();
      const target = ex.target_tokens.join(" ").toLowerCase();
      handleStageAnswer(built === target);
    });
  } else if (ex.kind === "match_concept") {
    arena.querySelectorAll("[data-left]").forEach((btn) => {
      btn.addEventListener("click", () => {
        st.matchLeftSel = btn.dataset.left;
        renderStageExercise();
      });
    });
    arena.querySelectorAll("[data-right]").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (!st.matchLeftSel) {
          showToast("Selecione primeiro um cenário na coluna da esquerda.");
          return;
        }
        const rightId = btn.dataset.right;
        if (rightId === st.matchLeftSel) {
          st.matchPairsDone[rightId] = true;
          st.matchLeftSel = null;
          if (Object.keys(st.matchPairsDone).length >= ex.left.length) {
            handleStageAnswer(true);
          } else {
            renderStageExercise();
          }
        } else {
          btn.classList.add("wrong-flash");
          setTimeout(() => btn.classList.remove("wrong-flash"), 450);
          showToast("Par incorreto — tente outra conexão!");
        }
      });
    });
  }

  document.getElementById("stage-mine-ex-btn")?.addEventListener("click", () => {
    const front = ex.chunk || ex.options?.[ex.correct_index] || "Conceito Cyber";
    const back = ex.tip_pt || ex.full_text || "";
    mineConceptToSrs(front, back, "Lição", st.step?.id || "Cyber");
  });

  document.getElementById("stage-next-btn")?.addEventListener("click", async () => {
    if (st.idx + 1 >= total) {
      st.finished = true;
      const acc = Math.round((st.correctCount / Math.max(1, total)) * 100);
      try {
        const res = await fetch(`/api/curriculum/${st.step.id}/lesson/complete`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ accuracy_pct: acc }),
        });
        const updated = await res.json();
        state.curriculum = updated;
        st.sessionXp += updated.awarded_xp || 0;
        renderCurriculum();
        showToast(`🎉 Lição concluída! +${updated.awarded_xp || 50} XP`);
      } catch {}
      renderStageExercise();
    } else {
      st.idx += 1;
      st.answered = false;
      st.wasCorrect = false;
      st.builderPicked = [];
      st.matchLeftSel = null;
      st.matchPairsDone = {};
      renderStageExercise();
    }
  });
}

async function handleStageAnswer(isCorrect) {
  const st = state.stage;
  if (st.answered) return;
  st.answered = true;
  st.wasCorrect = isCorrect;
  if (isCorrect) {
    st.correctCount += 1;
    st.sessionXp += 5;
  }
  renderStageExercise();
  try {
    const res = await fetch(`/api/curriculum/${st.step.id}/activity`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ correct: isCorrect }),
    });
    if (res.ok) {
      state.curriculum = await res.json();
      renderCurriculum();
    }
  } catch {}
}

// ================= PLACEMENT TEST VIEW (35 QUESTIONS + AUTOSAVE) =================
function savePlacementDraft() {
  try {
    localStorage.setItem(PLACEMENT_DRAFT_KEY, JSON.stringify({ idx: state.placement.idx, answers: state.placement.answers }));
    const pill = document.getElementById("placement-autosave-pill");
    if (pill) pill.textContent = `💾 Rascunho salvo (${Object.keys(state.placement.answers).length})`;
  } catch {}
}

function loadPlacementDraft() {
  try {
    const raw = localStorage.getItem(PLACEMENT_DRAFT_KEY);
    if (!raw) return;
    const parsed = JSON.parse(raw);
    if (parsed && typeof parsed.answers === "object") {
      state.placement.answers = parsed.answers || {};
      state.placement.idx = Number(parsed.idx || 0);
    }
  } catch {}
}

async function loadPlacement() {
  const box = document.getElementById("placement-container");
  box.innerHTML = `<div class="card placement-card"><div class="quiz-loading"><div class="quiz-spinner"></div><div>Carregando diagnóstico de 35 questões...</div></div></div>`;
  const res = await fetch("/api/placement");
  state.placement.data = await res.json();
  loadPlacementDraft();
  renderPlacement();
}

function renderPlacement() {
  const pl = state.placement;
  const data = pl.data;
  const box = document.getElementById("placement-container");
  if (!data) return;

  // If already completed and not retaking, show result card
  if (data.previous_result?.completed && !pl.retaking) {
    const r = data.previous_result;
    const modBars = Object.entries(r.module_pcts || {})
      .map(
        ([k, v]) => `
        <div class="readiness-track-item">
          <div class="readiness-track-head"><span>${escapeHtml(k)}</span><strong class="mono">${v}%</strong></div>
          <div class="progress-track progress-sm"><div class="progress-fill" style="width:${v}%"></div></div>
        </div>`
      )
      .join("");
    const skBars = Object.entries(r.skill_pcts || {})
      .map(([k, v]) => `<span class="tag tag-accent">${escapeHtml(k)}: ${v}%</span>`)
      .join(" ");
    box.innerHTML = `
      <div class="card placement-card">
        <div class="eyebrow">Resultado do Diagnóstico • ${escapeHtml(r.date || "")}</div>
        <h2>Nível Diagnosticado: ${escapeHtml(r.placed_level)}</h2>
        <p class="page-desc" style="margin-bottom:14px;">${escapeHtml(r.roadmap_pt || "")}</p>
        <div style="display:flex; gap:8px; flex-wrap:wrap; margin-bottom:14px;">
          <span class="pill pill-accent">Acertos: ${r.score} / ${r.total} (${r.pct}%)</span>
          ${skBars}
        </div>
        <div class="placement-results-grid">${modBars}</div>
        <div style="display:flex; gap:10px; margin-top:16px; flex-wrap:wrap;">
          <button class="btn btn-primary" onclick="switchView('track')">Ir para Minha Trilha →</button>
          <button class="btn btn-ghost" id="pl-retake-btn">🔄 Refazer Nivelamento</button>
        </div>
      </div>`;
    document.getElementById("pl-retake-btn")?.addEventListener("click", () => {
      pl.retaking = true;
      pl.idx = 0;
      pl.answers = {};
      savePlacementDraft();
      renderPlacement();
    });
    return;
  }

  const qs = data.questions || [];
  const total = qs.length;
  if (pl.idx >= total) pl.idx = total - 1;
  if (pl.idx < 0) pl.idx = 0;
  const q = qs[pl.idx];
  const answeredCount = Object.keys(pl.answers).length;
  const pct = Math.round((answeredCount / Math.max(1, total)) * 100);

  let html = `
    <div class="stage-progress-wrap">
      <div class="progress-track"><div class="progress-fill" style="width:${pct}%"></div></div>
      <div class="stage-progress-meta mono">
        <span>Questão ${pl.idx + 1} / ${total} • Módulo: ${escapeHtml(q.level)}</span>
        <span>${answeredCount} / ${total} respondidas (${pct}%)</span>
      </div>
    </div>
    <div class="card placement-card">
      <div class="ex-head">
        <span class="pill pill-accent">${escapeHtml(q.skill)}</span>
        <span class="tag tag-neutral">${escapeHtml(q.level)}</span>
      </div>
      <div class="ex-prompt">${escapeHtml(q.prompt)}</div>
  `;

  if (q.image_url) {
    html += `
      <div class="scene-artboard">
        <img src="${q.image_url}" alt="${escapeHtml(q.scene_pt || "")}" />
        <div class="scene-caption">${escapeHtml(q.scene || "")} ${escapeHtml(q.scene_pt || "")}</div>
      </div>`;
  }

  const curAns = pl.answers[q.id];
  if (q.kind === "scenario_to_defense" || q.kind === "cloze") {
    if (q.kind === "cloze") {
      const fKey = `pl_${q.id}_cloze`;
      const isFlipped = !!state.flippedItems[fKey];
      html += `<div class="cloze-flip-row"><div class="cloze-sentence" style="margin:0; flex:1;">${escapeHtml(q.sentence_blank)}</div>${q.full_text_pt && state.langMode !== "both" ? `<button type="button" class="flip-btn ${isFlipped ? "active" : ""}" data-pl-flip="${fKey}">🔄 Traduzir frase</button>` : ""}</div>`;
      if (q.full_text_pt && (state.langMode === "both" || state.langMode === "pt" || isFlipped)) {
        html += `<div class="bilingual-sub" style="margin-bottom:10px;">🇧🇷 ${escapeHtml(q.full_text_pt)}</div>`;
      }
    }
    html += `<div class="ex-options-grid ${q.kind === "scenario_to_defense" ? "single-col" : ""}">`;
    q.options.forEach((opt, oi) => {
      const sel = curAns === oi;
      const pt = q.options_pt?.[oi] || "";
      const fKey = `pl_${q.id}_opt_${oi}`;
      const isFlipped = !!state.flippedItems[fKey];
      const innerHtml = q.kind === "scenario_to_defense" ? buildBilingualHtml(opt, pt, fKey, false) : `<span>${escapeHtml(opt)}</span>`;
      html += `
        <button class="ex-opt-btn ${sel ? "selected" : ""}" data-pl-opt="${oi}">
          <div class="ex-opt-main">
            <span class="quiz-letter">${["A", "B", "C", "D"][oi]})</span>
            ${innerHtml}
          </div>
          ${q.kind === "scenario_to_defense" && pt && state.langMode !== "both" ? `<span class="flip-btn ${isFlipped ? "active" : ""}" data-pl-flip="${fKey}" role="button" tabindex="0">${state.langMode === "pt" ? "🔄 EN" : "🔄 PT"}</span>` : ""}
        </button>`;
    });
    html += `</div>`;
  } else if (q.kind === "order_steps") {
    const fKey = `pl_${q.id}_order`;
    const isFlipped = !!state.flippedItems[fKey];
    if (q.text_pt) {
      html += `<div class="cloze-flip-row"><span class="muted-label">${state.langMode === "both" || state.langMode === "pt" || isFlipped ? `🇧🇷 ${escapeHtml(q.text_pt)}` : "Dica: clique em 🔄 para ver o sentido em português"}</span>${state.langMode !== "both" ? `<button type="button" class="flip-btn ${isFlipped ? "active" : ""}" data-pl-flip="${fKey}">🔄 PT</button>` : ""}</div>`;
    }
    const picked = Array.isArray(curAns) ? curAns : [];
    const usedCounts = {};
    picked.forEach((t) => (usedCounts[t] = (usedCounts[t] || 0) + 1));
    html += `
      <div class="builder-zone">
        ${picked.length ? picked.map((t, i) => `<button class="token-chip" data-pl-rem="${i}">${escapeHtml(t)}</button>`).join("") : '<span class="muted-label">Toque nos blocos abaixo na ordem correta...</span>'}
      </div>
      <div class="builder-bank">
        ${q.bank_tokens
          .map((tok, bi) => {
            const leftToUse = usedCounts[tok] || 0;
            const isUsed = leftToUse > 0;
            if (isUsed) usedCounts[tok] -= 1;
            return `<button class="token-chip ${isUsed ? "used" : ""}" data-pl-tok="${escapeHtml(tok)}">${escapeHtml(tok)}</button>`;
          })
          .join("")}
      </div>
      <button class="btn btn-ghost btn-sm" id="pl-clear-order">Limpar blocos</button>
    `;
  } else if (q.kind === "match_concept") {
    const pairs = curAns && typeof curAns === "object" ? curAns : {};
    const matchedRight = new Set(Object.values(pairs));
    html += `<div class="match-grid"><div class="match-col">`;
    q.left.forEach((l) => {
      const done = !!pairs[l.pair_id];
      const sel = pl.matchLeftSel === l.pair_id;
      html += `
        <button class="match-card ${done ? "matched" : ""} ${sel ? "selected" : ""}" data-pl-left="${escapeHtml(l.pair_id)}">
          ${l.image_url ? `<img src="${l.image_url}" alt="" />` : `<span>${escapeHtml(l.scene)}</span>`}
          <span>${escapeHtml(l.scene_pt)}</span>
        </button>`;
    });
    html += `</div><div class="match-col">`;
    q.right.forEach((r) => {
      const done = matchedRight.has(r.pair_id);
      html += `
        <button class="match-card ${done ? "matched" : ""}" data-pl-right="${escapeHtml(r.pair_id)}">
          <strong>${escapeHtml(r.chunk)}</strong>
        </button>`;
    });
    html += `</div></div><button class="btn btn-ghost btn-sm" id="pl-clear-match">Refazer conexões</button>`;
  }

  html += `
      <div class="placement-nav-bar">
        <button class="btn btn-ghost btn-sm" id="pl-prev" ${pl.idx === 0 ? "disabled" : ""}>← Anterior</button>
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
          ${pl.idx < total - 1 ? `<button class="btn btn-ghost btn-sm" id="pl-next">Próxima →</button>` : ""}
          <button class="btn btn-primary" id="pl-submit" ${pl.submitting ? "disabled" : ""}>
            ${pl.submitting ? "Avaliando..." : `Finalizar Diagnóstico (${answeredCount}/${total}) →`}
          </button>
        </div>
      </div>
    </div>`;

  box.innerHTML = html;

  box.querySelectorAll("[data-pl-flip]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const k = btn.dataset.plFlip;
      state.flippedItems[k] = !state.flippedItems[k];
      renderPlacement();
    });
  });

  box.querySelectorAll("[data-pl-opt]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      if (e.target.closest("[data-pl-flip]")) return;
      pl.answers[q.id] = Number(btn.dataset.plOpt);
      savePlacementDraft();
      renderPlacement();
    });
  });

  box.querySelectorAll("[data-pl-tok]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const arr = Array.isArray(pl.answers[q.id]) ? [...pl.answers[q.id]] : [];
      arr.push(btn.dataset.plTok);
      pl.answers[q.id] = arr;
      savePlacementDraft();
      renderPlacement();
    });
  });

  box.querySelectorAll("[data-pl-rem]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const arr = Array.isArray(pl.answers[q.id]) ? [...pl.answers[q.id]] : [];
      arr.splice(Number(btn.dataset.plRem), 1);
      if (arr.length) pl.answers[q.id] = arr;
      else delete pl.answers[q.id];
      savePlacementDraft();
      renderPlacement();
    });
  });

  document.getElementById("pl-clear-order")?.addEventListener("click", () => {
    delete pl.answers[q.id];
    savePlacementDraft();
    renderPlacement();
  });

  box.querySelectorAll("[data-pl-left]").forEach((btn) => {
    btn.addEventListener("click", () => {
      pl.matchLeftSel = btn.dataset.plLeft;
      renderPlacement();
    });
  });

  box.querySelectorAll("[data-pl-right]").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (!pl.matchLeftSel) {
        showToast("Escolha primeiro um cenário na coluna esquerda.");
        return;
      }
      const pairs = pl.answers[q.id] && typeof pl.answers[q.id] === "object" ? { ...pl.answers[q.id] } : {};
      pairs[pl.matchLeftSel] = btn.dataset.plRight;
      pl.answers[q.id] = pairs;
      pl.matchLeftSel = null;
      savePlacementDraft();
      renderPlacement();
    });
  });

  document.getElementById("pl-clear-match")?.addEventListener("click", () => {
    delete pl.answers[q.id];
    pl.matchLeftSel = null;
    savePlacementDraft();
    renderPlacement();
  });

  document.getElementById("pl-prev")?.addEventListener("click", () => {
    pl.idx = Math.max(0, pl.idx - 1);
    pl.matchLeftSel = null;
    savePlacementDraft();
    renderPlacement();
  });

  document.getElementById("pl-next")?.addEventListener("click", () => {
    pl.idx = Math.min(total - 1, pl.idx + 1);
    pl.matchLeftSel = null;
    savePlacementDraft();
    renderPlacement();
  });

  document.getElementById("pl-submit")?.addEventListener("click", async () => {
    pl.submitting = true;
    renderPlacement();
    try {
      const res = await fetch("/api/placement/submit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ answers: pl.answers, model: getSelectedModel() }),
      });
      const out = await res.json();
      localStorage.removeItem(PLACEMENT_DRAFT_KEY);
      state.curriculum = out.curriculum;
      pl.data.previous_result = out.placement;
      pl.retaking = false;
      pl.submitting = false;
      renderCurriculum();
      updateNavGate();
      renderPlacement();
      showToast(`🎯 Diagnóstico concluído! Nível: ${out.placement.placed_level} (0 XP grátis — pronto para estudar!)`);
    } catch (err) {
      pl.submitting = false;
      showToast(`⚠️ Erro ao enviar diagnóstico: ${err.message}`);
      renderPlacement();
    }
  });
}

// ================= SRS SM-2 VIEW =================
async function loadSrsQueue() {
  const res = await fetch("/api/srs/queue");
  state.srs.data = await res.json();
  state.srs.revealed = false;
  renderSrs();
}

function renderSrs() {
  const s = state.srs.data;
  if (!s) return;
  document.getElementById("srs-due-kpi").textContent = s.due_count;
  document.getElementById("srs-mastered-kpi").textContent = s.mastered_count;
  document.getElementById("srs-mined-kpi").textContent = s.mined_count;
  document.getElementById("srs-reviews-kpi").textContent = s.total_reviews;
  document.getElementById("nav-srs-badge").textContent = s.due_count;

  const stage = document.getElementById("srs-stage-card");
  if (!s.queue || !s.queue.length) {
    stage.innerHTML = `
      <div style="font-size:38px;">🎉</div>
      <h2>Fila SRS em Dia!</h2>
      <p class="page-desc">Você revisou todos os cartões pendentes de hoje. Minere novos termos clicando em qualquer conceito das lições ou adicione abaixo!</p>
      <button class="btn btn-primary" onclick="switchView('track')">Voltar à Trilha →</button>`;
    return;
  }

  const card = s.queue[0];
  stage.innerHTML = `
    <div style="display:flex; gap:8px; flex-wrap:wrap; justify-content:center;">
      <span class="tag tag-accent">${escapeHtml(card.category || "Cyber")}</span>
      <span class="tag tag-neutral">${escapeHtml(card.tag || "Conceito")}</span>
      ${card.mined ? '<span class="tag tag-green">⛏️ Minerado por você</span>' : ""}
      <span class="mono muted-label">Restantes: ${s.queue.length}</span>
    </div>
    <div class="srs-front">${escapeHtml(card.front)}</div>
    ${
      state.srs.revealed
        ? `<div class="srs-back">${escapeHtml(card.back)}</div>
           <div class="srs-rating-row">
             <button class="btn btn-ghost btn-sm" data-rate="again">🔁 Errei (hoje)</button>
             <button class="btn btn-ghost btn-sm" data-rate="hard">😓 Difícil (1d)</button>
             <button class="btn btn-primary btn-sm" data-rate="good">✅ Bom (+5 XP)</button>
             <button class="btn btn-done btn-sm" data-rate="easy">⚡ Fácil (4d+)</button>
           </div>`
        : `<button id="srs-reveal-btn" class="btn btn-primary">Mostrar Resposta →</button>`
    }
  `;

  document.getElementById("srs-reveal-btn")?.addEventListener("click", () => {
    state.srs.revealed = true;
    renderSrs();
  });

  stage.querySelectorAll("[data-rate]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const rating = btn.dataset.rate;
      const res = await fetch("/api/srs/review", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ card_id: card.id, rating }),
      });
      const out = await res.json();
      state.srs.data = out.srs;
      state.srs.revealed = false;
      if (out.curriculum) {
        state.curriculum = out.curriculum;
        renderCurriculum();
      }
      renderSrs();
    });
  });
}

document.getElementById("srs-mine-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const frontEl = document.getElementById("srs-mine-front");
  const backEl = document.getElementById("srs-mine-back");
  const catEl = document.getElementById("srs-mine-cat");
  await mineConceptToSrs(frontEl.value, backEl.value, catEl.value, "Manual");
  frontEl.value = "";
  backEl.value = "";
});

// ================= VALIDATION QUIZ MODAL (5 QUESTIONS) =================
function closeQuizModal() {
  document.getElementById("quiz-modal").classList.add("hidden");
  state.quiz.loading = false;
}

window.openQuizModal = async function (step, useAi = true) {
  state.quiz = { step, data: null, answers: {}, graded: false, loading: true };
  const modal = document.getElementById("quiz-modal");
  modal.classList.remove("hidden");

  document.getElementById("quiz-title").textContent = step.title;
  document.getElementById("quiz-source-pill").textContent = useAi ? "⚡ Gerando na RTX 4060..." : "📚 Banco Curado";
  document.getElementById("quiz-progress-text").textContent = "Preparando 5 perguntas...";
  const submitBtn = document.getElementById("quiz-submit-btn");
  submitBtn.disabled = true;
  submitBtn.textContent = "Corrigir e Validar Quiz →";

  const body = document.getElementById("quiz-body");
  body.innerHTML = `
    <div class="quiz-loading">
      <div class="quiz-spinner"></div>
      <div>${useAi ? "Consultando seus PDFs (RAG) e gerando 5 perguntas inéditas na RTX 4060..." : "Carregando 5 perguntas curadas..."}</div>
    </div>`;

  try {
    const res = await fetch(`/api/curriculum/${step.id}/quiz`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ model: getSelectedModel(), use_ai: useAi }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Falha ao gerar quiz");
    state.quiz.data = data;
    state.quiz.loading = false;
    document.getElementById("quiz-source-pill").textContent =
      data.source === "ai" ? `⚡ IA (${data.model})` : "📚 Banco Curado";
    renderQuizQuestions();
    refreshStatus(false);
  } catch (err) {
    state.quiz.loading = false;
    body.innerHTML = `<div class="quiz-banner fail">Erro ao gerar quiz: ${escapeHtml(err.message)}</div>`;
  }
};

function renderQuizQuestions(resultBannerHtml = "") {
  const qData = state.quiz.data;
  if (!qData) return;
  const body = document.getElementById("quiz-body");
  const letters = ["A", "B", "C", "D"];

  let html = resultBannerHtml;
  qData.questions.forEach((q, qi) => {
    const picked = state.quiz.answers[qi];
    html += `<div class="quiz-q-card"><div class="quiz-q-title">${qi + 1}. ${escapeHtml(q.question)}</div><div class="quiz-options">`;
    q.options.forEach((opt, oi) => {
      let cls = "quiz-opt";
      if (state.quiz.graded) {
        if (oi === q.correct_index) cls += " correct";
        else if (picked === oi && oi !== q.correct_index) cls += " wrong";
      } else if (picked === oi) {
        cls += " selected";
      }
      html += `
        <button class="${cls}" ${state.quiz.graded ? "disabled" : ""} onclick="selectQuizOption(${qi}, ${oi})">
          <span class="quiz-letter">${letters[oi]})</span>
          <span>${escapeHtml(opt)}</span>
        </button>`;
    });
    html += `</div>`;
    if (state.quiz.graded) {
      html += `<div class="quiz-exp"><b>Explicação:</b> ${escapeHtml(q.explanation)}</div>`;
    }
    html += `</div>`;
  });

  body.innerHTML = html;

  const answeredCount = Object.keys(state.quiz.answers).length;
  const total = qData.questions.length;
  document.getElementById("quiz-progress-text").textContent = state.quiz.graded
    ? "Quiz corrigido — revise as explicações acima"
    : `${answeredCount} / ${total} respondidas`;

  const submitBtn = document.getElementById("quiz-submit-btn");
  if (state.quiz.graded) {
    submitBtn.disabled = false;
    submitBtn.textContent = "Fechar Modal";
  } else {
    submitBtn.disabled = answeredCount < total;
    submitBtn.textContent = `Corrigir e Validar (${answeredCount}/${total}) →`;
  }
}

window.selectQuizOption = function (qIdx, optIdx) {
  if (state.quiz.graded) return;
  state.quiz.answers[qIdx] = optIdx;
  renderQuizQuestions();
};

async function submitQuizValidation() {
  if (state.quiz.graded) {
    closeQuizModal();
    return;
  }
  const qData = state.quiz.data;
  const step = state.quiz.step;
  if (!qData || !step) return;

  let score = 0;
  qData.questions.forEach((q, qi) => {
    if (state.quiz.answers[qi] === q.correct_index) score++;
  });
  const total = qData.questions.length;
  const passScore = qData.pass_score || 4;
  const passed = score >= passScore;
  state.quiz.graded = true;

  const prevBadges = state.curriculum ? state.curriculum.unlocked_badge_count : 0;
  const res = await fetch(`/api/curriculum/${step.id}/complete`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ score, total }),
  });
  const updated = await res.json();
  state.curriculum = updated;
  renderCurriculum();

  const banner = passed
    ? `<div class="quiz-banner pass">
         <span>🎉 Aprovado! Você acertou <b>${score}/${total}</b> — Etapa validada, próxima etapa desbloqueada e <b>+${step.xp} XP</b> creditados!</span>
       </div>`
    : `<div class="quiz-banner fail">
         <span>Quase lá! Você acertou <b>${score}/${total}</b> (precisa de ${passScore}/${total} para validar). Revise as explicações abaixo ou estude no Chat e tente de novo!</span>
         <button class="btn btn-ghost btn-sm" onclick="openQuizModal(state.quiz.step, true)">🔄 Tentar novamente</button>
       </div>`;

  renderQuizQuestions(banner);
  document.getElementById("quiz-body").scrollTop = 0;

  if (passed) {
    if (updated.unlocked_badge_count > prevBadges) {
      showToast(`🏆 Conquista desbloqueada! Quiz ${score}/${total} (+${step.xp} XP) • Patente: ${updated.rank.title}`);
    } else {
      showToast(`🎉 Etapa validada no Quiz (${score}/${total})! +${step.xp} XP`);
    }
  }
}

document.getElementById("quiz-close-btn").addEventListener("click", closeQuizModal);
document.getElementById("quiz-modal").addEventListener("click", (e) => {
  if (e.target.id === "quiz-modal") closeQuizModal();
});
document.getElementById("quiz-submit-btn").addEventListener("click", submitQuizValidation);
document.getElementById("quiz-regen-ai").addEventListener("click", () => {
  if (state.quiz.step) openQuizModal(state.quiz.step, true);
});
document.getElementById("quiz-fast-btn").addEventListener("click", () => {
  if (state.quiz.step) openQuizModal(state.quiz.step, false);
});
document.getElementById("quiz-study-btn").addEventListener("click", () => {
  const s = state.quiz.step;
  closeQuizModal();
  if (s) launchLessonInChat(s);
});

function launchLessonInChat(step) {
  const modeSel = document.getElementById("mode-select");
  if (step.team === "blueteam") modeSel.value = "Blue Team (Defesa)";
  else if (step.team === "redteam") modeSel.value = "Red Team (Pentest)";
  else if (step.team === "linux") modeSel.value = "Linux do Zero (Terminal)";
  else modeSel.value = "Purple Team (Geral)";
  switchView("chat");
  sendChatMessage(step.chat_prompt);
}

document.querySelectorAll("#view-track .filter-chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    document.querySelectorAll("#view-track .filter-chip").forEach((c) => c.classList.remove("active"));
    chip.classList.add("active");
    state.filter = chip.dataset.filter;
    renderCurriculum();
  });
});

// ================= CHAT + SSE STREAMING =================
function appendMessageEl(role, contentHtml) {
  document.getElementById("chat-empty")?.classList.add("hidden");
  const container = document.getElementById("chat-messages");
  const row = document.createElement("div");
  row.className = `msg-row ${role}`;
  if (role === "assistant") {
    row.innerHTML = `
      <div class="msg-avatar">AI</div>
      <div class="msg-bubble">
        <div class="md-body">${contentHtml}</div>
        <div class="msg-footer hidden"></div>
      </div>`;
  } else {
    row.innerHTML = `<div class="msg-bubble">${escapeHtml(contentHtml)}</div>`;
  }
  container.appendChild(row);
  container.scrollTop = container.scrollHeight;
  return row;
}

async function sendChatMessage(promptText) {
  const text = (promptText || "").trim();
  if (!text || state.streaming) return;

  state.streaming = true;
  const sendBtn = document.getElementById("send-btn");
  sendBtn.disabled = true;
  sendBtn.textContent = "Gerando...";

  const historyPayload = state.messages.map((m) => ({ role: m.role, content: m.content }));
  state.messages.push({ role: "user", content: text });
  appendMessageEl("user", text);

  const assistantRow = appendMessageEl("assistant", '<span class="muted-label">Consultando RAG + carregando RTX 4060...</span>');
  const bodyEl = assistantRow.querySelector(".md-body");
  const footerEl = assistantRow.querySelector(".msg-footer");
  const container = document.getElementById("chat-messages");

  let fullText = "";
  let retrievedSources = [];
  let statsLine = "";

  try {
    const res = await fetch("/api/chat/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: text,
        history: historyPayload,
        model: getSelectedModel(),
        study_mode: document.getElementById("mode-select").value,
        beginner_mode: document.getElementById("beginner-toggle").checked,
        use_rag: document.getElementById("rag-toggle").checked,
        top_k: 4,
      }),
    });

    const reader = res.body.getReader();
    const decoder = new TextDecoder("utf-8");
    let buffer = "";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const parts = buffer.split("\n\n");
      buffer = parts.pop() || "";

      for (const part of parts) {
        const line = part.trim();
        if (!line.startsWith("data:")) continue;
        const evt = JSON.parse(line.slice(5).trim());

        if (evt.type === "sources") {
          retrievedSources = evt.sources || [];
        } else if (evt.type === "token") {
          fullText += evt.content;
          bodyEl.innerHTML = renderMarkdown(fullText);
          container.scrollTop = container.scrollHeight;
        } else if (evt.type === "done") {
          const bits = [];
          if (evt.tok_s) bits.push(`⚡ ${evt.tok_s} tok/s`);
          if (evt.elapsed_s) bits.push(`⏱ ${evt.elapsed_s}s`);
          if (retrievedSources.length) bits.push(`📚 ${retrievedSources.length} trechos RAG`);
          statsLine = bits.join(" • ");
        } else if (evt.type === "error") {
          fullText = `⚠️ **Erro ao consultar Ollama:** \`${evt.message}\`\n\nVerifique se o Ollama está aberto ou inicie pelo \`iniciar_chat.bat\`.`;
          bodyEl.innerHTML = renderMarkdown(fullText);
        }
      }
    }
  } catch (err) {
    fullText = `⚠️ **Erro de conexão:** \`${err.message}\``;
    bodyEl.innerHTML = renderMarkdown(fullText);
  }

  if (statsLine || retrievedSources.length) {
    let footerHtml = statsLine ? `<div class="msg-stats">${escapeHtml(statsLine)}</div>` : "";
    if (retrievedSources.length) {
      const items = retrievedSources
        .map((s) => {
          const cls = s.team === "blueteam" ? "tag-blue" : s.team === "redteam" ? "tag-red" : s.team === "linux" ? "tag-amber" : "tag-green";
          const lbl = s.team === "blueteam" ? "Blue Team" : s.team === "redteam" ? "Red Team" : s.team === "linux" ? "Linux" : "Guia";
          return `
            <div class="source-item">
              <div class="source-item-head">
                <span class="tag ${cls}">${lbl}</span>
                <code class="mono">${escapeHtml(s.source)}</code>
              </div>
              <div class="source-preview">${escapeHtml(s.preview)}</div>
            </div>`;
        })
        .join("");
      footerHtml += `
        <details class="sources-details">
          <summary>📎 Fontes oficiais consultadas (${retrievedSources.length} trechos)</summary>
          <div class="sources-list">${items}</div>
        </details>`;
    }
    footerEl.innerHTML = footerHtml;
    footerEl.classList.remove("hidden");
  }

  state.messages.push({ role: "assistant", content: fullText, sources: retrievedSources });
  state.streaming = false;
  sendBtn.disabled = false;
  sendBtn.textContent = "Enviar →";
  container.scrollTop = container.scrollHeight;
  refreshStatus(false);
}

const chatInput = document.getElementById("chat-input");
chatInput.addEventListener("input", () => {
  chatInput.style.height = "auto";
  chatInput.style.height = Math.min(chatInput.scrollHeight, 150) + "px";
});
chatInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    document.getElementById("chat-form").requestSubmit();
  }
});
document.getElementById("chat-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const val = chatInput.value;
  chatInput.value = "";
  chatInput.style.height = "auto";
  sendChatMessage(val);
});
document.querySelectorAll(".starter-card").forEach((card) => {
  card.addEventListener("click", () => {
    document.getElementById("mode-select").value = card.dataset.mode;
    sendChatMessage(card.dataset.prompt);
  });
});
document.getElementById("clear-chat-btn").addEventListener("click", () => {
  if (state.streaming) return;
  state.messages = [];
  const box = document.getElementById("chat-messages");
  box.querySelectorAll(".msg-row").forEach((r) => r.remove());
  document.getElementById("chat-empty")?.classList.remove("hidden");
});
document.getElementById("export-btn").addEventListener("click", () => {
  if (!state.messages.length) {
    showToast("Nenhuma mensagem na conversa para exportar ainda.");
    return;
  }
  const lines = [`# Sessão CyberMentor AI (${new Date().toLocaleString("pt-BR")})\n`];
  state.messages.forEach((m) => {
    lines.push(`## ${m.role === "user" ? "Você" : "CyberMentor AI"}\n\n${m.content}\n\n---\n`);
  });
  const blob = new Blob([lines.join("\n")], { type: "text/markdown;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `cybermentor_estudo_${new Date().toISOString().slice(0, 10)}.md`;
  a.click();
});

// ================= KNOWLEDGE BASE =================
async function loadKnowledge() {
  const res = await fetch("/api/knowledge");
  const data = await res.json();
  document.getElementById("kb-summary").textContent = `${data.total_files} documentos indexados • ${data.total_chunks} trechos disponíveis no ChromaDB`;
  document.getElementById("nav-kb-badge").textContent = data.total_files;

  const grid = document.getElementById("kb-grid");
  grid.innerHTML = data.files
    .map((f) => {
      const cls = f.team === "blueteam" ? "tag-blue" : f.team === "redteam" ? "tag-red" : f.team === "linux" ? "tag-amber" : "tag-green";
      const lbl = f.team === "blueteam" ? "Blue Team" : f.team === "redteam" ? "Red Team" : f.team === "linux" ? "Linux" : "Guia";
      return `
        <div class="card kb-doc">
          <div style="min-width:0">
            <div class="kb-doc-name">${escapeHtml(f.name)}</div>
            <div class="kb-doc-meta">
              <span class="tag ${cls}">${lbl}</span>
              <span class="mono muted-label">${f.ext.toUpperCase()} • ${f.size_mb > 0 ? f.size_mb + " MB" : "< 0.1 MB"}</span>
            </div>
          </div>
          <span class="mono muted-label">Indexado</span>
        </div>`;
    })
    .join("");
}

document.getElementById("upload-input").addEventListener("change", async (e) => {
  const files = e.target.files;
  if (!files || !files.length) return;
  const statusEl = document.getElementById("upload-status");
  statusEl.classList.remove("hidden");
  statusEl.textContent = `Enviando e indexando ${files.length} arquivo(s) no ChromaDB...`;

  const fd = new FormData();
  for (const f of files) fd.append("files", f);
  fd.append("category", document.getElementById("upload-category").value);

  try {
    const res = await fetch("/api/knowledge/upload", { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Falha no upload");
    statusEl.textContent = `✓ Adicionado(s): ${data.saved.join(", ")} • Base agora com ${data.total_files} docs (${data.total_chunks} trechos).`;
    showToast("Base RAG atualizada com sucesso!");
    loadKnowledge();
  } catch (err) {
    statusEl.textContent = `⚠️ Erro: ${err.message}`;
  } finally {
    e.target.value = "";
  }
});

document.getElementById("reindex-btn").addEventListener("click", async () => {
  const btn = document.getElementById("reindex-btn");
  btn.disabled = true;
  btn.textContent = "Reindexando...";
  try {
    const res = await fetch("/api/knowledge/reindex", { method: "POST" });
    const data = await res.json();
    showToast(`Reindexado: ${data.total_files} docs (${data.total_chunks} trechos)`);
    loadKnowledge();
  } finally {
    btn.disabled = false;
    btn.textContent = "↻ Reindexar Base";
  }
});

// ================= GLOSSARY =================
async function loadGlossary() {
  const res = await fetch("/api/glossary");
  state.glossary = await res.json();
  document.getElementById("nav-gl-badge").textContent = state.glossary.items.length;

  const catsEl = document.getElementById("glossary-cats");
  const cats = ["Todos", ...state.glossary.categories];
  catsEl.innerHTML = cats
    .map((c) => `<button class="filter-chip ${c === state.glossaryCat ? "active" : ""}" data-cat="${escapeHtml(c)}">${escapeHtml(c)}</button>`)
    .join("");
  catsEl.querySelectorAll(".filter-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.glossaryCat = btn.dataset.cat;
      catsEl.querySelectorAll(".filter-chip").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      renderGlossary();
    });
  });
  renderGlossary();
}

function renderGlossary() {
  if (!state.glossary) return;
  const q = (document.getElementById("glossary-search").value || "").toLowerCase().trim();
  const items = state.glossary.items.filter((item) => {
    const matchCat = state.glossaryCat === "Todos" || item.category === state.glossaryCat;
    const matchQ =
      !q ||
      item.term.toLowerCase().includes(q) ||
      item.definition.toLowerCase().includes(q) ||
      item.analogy.toLowerCase().includes(q);
    return matchCat && matchQ;
  });

  const grid = document.getElementById("glossary-grid");
  grid.innerHTML = items
    .map(
      (i, idx) => `
      <div class="card glossary-card">
        <div class="glossary-head">
          <span class="glossary-term">${escapeHtml(i.term)}</span>
          <span class="tag tag-neutral">${escapeHtml(i.category)}</span>
        </div>
        <div class="glossary-def">${escapeHtml(i.definition)}</div>
        <div class="glossary-analogy"><b>💡 Analogia:</b> ${escapeHtml(i.analogy)}</div>
        <div style="margin-top:8px;">
          <button class="btn btn-ghost btn-sm gl-mine-btn" data-gidx="${idx}">⛏️ Salvar no SRS</button>
        </div>
      </div>`
    )
    .join("");

  grid.querySelectorAll(".gl-mine-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const it = items[Number(btn.dataset.gidx)];
      if (it) mineConceptToSrs(it.term, `${it.definition} Analogia: ${it.analogy}`, it.category, "Glossário");
    });
  });
}

document.getElementById("glossary-search").addEventListener("input", renderGlossary);
document.getElementById("stage-lang-toggle")?.addEventListener("click", cycleLangMode);
document.getElementById("pl-lang-toggle")?.addEventListener("click", cycleLangMode);
syncLangToggleButtons();

// ================= BOOT =================
loadCurriculum(true);
refreshStatus(true);
setInterval(() => refreshStatus(false), 5000);
