/* CyberMentor AI — Linear Studio Frontend Controller */

const state = {
  view: "track",
  filter: "all",
  glossaryCat: "Todos",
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
};

// ================= UTILITIES =================
function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function renderMarkdown(raw) {
  let text = escapeHtml(raw || "");

  // Extract fenced code blocks first so inner markdown isn't touched
  const codeBlocks = [];
  text = text.replace(/```([\w-]*)\n([\s\S]*?)```/g, (_, lang, code) => {
    const idx = codeBlocks.length;
    codeBlocks.push(
      `<pre><button class="copy-code-btn" onclick="copyCodeBlock(this)">Copiar</button><code>${code.trim()}</code></pre>`
    );
    return `@@CODEBLOCK_${idx}@@`;
  });

  // Inline code
  text = text.replace(/`([^`\n]+)`/g, "<code>$1</code>");
  // Bold & italic
  text = text.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  text = text.replace(/\*([^*\n]+)\*/g, "<em>$1</em>");
  // Headings
  text = text.replace(/^### (.+)$/gm, "<h3>$1</h3>");
  text = text.replace(/^## (.+)$/gm, "<h2>$1</h2>");
  text = text.replace(/^# (.+)$/gm, "<h1>$1</h1>");

  // Lists & paragraphs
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
    if (!trimmed) {
      closeLists();
      continue;
    }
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

// ================= NAVIGATION =================
window.switchView = function (viewName) {
  state.view = viewName;
  document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
  document.getElementById(`view-${viewName}`).classList.add("active");
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.view === viewName);
  });
  if (viewName === "knowledge") loadKnowledge();
  if (viewName === "glossary" && !state.glossary) loadGlossary();
};

document.querySelectorAll(".nav-item").forEach((btn) => {
  btn.addEventListener("click", () => switchView(btn.dataset.view));
});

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
async function loadCurriculum() {
  const res = await fetch("/api/curriculum");
  state.curriculum = await res.json();
  renderCurriculum();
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

  // KPI cards
  document.getElementById("kpi-xp").textContent = `${c.xp} XP`;
  document.getElementById("kpi-xp-sub").textContent = `de ${c.max_xp} XP totais • Próx. nível: ${c.rank.next_xp} XP`;
  document.getElementById("kpi-pct").textContent = `${c.pct}%`;
  document.getElementById("kpi-steps-sub").textContent = `${c.done_steps} / ${c.total_steps} etapas concluídas`;
  document.getElementById("kpi-badges").textContent = `${c.unlocked_badge_count} / ${c.badges.length}`;
  document.getElementById("kpi-days").textContent = `${c.study_days} ${c.study_days === 1 ? "dia" : "dias"}`;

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
      const row = document.createElement("div");
      row.className = `step-row ${s.done ? "done" : ""}`;
      const scoreBadge =
        s.best_score != null
          ? `<span class="tag tag-green">✓ Quiz ${s.best_score}/5</span>`
          : "";
      row.innerHTML = `
        <div class="step-main">
          <button class="step-check ${s.done ? "checked" : ""}" title="${s.done ? "Desmarcar etapa" : "Fazer Quiz de validação para concluir"}">${s.done ? "✓" : ""}</button>
          <div style="min-width:0;flex:1">
            <div class="step-title">${escapeHtml(s.title)}</div>
            <div class="step-summary">${escapeHtml(s.summary)}</div>
            <div class="step-meta">
              <span class="pill pill-accent">+${s.xp} XP</span>
              ${scoreBadge}
              <span class="cmd-chip" title="Clique para copiar comando">${escapeHtml(s.command)}</span>
            </div>
          </div>
        </div>
        <div class="step-actions">
          <button class="btn btn-ghost btn-sm study-btn">Estudar no Chat →</button>
          <button class="btn btn-sm ${s.done ? "btn-done" : "btn-primary"} quiz-btn">
            ${s.done ? "✓ Refazer Quiz" : `Quiz (+${s.xp} XP)`}
          </button>
        </div>
      `;

      row.querySelector(".cmd-chip").addEventListener("click", () => copyCommand(s.command));
      row.querySelector(".step-check").addEventListener("click", () => {
        if (s.done) handleUncheckStep(s);
        else openQuizModal(s, true);
      });
      row.querySelector(".quiz-btn").addEventListener("click", () => openQuizModal(s, true));
      row.querySelector(".study-btn").addEventListener("click", () => launchLessonInChat(s));
      listEl.appendChild(row);
    });

    container.appendChild(card);
  });
}

async function handleUncheckStep(step) {
  const res = await fetch(`/api/curriculum/${step.id}/toggle`, { method: "POST" });
  state.curriculum = await res.json();
  renderCurriculum();
  showToast(`Etapa reaberta: ${step.title}`);
}

// ================= VALIDATION QUIZ MODAL (5 QUESTIONS) =================
function closeQuizModal() {
  document.getElementById("quiz-modal").classList.add("hidden");
  state.quiz.loading = false;
}

async function openQuizModal(step, useAi = true) {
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
    const modelSel = document.getElementById("model-select");
    const model = modelSel && modelSel.value ? modelSel.value : "cyber-tutor";
    const res = await fetch(`/api/curriculum/${step.id}/quiz`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ model, use_ai: useAi }),
    });
    const data = await res.json();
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
}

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
         <span>🎉 Aprovado! Você acertou <b>${score}/${total}</b> — Etapa validada e <b>+${step.xp} XP</b> creditados!</span>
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
      </div>
    `;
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
        model: document.getElementById("model-select").value,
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

  // Render footer (speed + collapsible sources)
  if (statsLine || retrievedSources.length) {
    let footerHtml = statsLine ? `<div class="msg-stats">${escapeHtml(statsLine)}</div>` : "";
    if (retrievedSources.length) {
      const items = retrievedSources
        .map((s) => {
          const cls =
            s.team === "blueteam"
              ? "tag-blue"
              : s.team === "redteam"
              ? "tag-red"
              : s.team === "linux"
              ? "tag-amber"
              : "tag-green";
          const lbl =
            s.team === "blueteam"
              ? "Blue Team"
              : s.team === "redteam"
              ? "Red Team"
              : s.team === "linux"
              ? "Linux"
              : "Guia";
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
      const cls =
        f.team === "blueteam"
          ? "tag-blue"
          : f.team === "redteam"
          ? "tag-red"
          : f.team === "linux"
          ? "tag-amber"
          : "tag-green";
      const lbl =
        f.team === "blueteam"
          ? "Blue Team"
          : f.team === "redteam"
          ? "Red Team"
          : f.team === "linux"
          ? "Linux"
          : "Guia";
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
      (i) => `
      <div class="card glossary-card">
        <div class="glossary-head">
          <span class="glossary-term">${escapeHtml(i.term)}</span>
          <span class="tag tag-neutral">${escapeHtml(i.category)}</span>
        </div>
        <div class="glossary-def">${escapeHtml(i.definition)}</div>
        <div class="glossary-analogy"><b>💡 Analogia:</b> ${escapeHtml(i.analogy)}</div>
      </div>`
    )
    .join("");
}

document.getElementById("glossary-search").addEventListener("input", renderGlossary);

// ================= BOOT =================
loadCurriculum();
refreshStatus(true);
setInterval(() => refreshStatus(false), 5000);
