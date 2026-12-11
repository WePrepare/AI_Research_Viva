/* Builds the shell's chrome (rail + top bar) and draws icons, so each screen holds only its own content.
   Usage: <body data-page="Today in AI" data-icon="sparkles" data-nav="ai"> ... <main class="main">…</main> */
(function () {
  const icon = (name, cls = "") =>
    `<svg class="i ${cls}" viewBox="0 0 24 24" aria-hidden="true"><path d="${(window.ICONS || {})[name] || ""}"/></svg>`;
  window.icon = icon;

  const NAV = [
    ["today", "compass", "Today"],
    ["goals", "target", "Your goals"],
    ["mock", "mic", "Mock interview"],
    ["gd", "users", "Group discussion"],
    ["viva", "student", "Viva practice"],
    ["ai", "sparkles", "AI research"],
    ["code", "code", "Live coding"],
    ["coach", "quote", "Communication coach"],
    ["sd", "layers", "System design"],
  ];

  function chrome() {
    const b = document.body;
    if (b.dataset.chrome === "none") return;
    const main = document.querySelector("main");
    const nav = NAV.map(([k, ic, label]) =>
      `<a class="${b.dataset.nav === k ? "on" : ""}" href="#">${icon(ic)}${label}${k === "ai" ? '<span class="n">10 new</span>' : ""}</a>`).join("");
    const rail = `
      <div class="railcol"><aside class="rail">
        <div class="brandmark"><img src="assets/logo.png" alt=""><div><b>WePrepare.</b><small>Interview practice</small></div></div>
        <nav class="nav">${nav}</nav>
        <div class="navgroup nav"><span>Progress</span>
          <a href="#">${icon("compass")}Your mentor</a><a href="#">${icon("document")}Your reports</a><span class="more">5 more</span></div>
        <div class="navgroup nav"><span>Prepare</span>
          <a href="#">${icon("building")}Companies</a><a href="#">${icon("listChecks")}Job description</a><span class="more">5 more</span></div>
        <div class="me"><div class="who"><div class="avatar">V</div><div><b>Varun</b><small>Student</small></div></div>
          <div class="links"><span>${icon("settings", "s14")}Settings</span><span>${icon("help", "s14")}Help</span><span>${icon("arrowLeft", "s14")}Out</span></div></div>
      </aside></div>`;
    const top = `
      <header class="top"><div class="page">${icon(b.dataset.icon || "sparkles")}${b.dataset.page || ""}</div>
        <div class="tools">
          <div class="searchbox">${icon("search", "s16")}Search or jump to…<span class="kbd">Ctrl K</span></div>
          <span class="streak">${icon("zap", "s14")}4</span>
          <span class="iconbtn">${icon(document.documentElement.dataset.theme === "dark" ? "sun" : "moon", "s16")}</span>
          <div class="avatar" style="width:32px;height:32px;font-size:13px">V</div>
        </div></header>`;
    const app = document.createElement("div");
    app.className = "app";
    app.innerHTML = rail + `<div class="col">${top}</div>`;
    main.replaceWith(app);
    app.querySelector(".col").appendChild(main);
  }

  function icons() {
    document.querySelectorAll("[data-i]").forEach((el) => {
      el.insertAdjacentHTML("afterbegin", icon(el.dataset.i, el.dataset.is || ""));
    });
  }

  document.addEventListener("DOMContentLoaded", () => { chrome(); icons(); });
})();
