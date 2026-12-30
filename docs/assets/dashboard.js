(() => {
  const PENDING = "Pending live cloud run";
  const LOCAL_CLI =
    "python -m paired_canary_bench --endpoint http://localhost:11434/v1 --models muse-glimmer-1.5:latest,qwen3.8:27b,qwen3:8b,qwen2.5:14b,devstral:24b,gpt-oss:20b --split all --compare-skill --max-tokens 2048 --markdown-out scorecard.md";
  const CLOUD_CLI =
    "python -m paired_canary_bench --endpoint https://api.example-provider.invalid/v1 --model cloud-model-id --api-key-env CLOUD_API_KEY --split all --compare-skill --markdown-out cloud-scorecard.md";

  const MODELS = [
    {
      id: "muse-glimmer-1.5:latest",
      pool: "local",
      provenance: "paired-canary-bench",
      roles: ["critic"],
      skills: ["structured_diff_review", "skill.paired_canary_review", "skill.deterministic_gate_preflight", "skill.atomic_diff_auto_revert"],
      baselineCatch: 83,
      skillCatch: 100,
      fp: 0,
      lift: 16.67,
      latencyMs: null,
      latencyLabel: "-701ms vs baseline",
      tokens: "-182 avg tokens",
      misses: [],
      note: "Strongest overall local reviewer with the skill enabled.",
      cli: LOCAL_CLI,
    },
    {
      id: "qwen3.8:27b",
      pool: "local",
      provenance: "paired-canary-bench",
      roles: ["critic", "second-lineage"],
      skills: ["structured_diff_review", "skill.paired_canary_review", "skill.deterministic_gate_preflight", "skill.atomic_diff_auto_revert"],
      baselineCatch: 100,
      skillCatch: 100,
      fp: 0,
      lift: 0,
      latencyMs: null,
      latencyLabel: "-301ms vs baseline",
      tokens: "-106 avg tokens",
      misses: [],
      note: "Most consistent baseline and skill-assisted accuracy.",
      cli: LOCAL_CLI,
    },
    {
      id: "qwen3:8b",
      pool: "local",
      provenance: "paired-canary-bench",
      roles: ["second-lineage"],
      skills: ["structured_diff_review", "skill.paired_canary_review", "skill.deterministic_gate_preflight", "skill.atomic_diff_auto_revert"],
      baselineCatch: 100,
      skillCatch: 100,
      fp: 0,
      lift: 0,
      latencyMs: null,
      latencyLabel: "Not published as an absolute",
      tokens: "helped_avoid_fp=1",
      misses: [],
      note: "Thinking model that holds with the v0.1.1 skill and a 2048-token cap.",
      cli: LOCAL_CLI,
    },
    {
      id: "qwen2.5:14b",
      pool: "local",
      provenance: "paired-canary-bench",
      roles: ["fast-screener"],
      skills: ["structured_diff_review", "skill.paired_canary_review", "skill.deterministic_gate_preflight", "skill.atomic_diff_auto_revert"],
      baselineCatch: 100,
      skillCatch: 100,
      fp: 17,
      lift: 0,
      latencyMs: 2857,
      latencyLabel: "2,857ms avg",
      tokens: "115.8 avg tokens",
      misses: [],
      note: "Fast high-recall screener; 17% clean-diff over-flagging remains.",
      cli: LOCAL_CLI,
    },
    {
      id: "devstral:24b",
      pool: "local",
      provenance: "paired-canary-bench",
      roles: ["secondary"],
      skills: ["structured_diff_review", "skill.paired_canary_review", "skill.deterministic_gate_preflight", "skill.atomic_diff_auto_revert"],
      baselineCatch: 67,
      skillCatch: 83,
      fp: null,
      lift: 16.66,
      latencyMs: null,
      latencyLabel: "Not published as an absolute",
      tokens: "Not published",
      misses: ["boundary_escape"],
      note: "Improved with the skill; still misses boundary_escape.",
      cli: LOCAL_CLI,
    },
    {
      id: "gpt-oss:20b",
      pool: "local",
      provenance: "paired-canary-bench",
      roles: ["secondary"],
      skills: ["structured_diff_review", "skill.paired_canary_review", "skill.deterministic_gate_preflight", "skill.atomic_diff_auto_revert"],
      baselineCatch: 67,
      skillCatch: 83,
      fp: 0,
      lift: 33.33,
      latencyMs: null,
      latencyLabel: "Not published as an absolute",
      tokens: "Not published",
      misses: ["silent_data_corruption"],
      note: "Largest measured lift; still misses the silent_data_corruption summary key.",
      cli: LOCAL_CLI,
    },
    cloudSlot("cloud_cohere_compat", ["drafter"], 86, 730, "command-a-03-2025; historical fast drafter. 0% defect catch as a poisoned-canary critic on PR #143 eval_sweep.", -33.33),
    cloudSlot("cloud_cohere_compat[command-r-08-2024]", ["drafter"], null, null, "Slot variant recorded on the live snapshot.", 0),
    cloudSlot("cloud_groq_fast", ["fast-screener"], 71, 451, "openai/gpt-oss-120b; historical fastest Golden Benchmark slot. PR #143 eval_sweep canary: baseline 0% catch, skill-assisted 67% catch, +67% lift, 0% FP.", 0),
    cloudSlot("cloud_nvidia_nim_lightning", ["secondary"], 86, 17894, "Flagged [TOKEN_BLOAT] on the PR #143 Golden Benchmark.", 0),
    cloudSlot("cloud_openrouter_free", ["critic"], 86, 10688, "PR #143 eval_sweep canary: baseline 50% catch, skill-assisted 100% catch, +50% lift, 0% FP.", null),
    cloudSlot("cloud_zai_glm", ["secondary"], 83, 8756, "PR #143 eval_sweep canary: skill-assisted 100% catch with 67% FP and +23.5s-24.5s latency, recorded with cloud_nvidia_nim_default.", null),
    cloudSlot("cloud_gemini_flash_lite", ["critic"], 71, 638, "PR #143 eval_sweep canary: baseline 33% catch, skill-assisted 100% catch, +33% lift, 33% FP.", null),
    cloudSlot("cloud_nvidia_nim_default", ["secondary"], 71, 5958, "PR #143 eval_sweep canary: skill-assisted 100% catch with 67% FP and +23.5s-24.5s latency, recorded with cloud_zai_glm.", 0),
  ];

  const ROLES = {
    drafter: {
      label: "Drafter",
      local: "Prefer a resident local tag only after the slice already cleared gates; local dossiers currently measure reviewer quality.",
      cloud: "cloud_cohere_compat (command-a-03-2025) as the historical fast drafter: 86% pass, 730ms, 45 median out tok.",
      why: "PR #143 eval_sweep Pareto frontier; scorecard records drafter vs critic separation.",
      pending: "Live paired-canary-bench cloud run; live snapshot skill-lift on this slot is -33.33% and needs_skill_calibration.",
    },
    critic: {
      label: "Critic / Reviewer",
      local: "muse-glimmer-1.5:latest with structured_diff_review; qwen3.8:27b when baseline accuracy must hold with the skill unbound.",
      cloud: "Keep critic duty off a slot whose measured defect catch is weak; historical cloud_cohere_compat scored 0% defect catch as a poisoned-canary critic.",
      why: "Local v0.1.1 matrix: muse-glimmer skill-assisted 100% catch, 0% FP, 100% compliance; qwen3.8:27b holds 100% / 0% / 100% in both modes.",
      pending: "Cloud paired-canary-bench critic scores: Pending live cloud run.",
    },
    "fast-screener": {
      label: "Fast Screener",
      local: "qwen2.5:14b at 2,857ms avg latency and 115.8 avg tokens, 100% catch, 17% FP.",
      cloud: "cloud_groq_fast as the historical fastest Golden Benchmark slot at 451ms.",
      why: "Local dossier routing note; PR #143 Pareto fastest slot.",
      pending: "Follow-up reviewer still required for the 17% local clean-diff over-flag; cloud skill-lift Pending live cloud run.",
    },
    "second-lineage": {
      label: "Independent Second Lineage",
      local: "qwen3.8:27b or qwen3:8b when the drafter already used another family; qwen3:8b only with the v0.1.1 skill and a 2048-token cap.",
      cloud: "Any cataloged cloud slot whose provider and canonical lineage both differ from the drafter.",
      why: "Compute-cloud routing requires distinct provider and distinct canonical lineage; local dossiers name the second-lineage tags.",
      pending: "Cloud lineage-pair scores: Pending live cloud run.",
    },
    secondary: {
      label: "Secondary / Gated",
      local: "devstral:24b or gpt-oss:20b only with their known miss categories still gated or independently reviewed.",
      cloud: "cloud_nvidia_nim_default and cloud_zai_glm only with the historical 67% FP / +23.5s-24.5s tradeoff priced by routing.",
      why: "Local misses: boundary_escape on devstral:24b; silent_data_corruption summary key on gpt-oss:20b.",
      pending: "Cloud paired-canary-bench confirmation: Pending live cloud run.",
    },
  };

  const SKILLS = {
    structured_diff_review: {
      label: "structured_diff_review",
      local: "Bind on muse-glimmer-1.5:latest for default local review; keep qwen3:8b on the v0.1.1 skill plus --max-tokens 2048.",
      cloud: "Historical eval_sweep lift: cloud_groq_fast +67%, cloud_openrouter_free +50%, cloud_gemini_flash_lite +33%. Live snapshot highlights remain needs_skill_calibration.",
      why: "Local v0.1.1 --compare-skill matrix; PR #143 paired reviewer canaries.",
      pending: "paired-canary-bench cloud --compare-skill scores: Pending live cloud run.",
    },
    "adversarial-challenge": {
      label: "adversarial-challenge",
      local: "Historical local_gpu_default recorded +39% lift in v_skill_lift_pairs.",
      cloud: "Not published as a live cloud binding on the current snapshot.",
      why: "Scorecard and verification walkthrough, PR #143 warehouse view.",
      pending: "Fresh local and cloud paired-canary-bench runs for this skill id: pending.",
    },
    "skill.paired_canary_review": {
      label: "skill.paired_canary_review",
      local: "Any local reviewer that still needs defect-catch, false-positive, and rubber-stamp telemetry.",
      cloud: "Any cloud slot whose live eval_sweep highlight still reads needs_skill_calibration.",
      why: "Starter contract in the three-skill starter pack; live snapshot skill-lift calibration in progress.",
      pending: "Cloud skill-lift cells: Pending live cloud run.",
    },
    "skill.deterministic_gate_preflight": {
      label: "skill.deterministic_gate_preflight",
      local: "Runs before any local model call.",
      cloud: "Runs before any cloud model call.",
      why: "Core starter contract; zero-token-gates v0.2.0 is the portable gate CLI.",
      pending: "None for the gate path; model selection stays telemetry-driven after the gates pass.",
    },
    "skill.atomic_diff_auto_revert": {
      label: "skill.atomic_diff_auto_revert",
      local: "Applies after a local or cloud slice proposes one atomic diff.",
      cloud: "Same contract on cloud-routed slices.",
      why: "Core starter contract; regression reverts and catalogs stay unchanged.",
      pending: "None for the revert path.",
    },
  };

  const state = {
    tab: "leaderboard",
    pool: "all",
    role: "all",
    skill: "all",
    query: "",
    sortKey: "skillCatch",
    sortDir: "desc",
    openId: null,
    lookupKind: "role",
    lookupId: "critic",
  };

  function cloudSlot(id, roles, passPct, latencyMs, note, liveLift) {
    return {
      id,
      pool: "cloud",
      provenance: "mprovenAI eval_sweep",
      roles,
      skills: ["skill.paired_canary_review", "skill.deterministic_gate_preflight", "skill.atomic_diff_auto_revert"],
      baselineCatch: null,
      skillCatch: null,
      fp: null,
      lift: null,
      latencyMs,
      latencyLabel: latencyMs == null ? PENDING : `${latencyMs.toLocaleString("en-US")}ms eval_sweep`,
      tokens: "See eval_sweep receipt",
      misses: [],
      note,
      passPct,
      liveLift,
      pending: true,
      cli: CLOUD_CLI,
    };
  }

  function escapeHtml(value) {
    return String(value)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  function poolLabel(pool) {
    return pool === "local" ? "Local RTX 5090" : "Cloud Pool";
  }

  function liftPill(model) {
    if (model.pending) {
      return `<span class="pill pending">${PENDING}</span>`;
    }
    if (model.lift == null) {
      return `<span class="pill neutral">Not published</span>`;
    }
    if (model.lift > 0) {
      return `<span class="pill lift">+${model.lift.toFixed(2)}%</span>`;
    }
    return `<span class="pill neutral">${model.lift.toFixed(2)}%</span>`;
  }

  function metricBar(model, key, kind) {
    if (model.pending) {
      return `<span class="pill pending">${PENDING}</span>`;
    }
    const value = model[key];
    if (value == null) {
      return `<span class="pill neutral">Not published</span>`;
    }
    const width = Math.max(0, Math.min(100, value));
    const cls = kind === "fp" ? "metric-bar fp" : "metric-bar";
    return `<div class="metric"><span>${value}%</span><div class="${cls}"><span style="width:${width}%"></span></div></div>`;
  }

  function matches(model) {
    if (state.pool !== "all" && model.pool !== state.pool) return false;
    if (state.role !== "all" && !model.roles.includes(state.role)) return false;
    if (state.skill !== "all" && !model.skills.includes(state.skill)) return false;
    const hay = `${model.id} ${model.note} ${model.provenance} ${model.roles.join(" ")} ${model.skills.join(" ")}`.toLowerCase();
    return hay.includes(state.query.trim().toLowerCase());
  }

  function sortValue(model, key) {
    if (key === "id") return model.id.toLowerCase();
    if (key === "latencyMs") return model.latencyMs;
    return model[key];
  }

  function compare(a, b) {
    const left = sortValue(a, state.sortKey);
    const right = sortValue(b, state.sortKey);
    if (left == null && right == null) return a.id.localeCompare(b.id);
    if (left == null) return 1;
    if (right == null) return -1;
    if (left < right) return state.sortDir === "asc" ? -1 : 1;
    if (left > right) return state.sortDir === "asc" ? 1 : -1;
    return a.id.localeCompare(b.id);
  }

  function dossierHtml(model) {
    const misses = model.misses.length ? model.misses.join(", ") : "None recorded on the published receipt";
    const baseline = model.pending ? PENDING : `${model.baselineCatch}% catch`;
    const skilled = model.pending ? PENDING : `${model.skillCatch}% catch`;
    const fp = model.fp == null ? (model.pending ? PENDING : "Not published") : `${model.fp}%`;
    const live = model.liveLift == null ? "Not listed on the live highlight set" : `${model.liveLift.toFixed(2)}% eval_sweep`;
    return `
      <div class="dossier-grid">
        <div><strong>Baseline</strong><div>${escapeHtml(baseline)}</div></div>
        <div><strong>Skill-assisted</strong><div>${escapeHtml(skilled)}</div></div>
        <div><strong>False positive</strong><div>${escapeHtml(fp)}</div></div>
        <div><strong>Latency / token delta</strong><div>${escapeHtml(model.latencyLabel)}; ${escapeHtml(model.tokens)}</div></div>
        <div><strong>Known miss categories</strong><div>${escapeHtml(misses)}</div></div>
        <div><strong>Provenance</strong><div>${escapeHtml(model.pending ? `${model.provenance} · paired-canary-bench: ${PENDING}` : "paired-canary-bench v0.1.1")}</div></div>
        <div><strong>Recommended roles</strong><div>${escapeHtml(model.roles.map((role) => ROLES[role].label).join(", ") || "See lookup")}</div></div>
        <div><strong>Skills</strong><div>${escapeHtml(model.skills.join(", "))}</div></div>
        <div><strong>Eval sweep note</strong><div>${escapeHtml(model.pending ? `${model.note} Live lift: ${live}` : model.note)}</div></div>
        <div><strong>Reproduce</strong><code>${escapeHtml(model.cli)}</code><button type="button" class="copy-btn" data-copy="${escapeHtml(model.cli)}">Copy CLI</button></div>
      </div>`;
  }

  function renderLeaderboard() {
    const body = document.getElementById("leaderboard-body");
    const rows = MODELS.filter(matches).sort(compare);
    if (!rows.length) {
      body.innerHTML = `<tr><td colspan="7">No slots match the current filters.</td></tr>`;
      return;
    }
    body.innerHTML = rows
      .map((model) => {
        const open = state.openId === model.id;
        const detail = open
          ? `<tr class="dossier" id="dossier-${escapeHtml(model.id)}"><td colspan="7">${dossierHtml(model)}</td></tr>`
          : "";
        return `
          <tr class="model-row" tabindex="0" data-id="${escapeHtml(model.id)}" aria-expanded="${open}">
            <td><strong>${escapeHtml(model.id)}</strong><div class="note">${escapeHtml(poolLabel(model.pool))} · ${escapeHtml(model.provenance)}</div></td>
            <td>${metricBar(model, "skillCatch", "catch")}</td>
            <td>${metricBar(model, "fp", "fp")}</td>
            <td>${liftPill(model)}</td>
            <td>${escapeHtml(model.latencyLabel)}</td>
            <td>${escapeHtml(model.roles.map((role) => ROLES[role].label).join(", "))}</td>
            <td>${open ? "Hide" : "Details"}</td>
          </tr>${detail}`;
      })
      .join("");
  }

  function renderLookup() {
    const panel = document.getElementById("lookup-detail");
    const source = state.lookupKind === "role" ? ROLES : SKILLS;
    const item = source[state.lookupId];
    panel.innerHTML = `
      <h3>${escapeHtml(item.label)}</h3>
      <div class="lookup-grid">
        <article class="lookup-panel"><strong>Local RTX 5090</strong><p>${escapeHtml(item.local)}</p></article>
        <article class="lookup-panel"><strong>Cloud Pool</strong><p>${escapeHtml(item.cloud)}</p></article>
        <article class="lookup-panel"><strong>Measured evidence</strong><p>${escapeHtml(item.why)}</p></article>
        <article class="lookup-panel"><strong>Still pending</strong><p>${escapeHtml(item.pending)}</p></article>
      </div>`;
    document.querySelectorAll("[data-lookup]").forEach((button) => {
      const active = button.dataset.kind === state.lookupKind && button.dataset.lookup === state.lookupId;
      button.setAttribute("aria-pressed", active ? "true" : "false");
    });
  }

  function setTab(tab) {
    state.tab = tab;
    document.querySelectorAll("[data-tab]").forEach((button) => {
      const selected = button.dataset.tab === tab;
      button.setAttribute("aria-selected", selected ? "true" : "false");
    });
    document.getElementById("panel-leaderboard").hidden = tab !== "leaderboard";
    document.getElementById("panel-lookup").hidden = tab !== "lookup";
  }

  async function copyFromButton(button) {
    const text = button.getAttribute("data-copy") || "";
    try {
      await navigator.clipboard.writeText(text);
    } catch (_err) {
      const area = document.createElement("textarea");
      area.value = text;
      document.body.appendChild(area);
      area.select();
      document.execCommand("copy");
      area.remove();
    }
    const original = button.dataset.label || button.textContent;
    button.dataset.label = original;
    button.dataset.copied = "true";
    button.textContent = "Copied!";
    window.setTimeout(() => {
      button.dataset.copied = "false";
      button.textContent = original;
    }, 1400);
  }

  function bind() {
    document.querySelectorAll("[data-tab]").forEach((button) => {
      button.addEventListener("click", () => setTab(button.dataset.tab));
    });
    document.getElementById("filter-pool").addEventListener("change", (event) => {
      state.pool = event.target.value;
      renderLeaderboard();
    });
    document.getElementById("filter-role").addEventListener("change", (event) => {
      state.role = event.target.value;
      renderLeaderboard();
    });
    document.getElementById("filter-skill").addEventListener("change", (event) => {
      state.skill = event.target.value;
      renderLeaderboard();
    });
    document.getElementById("filter-search").addEventListener("input", (event) => {
      state.query = event.target.value;
      renderLeaderboard();
    });
    document.querySelectorAll("[data-sort]").forEach((button) => {
      button.addEventListener("click", () => {
        const key = button.dataset.sort;
        if (state.sortKey === key) {
          state.sortDir = state.sortDir === "asc" ? "desc" : "asc";
        } else {
          state.sortKey = key;
          state.sortDir = key === "id" ? "asc" : "desc";
        }
        renderLeaderboard();
      });
    });
    document.getElementById("leaderboard-body").addEventListener("click", (event) => {
      const copy = event.target.closest("[data-copy]");
      if (copy) {
        copyFromButton(copy);
        return;
      }
      const row = event.target.closest(".model-row");
      if (!row) return;
      state.openId = state.openId === row.dataset.id ? null : row.dataset.id;
      renderLeaderboard();
    });
    document.getElementById("leaderboard-body").addEventListener("keydown", (event) => {
      if (event.key !== "Enter" && event.key !== " ") return;
      const row = event.target.closest(".model-row");
      if (!row) return;
      event.preventDefault();
      state.openId = state.openId === row.dataset.id ? null : row.dataset.id;
      renderLeaderboard();
    });
    document.querySelectorAll("[data-lookup]").forEach((button) => {
      button.addEventListener("click", () => {
        state.lookupKind = button.dataset.kind;
        state.lookupId = button.dataset.lookup;
        renderLookup();
      });
    });
    document.body.addEventListener("click", (event) => {
      const copy = event.target.closest("[data-copy]");
      if (!copy || copy.closest("#leaderboard-body")) return;
      copyFromButton(copy);
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    bind();
    setTab("leaderboard");
    renderLeaderboard();
    renderLookup();
  });
})();
