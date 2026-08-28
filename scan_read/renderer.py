import html
import json
from pathlib import Path


def render_book_html(book):
    payload = json.dumps(book, ensure_ascii=False, separators=(",", ":"))
    return HTML_TEMPLATE.replace("__TITLE__", html.escape(book["title"])).replace("__BOOK_JSON__", payload)


def write_reader(book, output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_book_html(book), encoding="utf-8")
    return output_path


HTML_TEMPLATE = r"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>__TITLE__ · SwiftRead</title>
  <style>
    :root {
      --paper: #fbfaf6;
      --surface: #ffffff;
      --ink: #25231f;
      --muted: #706a62;
      --line: #ddd7cd;
      --accent: #008a7a;
      --accent-2: #d64f34;
      --focus: #f2c94c;
      --shadow: 0 18px 50px rgba(42, 34, 22, .11);
      --reader-width: 760px;
      --font-size: 20px;
      --line-height: 1.82;
      --body-font: "Songti SC", "Noto Serif CJK SC", "Source Han Serif SC", Georgia, serif;
      --ui-font: ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    [data-theme="dark"] {
      --paper: #171714;
      --surface: #20201c;
      --ink: #f2eee4;
      --muted: #b9b09e;
      --line: #3a372f;
      --accent: #2fc2ad;
      --accent-2: #ff765c;
      --focus: #876f25;
      --shadow: 0 20px 60px rgba(0, 0, 0, .34);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: linear-gradient(90deg, rgba(0, 138, 122, .08), transparent 18rem), var(--paper);
      color: var(--ink);
      font-family: var(--ui-font);
    }
    button, select, input { font: inherit; }
    button {
      border: 1px solid var(--line);
      background: var(--surface);
      color: var(--ink);
      min-height: 36px;
      border-radius: 7px;
      padding: 0 12px;
      cursor: pointer;
    }
    button:hover, select:hover { border-color: var(--accent); }
    button:focus-visible, select:focus-visible, input:focus-visible {
      outline: 3px solid color-mix(in srgb, var(--accent) 32%, transparent);
      outline-offset: 2px;
    }
    button.active {
      background: var(--accent);
      border-color: var(--accent);
      color: #fff;
    }
    .app {
      min-height: 100vh;
      display: grid;
      grid-template-rows: auto 1fr auto;
    }
    .topbar {
      position: sticky;
      top: 0;
      z-index: 20;
      display: grid;
      grid-template-columns: minmax(180px, 1fr) auto auto;
      gap: 14px;
      align-items: center;
      padding: 12px 18px;
      border-bottom: 1px solid var(--line);
      background: color-mix(in srgb, var(--paper) 90%, transparent);
      backdrop-filter: blur(12px);
    }
    .title { min-width: 0; display: flex; gap: 12px; align-items: center; }
    .mark {
      width: 12px;
      height: 38px;
      border-radius: 10px;
      background: linear-gradient(var(--accent), var(--accent-2));
      flex: 0 0 auto;
    }
    .book-name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-weight: 720; }
    .chapter-name { color: var(--muted); font-size: 13px; margin-top: 2px; }
    .cluster { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
    select {
      max-width: 280px;
      min-height: 36px;
      border: 1px solid var(--line);
      border-radius: 7px;
      background: var(--surface);
      color: var(--ink);
      padding: 0 10px;
    }
    .shell {
      display: grid;
      grid-template-columns: 260px minmax(0, 1fr);
      min-height: 0;
    }
    .toc {
      border-right: 1px solid var(--line);
      padding: 18px 12px;
      overflow: auto;
      max-height: calc(100vh - 116px);
      position: sticky;
      top: 61px;
      align-self: start;
    }
    .toc button {
      width: 100%;
      justify-content: flex-start;
      text-align: left;
      min-height: 34px;
      margin-bottom: 5px;
      border-color: transparent;
      background: transparent;
      color: var(--muted);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .toc button.active { color: #fff; background: var(--accent); }
    main {
      min-width: 0;
      padding: 30px clamp(18px, 5vw, 72px) 80px;
    }
    .reader {
      max-width: var(--reader-width);
      margin: 0 auto;
      font-family: var(--body-font);
      font-size: var(--font-size);
      line-height: var(--line-height);
    }
    .reader h1 {
      font-family: var(--ui-font);
      font-size: clamp(28px, 5vw, 54px);
      line-height: 1.08;
      margin: 0 0 26px;
      letter-spacing: 0;
    }
    .reader p {
      margin: 1.15em 0;
      text-align: justify;
    }
    .reader blockquote {
      margin: 1.4em 0;
      padding: 12px 18px;
      border-left: 4px solid var(--accent);
      color: var(--muted);
      background: color-mix(in srgb, var(--surface) 75%, transparent);
    }
    .pause {
      display: inline-flex;
      width: 1.45em;
      height: 1.45em;
      align-items: center;
      justify-content: center;
      margin: 0 .08em;
      border-radius: 50%;
      color: var(--accent-2);
      background: color-mix(in srgb, var(--accent-2) 13%, transparent);
      font-family: var(--ui-font);
      font-size: .72em;
      vertical-align: .14em;
    }
    .segment {
      display: block;
      border-radius: 8px;
      padding: 4px 8px;
      margin-left: -8px;
      margin-right: -8px;
      transition: background .16s ease, box-shadow .16s ease;
    }
    .segment.active {
      background: var(--focus);
      box-shadow: 0 0 0 2px color-mix(in srgb, var(--focus) 78%, transparent);
    }
    .token.active {
      background: var(--focus);
      border-radius: 4px;
      box-shadow: 0 0 0 2px var(--focus);
    }
    .stage {
      display: none;
      max-width: min(920px, 100%);
      min-height: 56vh;
      margin: 0 auto 30px;
      place-items: center;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: radial-gradient(circle at 50% 45%, color-mix(in srgb, var(--accent) 10%, transparent), transparent 34%), var(--surface);
      box-shadow: var(--shadow);
    }
    .rsvp .stage { display: grid; }
    .rsvp .reader { display: none; }
    .focus-word {
      position: relative;
      overflow: hidden;
      font-family: var(--body-font);
      max-width: min(760px, 92%);
      font-size: clamp(24px, 4vw, 42px);
      line-height: 1.58;
      text-align: left;
      padding: 34px;
      word-break: normal;
    }
    .word-rsvp .focus-word {
      font-size: clamp(46px, 9vw, 118px);
      line-height: 1.04;
      text-align: center;
      word-break: keep-all;
    }
    .line-frame {
      position: absolute;
      z-index: 1;
      border: 2px solid color-mix(in srgb, var(--accent) 72%, transparent);
      background: color-mix(in srgb, var(--focus) 24%, transparent);
      border-radius: 8px;
      pointer-events: none;
      transition: transform .16s ease, width .16s ease, height .16s ease;
    }
    .scan-token {
      position: relative;
      z-index: 2;
      border-radius: 4px;
      padding: 0 .03em;
    }
    .scan-token.active {
      background: color-mix(in srgb, var(--accent) 28%, transparent);
      box-shadow: 0 0 0 2px color-mix(in srgb, var(--accent) 18%, transparent);
    }
    .settings {
      display: flex;
      gap: 12px;
      align-items: center;
      flex-wrap: wrap;
      padding: 10px 18px;
      border-top: 1px solid var(--line);
      background: var(--surface);
      color: var(--muted);
      font-size: 13px;
    }
    .settings label { display: inline-flex; align-items: center; gap: 8px; }
    input[type="range"] { accent-color: var(--accent); width: 118px; }
    .progress {
      height: 5px;
      background: color-mix(in srgb, var(--line) 65%, transparent);
      overflow: hidden;
    }
    .bar { height: 100%; width: 0; background: linear-gradient(90deg, var(--accent), var(--accent-2)); }
    .status { min-width: 118px; color: var(--muted); font-variant-numeric: tabular-nums; }
    .hidden { display: none !important; }
    @media (max-width: 860px) {
      .topbar { grid-template-columns: 1fr; }
      .shell { grid-template-columns: 1fr; }
      .toc {
        position: static;
        max-height: 180px;
        border-right: 0;
        border-bottom: 1px solid var(--line);
      }
      main { padding: 22px 16px 80px; }
      .cluster select { max-width: 100%; }
    }
    @media (prefers-reduced-motion: reduce) {
      * { scroll-behavior: auto !important; transition: none !important; }
    }
  </style>
</head>
<body>
  <div class="app">
    <header class="topbar">
      <div class="title">
        <span class="mark" aria-hidden="true"></span>
        <div>
          <div class="book-name" id="bookTitle"></div>
          <div class="chapter-name" id="chapterTitle"></div>
        </div>
      </div>
      <div class="cluster" role="group" aria-label="阅读模式">
        <button id="readMode" class="active" title="普通阅读">阅读</button>
        <button id="wordPacedMode" title="词级节奏高亮">词高亮</button>
        <button id="wordRsvpMode" title="逐词阅读">词读</button>
        <button id="pacedMode" title="段落节奏高亮">段高亮</button>
        <button id="rsvpMode" title="段落块阅读">块读</button>
      </div>
      <div class="cluster" role="group" aria-label="播放控制">
        <button id="prevBtn" title="上一段">‹</button>
        <button id="playBtn" title="播放或暂停">▶</button>
        <button id="nextBtn" title="下一段">›</button>
        <span class="status" id="status"></span>
      </div>
    </header>
    <div class="progress"><div class="bar" id="bar"></div></div>
    <div class="shell" id="shell">
      <nav class="toc" id="toc" aria-label="章节"></nav>
      <main>
        <section class="stage" id="stage" aria-live="polite">
          <div class="focus-word" id="focusWord">开始</div>
        </section>
        <article class="reader" id="reader"></article>
      </main>
    </div>
    <footer class="settings">
      <label>章节 <select id="chapterSelect"></select></label>
      <label>速度 <input id="wpm" type="range" min="120" max="900" step="10"><span id="wpmLabel"></span></label>
      <label>字号 <input id="fontSize" type="range" min="16" max="30" step="1"><span id="fontLabel"></span></label>
      <label>行距 <input id="lineHeight" type="range" min="1.45" max="2.2" step="0.05"><span id="lineLabel"></span></label>
      <label>列宽 <input id="width" type="range" min="560" max="980" step="20"><span id="widthLabel"></span></label>
      <button id="fontBtn" title="切换字体">字体</button>
      <button id="themeBtn" title="切换主题">主题</button>
    </footer>
  </div>
  <script id="book-data" type="application/json">__BOOK_JSON__</script>
  <script>
    const BOOK = JSON.parse(document.getElementById("book-data").textContent);
    const $ = (id) => document.getElementById(id);
    const saved = JSON.parse(localStorage.getItem("swiftreadLocalState") || "{}");
    const state = {
      chapter: saved.chapter || 0,
      token: saved.token || 0,
      mode: saved.mode || "read",
      playing: false,
      wpm: saved.wpm || 360,
      fontSize: saved.fontSize || 20,
      lineHeight: saved.lineHeight || 1.82,
      width: saved.width || 760,
      theme: saved.theme || "light",
      serif: saved.serif !== false,
    };
    state.chapter = Math.min(Math.max(0, state.chapter), Math.max(0, BOOK.chapters.length - 1));
    let segments = [];
    let timer = null;
    let wordRenderCursor = 0;
    const blockScan = { segmentIndex: -1, tokenIndex: 0, lineIndex: 0, lines: [], units: [] };

    function saveState() {
      localStorage.setItem("swiftreadLocalState", JSON.stringify({
        chapter: state.chapter,
        token: state.token,
        mode: state.mode,
        wpm: state.wpm,
        fontSize: state.fontSize,
        lineHeight: state.lineHeight,
        width: state.width,
        theme: state.theme,
        serif: state.serif,
      }));
    }

    function escapeHTML(value) {
      return String(value).replace(/[&<>"']/g, (ch) => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
      }[ch]));
    }

    function chapterSegments(chapter) {
      return chapter.blocks.map((block, index) => ({
        index,
        type: block.type,
        text: block.text,
        length: block.text.replace(/\s/g, "").length,
        pauses: (block.text.match(/⏸/g) || []).length,
      }));
    }

    function tokenize(text, blockIndex) {
      const out = [];
      let buffer = "";
      const flush = () => {
        if (!buffer) return;
        for (let i = 0; i < buffer.length; i += 2) {
          out.push({ text: buffer.slice(i, i + 2), blockIndex, length: buffer.slice(i, i + 2).length });
        }
        buffer = "";
      };
      for (const ch of text) {
        if (ch === "⏸") { flush(); out.push({ text: "⏸", blockIndex, pause: true, length: 1 }); continue; }
        if (/[\s]/.test(ch)) { flush(); continue; }
        if (/[，。！？；：,.!?;:、]/.test(ch)) { flush(); out.push({ text: ch, blockIndex, punct: true, length: 1 }); continue; }
        if (/[A-Za-z0-9]/.test(ch)) { buffer += ch; continue; }
        buffer += ch;
        if (buffer.length >= 2) flush();
      }
      flush();
      return out;
    }

    function chapterWordUnits(chapter) {
      return chapter.blocks.flatMap((block, blockIndex) => tokenize(block.text, blockIndex));
    }

    function isWordMode() {
      return state.mode === "wordPaced" || state.mode === "wordRsvp";
    }

    function isStageMode() {
      return state.mode === "wordRsvp" || state.mode === "rsvp";
    }

    function decorateText(text) {
      return escapeHTML(text).replaceAll("⏸", '<span class="pause">⏸</span>');
    }

    function decorateWordText(text, blockIndex) {
      return tokenize(text, blockIndex).map((unit, index) => {
        const cursor = wordRenderCursor++;
        const cls = cursor === state.token ? "token active" : "token";
        const label = unit.text === "⏸" ? '<span class="pause">⏸</span>' : escapeHTML(unit.text);
        return `<span class="${cls}" data-token="${cursor}">${label}</span>`;
      }).join("");
    }

    function decorateScanText(text) {
      return tokenize(text, 0).map((unit, index) => {
        const label = unit.text === "⏸" ? '<span class="pause">⏸</span>' : escapeHTML(unit.text);
        return `<span class="scan-token" data-scan-token="${index}">${label}</span>`;
      }).join("");
    }

    function currentBlockUnit() {
      const unit = blockScan.units[blockScan.tokenIndex];
      return unit ? { ...unit, scanUnit: true } : null;
    }
    function renderChrome() {
      document.documentElement.dataset.theme = state.theme;
      document.documentElement.style.setProperty("--font-size", `${state.fontSize}px`);
      document.documentElement.style.setProperty("--line-height", state.lineHeight);
      document.documentElement.style.setProperty("--reader-width", `${state.width}px`);
      document.documentElement.style.setProperty("--body-font", state.serif ? '"Songti SC", "Noto Serif CJK SC", "Source Han Serif SC", Georgia, serif' : 'ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif');
      $("bookTitle").textContent = BOOK.title;
      $("chapterTitle").textContent = BOOK.chapters[state.chapter].title;
      $("wpm").value = state.wpm;
      $("fontSize").value = state.fontSize;
      $("lineHeight").value = state.lineHeight;
      $("width").value = state.width;
      $("wpmLabel").textContent = `${state.wpm} WPM`;
      $("fontLabel").textContent = `${state.fontSize}px`;
      $("lineLabel").textContent = state.lineHeight.toFixed(2);
      $("widthLabel").textContent = `${state.width}px`;
      $("playBtn").textContent = state.playing ? "Ⅱ" : "▶";
      ["read", "wordPaced", "wordRsvp", "paced", "rsvp"].forEach(mode => $(mode + "Mode").classList.toggle("active", state.mode === mode));
      $("shell").classList.toggle("rsvp", isStageMode());
      $("shell").classList.toggle("word-rsvp", state.mode === "wordRsvp");
      $("shell").classList.toggle("block-rsvp", state.mode === "rsvp");
    }

    function renderToc() {
      $("toc").innerHTML = BOOK.chapters.map((ch, i) =>
        `<button class="${i === state.chapter ? "active" : ""}" data-chapter="${i}" title="${escapeHTML(ch.title)}">${escapeHTML(ch.title)}</button>`
      ).join("");
      $("chapterSelect").innerHTML = BOOK.chapters.map((ch, i) =>
        `<option value="${i}">${escapeHTML(ch.title)}</option>`
      ).join("");
      $("chapterSelect").value = String(state.chapter);
    }
    function renderReader() {
      const chapter = BOOK.chapters[state.chapter];
      segments = isWordMode() ? chapterWordUnits(chapter) : chapterSegments(chapter);
      if (state.token >= segments.length) state.token = Math.max(0, segments.length - 1);
      wordRenderCursor = 0;
      const wordPaced = state.mode === "wordPaced";
      const blockPaced = state.mode === "paced";
      $("reader").innerHTML = `<h1>${escapeHTML(chapter.title)}</h1>` + chapter.blocks.map((block, index) => {
        const body = wordPaced ? decorateWordText(block.text, index) : decorateText(block.text);
        const cls = blockPaced && index === state.token ? "segment active" : "segment";
        const attr = blockPaced ? ` class="${cls}" data-segment="${index}"` : "";
        return block.type === "quote" ? `<blockquote${attr}>${body}</blockquote>` : `<p${attr}>${body}</p>`;
      }).join("");
      updateFocus();
    }

    function updateFocus() {
      const segment = segments[state.token] || { text: "开始" };
      const focus = $("focusWord");
      focus.classList.remove("scanning", "line-scanning");
      focus.style.removeProperty("--scan-duration");
      if (state.mode === "rsvp") {
        if (blockScan.segmentIndex !== state.token) {
          blockScan.segmentIndex = state.token;
          blockScan.tokenIndex = 0;
        }
        blockScan.units = tokenize(segment.text, 0);
        focus.innerHTML = `<span class="line-frame"></span><span class="scan-text">${decorateScanText(segment.text)}</span>`;
      } else {
        blockScan.units = [];
        focus.innerHTML = segment.text === "⏸" ? '<span class="pause">⏸</span>' : decorateText(segment.text);
      }
      document.querySelectorAll(".segment.active").forEach(el => el.classList.remove("active"));
      document.querySelectorAll(".token.active").forEach(el => el.classList.remove("active"));
      const active = document.querySelector(`[data-segment="${state.token}"]`);
      if (active) {
        active.classList.add("active");
        if (state.mode === "paced") active.scrollIntoView({ block: "center", inline: "nearest" });
      }
      const activeToken = document.querySelector(`[data-token="${state.token}"]`);
      if (activeToken) {
        activeToken.classList.add("active");
        if (state.mode === "wordPaced") activeToken.scrollIntoView({ block: "center", inline: "nearest" });
      }
      if (state.mode === "rsvp") {
        focus.style.setProperty("--scan-duration", `${delayFor(currentBlockUnit() || segment)}ms`);
        focus.classList.add("line-scanning");
        measureBlockLines();
        updateBlockScanFrame();
      }
      const total = Math.max(1, segments.length);
      const pct = ((state.token + 1) / total) * 100;
      $("bar").style.width = `${pct}%`;
      updateStatus();
      saveState();
    }

    function updateStatus() {
      const total = Math.max(1, segments.length);
      const lineNote = state.mode === "rsvp" && blockScan.lines.length ? ` · 行 ${blockScan.lineIndex + 1}/${blockScan.lines.length}` : "";
      $("status").textContent = `${state.token + 1}/${total} ${isWordMode() ? "词" : "段"}${lineNote}`;
    }

    function measureBlockLines() {
      const focus = $("focusWord");
      const scanTokens = [...focus.querySelectorAll(".scan-token")];
      const focusRect = focus.getBoundingClientRect();
      const lines = [];
      scanTokens.forEach((node, index) => {
        const rect = node.getBoundingClientRect();
        const top = Math.round(rect.top);
        let line = lines.find(item => Math.abs(item.topKey - top) <= 4);
        if (!line) {
          line = {
            topKey: top,
            start: index,
            end: index,
            left: rect.left - focusRect.left,
            right: rect.right - focusRect.left,
            top: rect.top - focusRect.top,
            bottom: rect.bottom - focusRect.top,
          };
          lines.push(line);
        } else {
          line.end = index;
          line.left = Math.min(line.left, rect.left - focusRect.left);
          line.right = Math.max(line.right, rect.right - focusRect.left);
          line.top = Math.min(line.top, rect.top - focusRect.top);
          line.bottom = Math.max(line.bottom, rect.bottom - focusRect.top);
        }
      });
      blockScan.lines = lines.sort((a, b) => a.top - b.top);
      blockScan.tokenIndex = Math.min(blockScan.tokenIndex, Math.max(0, scanTokens.length - 1));
      window.__scanReadDebug = blockScan;
    }

    function updateBlockScanFrame() {
      const focus = $("focusWord");
      const scanTokens = [...focus.querySelectorAll(".scan-token")];
      const frame = focus.querySelector(".line-frame");
      scanTokens.forEach(node => node.classList.remove("active"));
      const activeToken = scanTokens[blockScan.tokenIndex];
      if (activeToken) activeToken.classList.add("active");
      const lineIndex = blockScan.lines.findIndex(line => blockScan.tokenIndex >= line.start && blockScan.tokenIndex <= line.end);
      blockScan.lineIndex = Math.max(0, lineIndex);
      const line = blockScan.lines[blockScan.lineIndex];
      if (!frame || !line) return;
      const pad = 7;
      frame.style.transform = `translate(${Math.max(0, line.left - pad)}px, ${Math.max(0, line.top - pad)}px)`;
      frame.style.width = `${line.right - line.left + pad * 2}px`;
      frame.style.height = `${line.bottom - line.top + pad * 2}px`;
      updateStatus();
    }

    function renderAll() {
      renderChrome();
      renderToc();
      renderReader();
    }
    function delayFor(segment) {
      if (!segment) return 900;
      const base = 60000 / state.wpm;
      if (isWordMode() || segment.scanUnit) {
        if (segment.pause) return base * 5;
        if (segment.punct) return base * 2.2;
        return base;
      }
      const estimatedWords = Math.max(1, segment.length / 2);
      const readingTime = estimatedWords * base;
      const pauseTime = (segment.pauses || 0) * 850;
      return Math.max(500, Math.min(45000, readingTime + pauseTime));
    }

    function stop() {
      state.playing = false;
      clearTimeout(timer);
      timer = null;
      renderChrome();
      saveState();
    }

    function stepBlockScan(delta) {
      if (delta > 0 && blockScan.tokenIndex < blockScan.units.length - 1) {
        blockScan.tokenIndex += 1;
        updateBlockScanFrame();
        return true;
      }
      if (delta < 0 && blockScan.tokenIndex > 0) {
        blockScan.tokenIndex -= 1;
        updateBlockScanFrame();
        return true;
      }
      return false;
    }

    function step(delta) {
      if (state.mode === "rsvp" && stepBlockScan(delta)) {
        return;
      }
      state.token += delta;
      if (state.token >= segments.length) {
        if (state.chapter < BOOK.chapters.length - 1) {
          state.chapter += 1;
          state.token = 0;
          blockScan.segmentIndex = -1;
          renderAll();
        } else {
          state.token = Math.max(0, segments.length - 1);
          stop();
        }
      } else if (state.token < 0) {
        if (state.chapter > 0) {
          state.chapter -= 1;
          segments = chapterSegments(BOOK.chapters[state.chapter]);
          state.token = Math.max(0, segments.length - 1);
          blockScan.segmentIndex = -1;
          renderAll();
        } else {
          state.token = 0;
        }
      }
      updateFocus();
    }

    function playLoop() {
      if (!state.playing) return;
      const current = state.mode === "rsvp" ? (currentBlockUnit() || segments[state.token]) : segments[state.token];
      timer = setTimeout(() => {
        step(1);
        playLoop();
      }, delayFor(current));
    }

    function togglePlay() {
      state.playing = !state.playing;
      renderChrome();
      if (state.playing) playLoop();
      else clearTimeout(timer);
    }

    function refreshSpeed() {
      renderChrome();
      updateFocus();
      if (state.playing) {
        clearTimeout(timer);
        playLoop();
      }
    }
    function setMode(mode) {
      state.mode = mode;
      blockScan.segmentIndex = -1;
      blockScan.tokenIndex = 0;
      blockScan.lineIndex = 0;
      stop();
      renderAll();
    }

    $("readMode").addEventListener("click", () => setMode("read"));
    $("wordPacedMode").addEventListener("click", () => setMode("wordPaced"));
    $("wordRsvpMode").addEventListener("click", () => setMode("wordRsvp"));
    $("pacedMode").addEventListener("click", () => setMode("paced"));
    $("rsvpMode").addEventListener("click", () => setMode("rsvp"));
    $("playBtn").addEventListener("click", togglePlay);
    $("prevBtn").addEventListener("click", () => step(-1));
    $("nextBtn").addEventListener("click", () => step(1));
    $("toc").addEventListener("click", (event) => {
      const button = event.target.closest("button[data-chapter]");
      if (!button) return;
      state.chapter = Number(button.dataset.chapter);
      state.token = 0;
      stop();
      renderAll();
    });
    $("chapterSelect").addEventListener("change", (event) => {
      state.chapter = Number(event.target.value);
      state.token = 0;
      stop();
      renderAll();
    });
    $("wpm").addEventListener("input", (event) => { state.wpm = Number(event.target.value); refreshSpeed(); });
    $("fontSize").addEventListener("input", (event) => { state.fontSize = Number(event.target.value); renderChrome(); saveState(); });
    $("lineHeight").addEventListener("input", (event) => { state.lineHeight = Number(event.target.value); renderChrome(); saveState(); });
    $("width").addEventListener("input", (event) => { state.width = Number(event.target.value); renderChrome(); saveState(); });
    $("fontBtn").addEventListener("click", () => { state.serif = !state.serif; renderChrome(); saveState(); });
    $("themeBtn").addEventListener("click", () => { state.theme = state.theme === "dark" ? "light" : "dark"; renderChrome(); saveState(); });

    document.addEventListener("keydown", (event) => {
      if (event.target.matches("input, select, button")) return;
      if (event.code === "Space") { event.preventDefault(); togglePlay(); }
      if (event.key === "ArrowRight") step(1);
      if (event.key === "ArrowLeft") step(-1);
      if (event.key === "Escape") setMode("read");
    });

    renderAll();
  </script>
</body>
</html>
"""
