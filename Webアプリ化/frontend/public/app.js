/**
 * 電子書籍+漫画 自動生成 フロントエンド
 * Pattern 2: ユーザー自身のAPIキーを使用
 * キーはlocalStorageにのみ保存（サーバーに保存しない）
 */

const API_BASE = "http://localhost:8000";

// フェーズとプログレス値の対応
const PHASE_MAP = {
  "リサーチ中": { key: "research", threshold: 5 },
  "原稿執筆中": { key: "manuscript", threshold: 20 },
  "挿絵プロンプト生成中": { key: "prompts", threshold: 35 },
  "挿絵生成中": { key: "illustrations", threshold: 40 },
  "漫画シナリオ生成中": { key: "story", threshold: 60 },
  "コマ割り設計中": { key: "csv", threshold: 70 },
  "漫画ページ生成中": { key: "manga", threshold: 75 },
  "DOCX生成中": { key: "docx", threshold: 92 },
  "完了": { key: "docx", threshold: 100 },
};

let currentJobId = null;
let sseSource = null;

// ── 初期化 ────────────────────────────────────────────────

window.addEventListener("DOMContentLoaded", () => {
  loadSavedKeys();
  updateCostEstimate();
  document.getElementById("manga-pages").addEventListener("change", updateCostEstimate);
});

// ── APIキー管理（localStorage） ───────────────────────────

function saveKeys() {
  const keys = {
    anthropic: document.getElementById("anthropic-key").value.trim(),
    gemini: document.getElementById("gemini-key").value.trim(),
    tavily: document.getElementById("tavily-key").value.trim(),
  };

  if (!keys.anthropic || !keys.gemini) {
    alert("AnthropicキーとGeminiキーは必須です。");
    return;
  }

  // btoa でエンコードしてlocalStorageに保存（完全な暗号化ではないが平文よりはマシ）
  localStorage.setItem("ebook_api_keys", btoa(unescape(encodeURIComponent(JSON.stringify(keys)))));

  document.getElementById("key-saved-msg").style.display = "block";
  setTimeout(() => {
    document.getElementById("key-saved-msg").style.display = "none";
  }, 2500);
}

function loadSavedKeys() {
  const stored = localStorage.getItem("ebook_api_keys");
  if (!stored) return;
  try {
    const keys = JSON.parse(decodeURIComponent(escape(atob(stored))));
    if (keys.anthropic) document.getElementById("anthropic-key").value = keys.anthropic;
    if (keys.gemini) document.getElementById("gemini-key").value = keys.gemini;
    if (keys.tavily) document.getElementById("tavily-key").value = keys.tavily;
  } catch (e) {
    console.warn("キーの読み込みに失敗しました", e);
  }
}

function getKeys() {
  const stored = localStorage.getItem("ebook_api_keys");
  if (!stored) return null;
  try {
    return JSON.parse(decodeURIComponent(escape(atob(stored))));
  } catch {
    return null;
  }
}

function toggleVisibility(inputId) {
  const input = document.getElementById(inputId);
  input.type = input.type === "password" ? "text" : "password";
}

// ── コスト概算更新 ────────────────────────────────────────

function updateCostEstimate() {
  const pages = parseInt(document.getElementById("manga-pages").value);
  const mangaImages = pages * 5; // 5章分
  const totalImages = 23 + mangaImages; // 挿絵 + 漫画
  const geminiCost = totalImages * 20;
  const total = geminiCost + 145 + 8;

  document.getElementById("cost-gemini").textContent =
    `${totalImages}枚 × 20円 = ${geminiCost.toLocaleString()}円`;
  document.getElementById("cost-total-value").textContent =
    `約${total.toLocaleString()}円 / 冊`;
}

// ── 生成開始 ──────────────────────────────────────────────

async function startGeneration() {
  const keys = getKeys();
  if (!keys || !keys.anthropic || !keys.gemini) {
    alert("まずAPIキーを設定・保存してください。");
    return;
  }

  const theme = document.getElementById("theme").value.trim();
  if (!theme) {
    alert("テーマを入力してください。");
    document.getElementById("theme").focus();
    return;
  }

  const payload = {
    theme,
    subtitle: document.getElementById("subtitle").value.trim(),
    target_reader: document.getElementById("target-reader").value.trim(),
    color_mode: document.getElementById("color-mode").value,
    manga_pages_per_chapter: parseInt(document.getElementById("manga-pages").value),
    anthropic_api_key: keys.anthropic,
    gemini_api_key: keys.gemini,
    tavily_api_key: keys.tavily || "",
  };

  // UI切り替え
  document.getElementById("generate-section").style.display = "none";
  document.getElementById("progress-section").style.display = "block";
  document.getElementById("error-section").style.display = "none";
  document.getElementById("done-section").style.display = "none";
  document.getElementById("generate-btn").disabled = true;

  try {
    const res = await fetch(`${API_BASE}/api/generate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || `HTTP ${res.status}`);
    }

    const { job_id } = await res.json();
    currentJobId = job_id;
    startProgressTracking(job_id);
  } catch (e) {
    showError(e.message);
  }
}

// ── SSEで進捗をトラッキング ───────────────────────────────

function startProgressTracking(jobId) {
  if (sseSource) sseSource.close();

  sseSource = new EventSource(`${API_BASE}/api/progress/${jobId}`);

  sseSource.onmessage = (event) => {
    const data = JSON.parse(event.data);
    updateProgressUI(data);

    if (data.status === "done") {
      sseSource.close();
      showDone(jobId);
    } else if (data.status === "error") {
      sseSource.close();
      showError(data.error || "不明なエラーが発生しました");
    }
  };

  sseSource.onerror = () => {
    sseSource.close();
    // 再接続（SSEが一時切断された場合）
    setTimeout(() => {
      if (currentJobId) startProgressTracking(currentJobId);
    }, 3000);
  };
}

function updateProgressUI(data) {
  const progress = data.progress || 0;
  const phase = data.phase || "";
  const message = data.message || "";

  // プログレスバー
  document.getElementById("progress-bar").style.width = `${progress}%`;
  document.getElementById("progress-percent").textContent = `${progress}%`;
  document.getElementById("progress-phase").textContent = phase;
  document.getElementById("progress-message").textContent = message;

  // フェーズリストを更新
  const phaseInfo = PHASE_MAP[phase];
  if (phaseInfo) {
    const items = document.querySelectorAll(".phase-item");
    items.forEach((item) => {
      const itemKey = item.dataset.phase;
      const matchedEntry = Object.entries(PHASE_MAP).find(([, v]) => v.key === itemKey);
      if (!matchedEntry) return;

      const [, { threshold }] = matchedEntry;
      if (progress > threshold) {
        item.className = "phase-item done";
      } else if (phaseInfo.key === itemKey) {
        item.className = "phase-item active";
      } else {
        item.className = "phase-item";
      }
    });
  }
}

// ── 完了・エラー処理 ──────────────────────────────────────

function showDone(jobId) {
  document.getElementById("progress-section").style.display = "none";
  document.getElementById("done-section").style.display = "block";

  const downloadLink = document.getElementById("download-link");
  downloadLink.href = `${API_BASE}/api/download/${jobId}`;
}

function showError(message) {
  document.getElementById("progress-section").style.display = "none";
  document.getElementById("generate-section").style.display = "block";
  document.getElementById("error-section").style.display = "block";
  document.getElementById("error-message").textContent = message;
  document.getElementById("generate-btn").disabled = false;
}

function resetApp() {
  if (sseSource) sseSource.close();
  currentJobId = null;
  document.getElementById("generate-section").style.display = "block";
  document.getElementById("progress-section").style.display = "none";
  document.getElementById("done-section").style.display = "none";
  document.getElementById("error-section").style.display = "none";
  document.getElementById("generate-btn").disabled = false;

  // プログレスをリセット
  document.getElementById("progress-bar").style.width = "0%";
  document.getElementById("progress-percent").textContent = "0%";
  document.getElementById("progress-phase").textContent = "開始中...";
  document.querySelectorAll(".phase-item").forEach((el) => {
    el.className = "phase-item";
  });
}
