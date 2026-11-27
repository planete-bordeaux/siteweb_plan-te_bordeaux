/* Bouton « Remarque » sur chaque page des sites DA 46 et DA 40 (ajouté par server.js à l'envoi de la page).
   Habillage Triaina, isolé dans un Shadow DOM pour ne rien hériter de la DA ni la modifier.
   Les remarques vont dans le même fil que /nouvelles-pages/ (API /api/remarques), rattachées à l'adresse de la page. */
(function () {
  "use strict";
  if (window.__pbRemarques) return; window.__pbRemarques = true;
  const m = location.pathname.match(/^\/da(46|40|53|54)(\/.*)?$/); if (!m) return;
  const DA = m[1];
  let cle = (m[2] || "/").replace(/\/+$/, "") || "/";
  if (location.search) cle += location.search;
  cle = cle.slice(0, 300);
  const PEOPLE = { "Cécile": "#C2382B", "Annabelle": "#9A5B12", "Lucas": "#10263F", "Swann": "#3F6B2A" };
  const INVITE_C = ["#6D4C9F", "#2F6F73", "#8C5A2B", "#4F5D95", "#A33B5A", "#3C7A3C", "#7A5C1E", "#5B6B7A"];
  const STATUTS = { "a-traiter": "À traiter", "en-cours": "En cours", "faite": "Faite", "ecartee": "Écartée" };
  const WHO_LS = "pb-auteur", NOMS_LS = "pb-noms", MINE_LS = "pb-remarques-v1";
  const ls = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* sans effet */ } } };
  const color = (n) => { if (PEOPLE[n]) return PEOPLE[n]; let h = 0; for (let i = 0; i < n.length; i++) h = (h * 31 + n.charCodeAt(i)) >>> 0; return INVITE_C[h % INVITE_C.length]; };
  let auteur = ls.get(WHO_LS) || ""; if (!/^\p{L}[\p{L}\p{M} '’.-]{1,29}$/u.test(auteur)) auteur = "";
  let noms = []; try { noms = JSON.parse(ls.get(NOMS_LS) || "[]").filter((x) => typeof x === "string"); } catch (e) { noms = []; }
  let remarques = [], team = ["Lucas", "Swann"];
  const titrePage = () => (document.querySelector("h1") ? document.querySelector("h1").textContent : document.title).replace(/\s+/g, " ").trim().slice(0, 150);
  const fmt = new Intl.DateTimeFormat("fr-FR", { timeZone: "Europe/Paris", day: "numeric", month: "short", hour: "numeric", minute: "2-digit" });
  const date = (s) => { try { return fmt.format(new Date(s)).replace(":", " h "); } catch (e) { return ""; } };

  const host = document.createElement("div");
  host.id = "pb-remarques"; host.setAttribute("data-nosnippet", "");
  host.style.cssText = "all:initial;position:fixed;left:0;bottom:0;z-index:2147483000;";
  const root = host.attachShadow({ mode: "open" });
  root.innerHTML = `<style>
  :host{all:initial}
  *{box-sizing:border-box}
  .w{font:15px/1.5 Manrope,system-ui,-apple-system,"Segoe UI",sans-serif;color:#0F172A;-webkit-font-smoothing:antialiased}
  .fab{position:fixed;left:max(16px,env(safe-area-inset-left));bottom:calc(var(--fb,16px) + env(safe-area-inset-bottom,0px));display:inline-flex;align-items:center;gap:9px;min-height:44px;padding:0 16px 0 12px;border:0;border-radius:999px;background:#0B1428;color:#F1F6FF;font:700 14px/1 Manrope,system-ui,sans-serif;cursor:pointer;box-shadow:0 0 0 1px rgba(234,242,255,.14),0 14px 34px -14px rgba(11,20,40,.7);transition:transform .25s cubic-bezier(.22,.8,.2,1)}
  .fab:hover{transform:translateY(-1px)}
  .fab:focus-visible,button:focus-visible,a:focus-visible,textarea:focus-visible,input:focus-visible{outline:2px solid #2563EB;outline-offset:2px}
  .fab svg{width:20px;height:20px;flex:none}
  .n{display:inline-grid;place-items:center;min-width:20px;height:20px;padding:0 6px;border-radius:999px;background:#2563EB;color:#fff;font-size:12px}
  .p{position:fixed;left:max(12px,env(safe-area-inset-left));bottom:calc(var(--fb,16px) + 56px + env(safe-area-inset-bottom,0px));width:min(400px,calc(100vw - 24px));max-height:min(640px,calc(100vh - var(--fb,16px) - 80px));display:flex;flex-direction:column;border-radius:18px;background:#fff;box-shadow:0 0 0 1px rgba(15,23,42,.1),0 28px 60px -20px rgba(11,20,40,.55);overflow:hidden}
  .hd{padding:16px 18px 14px;background:#0B1428;color:#F1F6FF;position:relative}
  .k{display:flex;align-items:center;gap:8px;margin:0 0 6px;font:700 11px/1 Manrope,system-ui,sans-serif;letter-spacing:.18em;text-transform:uppercase;color:#93C5FD}
  .k b{display:inline-flex;align-items:center;min-height:20px;padding:0 8px;border-radius:999px;background:${({"46":"#FBEDEE","40":"#FCF5D6","53":"#DBEAFE","54":"#DCFCE7"})[DA]};color:${({"46":"#BF1818","40":"#7A6200","53":"#1D4ED8","54":"#15803D"})[DA]};letter-spacing:.06em}
  .t{margin:0;padding-right:32px;font:650 17px/1.25 Syne,Manrope,system-ui,sans-serif;letter-spacing:-.01em;overflow-wrap:anywhere}
  .x{position:absolute;top:10px;right:10px;width:36px;height:36px;border:0;border-radius:999px;background:rgba(234,242,255,.1);color:#F1F6FF;font-size:20px;line-height:1;cursor:pointer}
  .x:hover{background:rgba(234,242,255,.2)}
  .bd{overflow:auto;padding:14px 18px 18px;display:grid;gap:12px;overscroll-behavior:contain}
  ol{list-style:none;margin:0;padding:0;display:grid;gap:8px}
  .it{padding:11px 13px;border-radius:12px;background:#EEF3FC;border:1px solid rgba(15,23,42,.08)}
  .ih{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;font-size:12px;color:#56607A}
  .who{display:inline-flex;align-items:center;gap:6px;font-weight:700;font-size:13.5px;color:#0F172A}
  .who i,.pill i{width:9px;height:9px;border-radius:50%;flex:none}
  .tg{display:inline-flex;align-items:center;min-height:18px;padding:0 7px;border-radius:999px;font-weight:700;font-size:11px}
  .tg46{background:#FBEDEE;color:#BF1818}.tg40{background:#FCF5D6;color:#7A6200}.tg53{background:#DBEAFE;color:#1D4ED8}.tg54{background:#DCFCE7;color:#15803D}
  .st{margin-left:auto}.st-a-traiter{background:#FEF3C7;color:#B45309}.st-en-cours{background:#DBEAFE;color:#1D4ED8}.st-faite{background:#DCFCE7;color:#15803D}.st-ecartee{background:#EEF1F6;color:#56607A}
  .tx{margin:6px 0 0;white-space:pre-wrap;overflow-wrap:anywhere;font-size:14px}
  .rep{margin:8px 0 0;padding:8px 10px;border-left:3px solid #2563EB;background:#fff;border-radius:0 8px 8px 0;font-size:13.5px;white-space:pre-wrap}
  .rep b{display:block;font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:#1D4ED8}
  .del{margin-top:4px;padding:2px 0;border:0;background:none;color:#1D4ED8;font:650 12.5px/1 Manrope,system-ui,sans-serif;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
  .empty{margin:0;font-size:13.5px;color:#56607A}
  .lab{margin:2px 0 0;font:700 11px/1 Manrope,system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:#1D4ED8}
  .ppl{display:flex;flex-wrap:wrap;gap:6px}
  .pill{display:inline-flex;align-items:center;gap:6px;min-height:34px;padding:0 12px;border-radius:999px;border:1px solid rgba(15,23,42,.2);background:#fff;font:650 13.5px/1 Manrope,system-ui,sans-serif;color:#0F172A;cursor:pointer}
  .pill[aria-pressed="true"]{background:#2563EB;border-color:#2563EB;color:#fff}
  .pill[aria-pressed="true"] i{box-shadow:0 0 0 2px #fff}
  .pill.dash{border-style:dashed;color:#56607A}
  input[type=text]{min-height:34px;width:150px;padding:0 12px;border-radius:999px;border:1px solid rgba(15,23,42,.2);font:inherit;color:#0F172A;background:#fff}
  textarea{width:100%;min-height:96px;padding:11px 13px;border-radius:12px;border:1px solid rgba(15,23,42,.2);font:inherit;font-size:14.5px;color:#0F172A;background:#fff;resize:vertical}
  textarea:focus{border-color:#2563EB;outline:none;box-shadow:0 0 0 3px rgba(37,99,235,.2)}
  .row{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
  .sign{font-size:12.5px;color:#56607A}.sign b{color:#0F172A}
  .btn{display:inline-flex;align-items:center;justify-content:center;min-height:42px;padding:0 18px;border:0;border-radius:999px;background:linear-gradient(180deg,#3B7BF5 0%,#2563EB 52%,#1F56D8 100%);color:#fff;font:650 14px/1 Manrope,system-ui,sans-serif;cursor:pointer;box-shadow:inset 0 1px 0 rgba(255,255,255,.3),0 10px 24px -12px rgba(37,99,235,.8)}
  .btn[disabled]{opacity:.6;cursor:progress}
  .msg{margin:0;font-size:13px;font-weight:650}.err{color:#B91C1C}.ok{color:#15803D}
  .all{font-size:13px;font-weight:650;color:#1D4ED8;text-decoration:none}.all:hover{text-decoration:underline}
  .amel{position:fixed;left:max(16px,env(safe-area-inset-left));bottom:calc(var(--fb,16px) + 54px + env(safe-area-inset-bottom,0px));display:inline-flex;align-items:center;gap:8px;min-height:40px;padding:0 14px 0 12px;border-radius:999px;background:linear-gradient(180deg,#3B7BF5 0%,#2563EB 52%,#1F56D8 100%);color:#fff;font:700 13.5px/1 Manrope,system-ui,sans-serif;text-decoration:none;box-shadow:0 12px 28px -12px rgba(37,99,235,.85)}
  .amel.on{background:#fff;color:#1D4ED8;box-shadow:0 0 0 1.5px #2563EB,0 12px 28px -14px rgba(11,20,40,.5)}
  .amel b{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:50%;background:rgba(255,255,255,.22);font-size:12px}
  .amel.on b{background:#DBEAFE}
  [hidden]{display:none!important}
  @media (prefers-reduced-motion:reduce){.fab{transition:none}}
  </style>
  <div class="w">
    <a class="amel" hidden></a>
    <button class="fab" type="button" aria-expanded="false" aria-controls="p"><svg viewBox="0 0 40 40" aria-hidden="true"><rect x="18" y="5" width="4" height="25" rx="1" fill="#2563EB"/><rect x="10" y="12" width="3" height="15" rx="1" fill="#EAF2FF"/><rect x="27" y="12" width="3" height="15" rx="1" fill="#EAF2FF"/></svg><span class="fl">Remarque</span><span class="n" hidden></span></button>
    <div class="p" id="p" role="dialog" aria-modal="false" aria-labelledby="pt" hidden>
      <div class="hd"><p class="k">Remarque sur cette page <b>DA ${DA}</b></p><p class="t" id="pt"></p><button class="x" type="button" aria-label="Fermer">×</button></div>
      <div class="bd">
        <ol class="list" aria-label="Remarques sur cette page"></ol>
        <p class="lab" id="wl">Qui êtes-vous ?</p>
        <div class="ppl" role="group" aria-labelledby="wl"></div>
        <textarea maxlength="4000" placeholder="Ce qui vous plaît, ce qui ne va pas, ce que vous voulez changer sur cette page…" aria-label="Votre remarque sur cette page"></textarea>
        <div class="row"><span class="sign"></span><button class="btn" type="button">Envoyer</button></div>
        <p class="msg" hidden aria-live="polite"></p>
        <a class="all" href="/nouvelles-pages/#remarques" target="_blank" rel="noopener">Toutes les remarques et les types de pages ↗</a>
      </div>
    </div>
  </div>`;
  const $ = (s) => root.querySelector(s);
  const el = (t, c, x) => { const n = document.createElement(t); if (c) n.className = c; if (x != null) n.textContent = x; return n; };
  const fab = $(".fab"), panel = $(".p"), ta = $("textarea"), msg = $(".msg"), btn = $(".btn");

  const peopleList = () => { const s = new Set(noms); remarques.forEach((r) => r.by && s.add(r.by)); if (auteur) s.add(auteur); Object.keys(PEOPLE).forEach((n) => s.delete(n)); return Object.keys(PEOPLE).concat(Array.from(s).sort((a, b) => a.localeCompare(b, "fr"))); };
  function setAuteur(v) {
    const n0 = String(v || "").normalize("NFC").replace(/\s+/g, " ").trim();
    if (n0.length < 2 || n0.length > 30 || !/^\p{L}[\p{L}\p{M} '’.-]*$/u.test(n0)) return false;
    const n = peopleList().find((x) => x.toLocaleLowerCase("fr") === n0.toLocaleLowerCase("fr")) || n0.charAt(0).toLocaleUpperCase("fr") + n0.slice(1);
    auteur = n; ls.set(WHO_LS, n);
    if (!PEOPLE[n] && !noms.includes(n)) { noms.push(n); ls.set(NOMS_LS, JSON.stringify(noms.slice(-30))); }
    render(); return true;
  }
  function renderPeople() {
    const box = $(".ppl"); if (box.contains(root.activeElement) && root.activeElement.tagName === "INPUT") return;
    box.innerHTML = "";
    peopleList().forEach((n) => { const b = el("button", "pill"); b.type = "button"; b.setAttribute("aria-pressed", String(n === auteur)); const i = el("i"); i.style.background = color(n); b.append(i, document.createTextNode(n)); b.addEventListener("click", () => setAuteur(n)); box.appendChild(b); });
    const add = el("button", "pill dash", "+ Autre prénom"); add.type = "button";
    add.addEventListener("click", () => {
      const inp = el("input"); inp.type = "text"; inp.placeholder = "Votre prénom"; inp.maxLength = 30; inp.setAttribute("aria-label", "Votre prénom");
      const ok = el("button", "pill", "OK"); ok.type = "button";
      const go = () => { if (!setAuteur(inp.value)) inp.style.borderColor = "#B91C1C"; };
      ok.addEventListener("click", go); inp.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); go(); } });
      add.replaceWith(inp, ok); inp.focus();
    });
    box.appendChild(add);
  }
  const ici = () => remarques.filter((r) => r.cle === cle).sort((a, b) => (a.at < b.at ? -1 : 1));
  function render() {
    const list = ici(), n = list.length;
    const nb = $(".n"); nb.hidden = !n; nb.textContent = n; $(".fl").textContent = n > 1 ? "Remarques" : "Remarque";
    fab.setAttribute("aria-label", n ? n + (n > 1 ? " remarques" : " remarque") + " sur cette page, en ajouter une" : "Faire une remarque sur cette page");
    $("#pt").textContent = titrePage();
    const ol = $(".list"); ol.innerHTML = "";
    if (!n) ol.appendChild(el("li", "empty", "Pas encore de remarque sur cette page."));
    list.forEach((r) => {
      const li = el("li", "it"); const h = el("div", "ih");
      const w = el("span", "who"); const i = el("i"); i.style.background = color(r.by); w.append(i, document.createTextNode(r.by)); h.appendChild(w);
      h.appendChild(el("span", null, date(r.at))); h.appendChild(el("span", "tg tg" + r.da, "DA " + r.da));
      h.appendChild(el("span", "tg st st-" + r.statut, STATUTS[r.statut] || "À traiter")); li.appendChild(h);
      li.appendChild(el("p", "tx", r.t));
      if (r.reponse) { const p = el("p", "rep"); p.appendChild(el("b", null, "Réponse de Triaina")); p.appendChild(document.createTextNode(r.reponse)); li.appendChild(p); }
      if ((r.by === auteur && r.statut === "a-traiter") || team.includes(auteur)) {
        const d = el("button", "del", "Retirer"); d.type = "button";
        d.addEventListener("click", async () => {
          if (!confirm("Retirer cette remarque ?")) return;
          try { await api("PATCH", "/api/remarques/" + encodeURIComponent(r.id), { by: auteur, supprimer: true }); remarques = remarques.filter((x) => x.id !== r.id); render(); } catch (e) { alert("Impossible pour l’instant : " + e.message); }
        });
        li.appendChild(d);
      }
      ol.appendChild(li);
    });
    renderPeople();
    const s = $(".sign"); s.innerHTML = ""; if (auteur) { s.append("Signée "); s.appendChild(el("b", null, auteur)); } else s.textContent = "Choisissez votre prénom.";
  }
  async function api(method, url, body) {
    const r = await fetch(url, { method, headers: body ? { "Content-Type": "application/json" } : {}, body: body ? JSON.stringify(body) : undefined, cache: "no-store" });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw Object.assign(new Error(j.error || "erreur"), { status: r.status });
    return j;
  }
  async function load() { try { const st = await api("GET", "/api/state"); remarques = st.remarques || []; team = st.team || team; } catch (e) { /* hors ligne : on garde ce qu'on a */ } render(); }

  function open(v) { panel.hidden = !v; amel.style.visibility = v ? "hidden" : ""; fab.setAttribute("aria-expanded", String(v)); if (v) { render(); ta.focus({ preventScroll: true }); } }
  fab.addEventListener("click", () => open(panel.hidden));
  $(".x").addEventListener("click", () => { open(false); fab.focus(); });
  root.addEventListener("keydown", (e) => { if (e.key === "Escape" && !panel.hidden) { open(false); fab.focus(); } });
  btn.addEventListener("click", async () => {
    msg.hidden = true;
    const say = (t, ok) => { msg.hidden = false; msg.className = "msg " + (ok ? "ok" : "err"); msg.textContent = t; };
    if (!auteur) return say("Choisissez d’abord votre prénom.");
    const t = ta.value.trim(); if (!t) { ta.focus(); return say("Écrivez quelques mots avant d’envoyer."); }
    const now = new Date().toISOString();
    const rq = { id: "r" + Date.now().toString(36) + Math.random().toString(36).slice(2, 6), at: now, maj: now, by: auteur, cle, da: DA, titre: titrePage(), t, statut: "a-traiter", reponse: "", log: [] };
    let mine = []; try { mine = JSON.parse(ls.get(MINE_LS) || "[]"); if (!Array.isArray(mine)) mine = []; } catch (e) { mine = []; }
    mine.push(rq); ls.set(MINE_LS, JSON.stringify(mine.slice(-500)));
    btn.disabled = true;
    try { const j = await api("POST", "/api/remarques", rq); remarques.push(j.remarque); ta.value = ""; say("Remarque envoyée. Merci !", true); }
    catch (e) {
      if (e.status === 400) say("Remarque refusée : " + e.message + ".");
      else { remarques.push(rq); ta.value = ""; say("Pas de connexion : la remarque est gardée sur cet appareil et partira à la prochaine visite de la page des remarques."); }
    }
    btn.disabled = false; render();
  });

  // Tant que la page « âge légal » (#gate) est à l'écran, le bouton reste caché
  function gateCheck() {
    const g = document.getElementById("gate");
    const vis = !!g && !g.hidden && getComputedStyle(g).display !== "none" && g.getBoundingClientRect().height > 0;
    host.style.display = vis ? "none" : "";
  }
  // Le bouton « Toutes les pistes » de la DA (.pb-hub) est déjà en bas à gauche : on se place juste au-dessus
  function place() {
    const b = document.querySelector(".pb-hub"); let fb = 16;
    if (b) { const r = b.getBoundingClientRect(); if (r.height && r.left < 80 && r.bottom > innerHeight - 120) fb = Math.round(innerHeight - r.top + 10); }
    host.style.setProperty("--fb", fb + "px");
  }
  // « Contenu amélioré » : la même page réécrite et étoffée par Triaina (adresse + ?contenu=ameliore)
  const AMEL = /[?&]contenu=ameliore\b/.test(location.search);
  const amel = $(".amel");
  function amelUi(liste) {
    const base = location.pathname.replace(/\/+$/, "") || "/";
    const p = base.replace(/^\/da(46|40|53|54)/, "") || "/";
    if (AMEL) {
      amel.hidden = false; amel.classList.add("on"); amel.href = base;
      amel.innerHTML = "<b>✦</b>Contenu amélioré · voir le contenu actuel";
    } else if (liste.indexOf(p) > -1) {
      amel.hidden = false; amel.href = base + "?contenu=ameliore";
      amel.innerHTML = "<b>✦</b>Voir avec un contenu amélioré";
    }
  }
  fetch("/nouvelles-pages/ameliore.json", { cache: "no-cache" }).then((r) => r.ok ? r.json() : []).then(amelUi).catch(() => amelUi([]));
  const mount = () => {
    document.body.appendChild(host); load(); gateCheck(); place();
    addEventListener("resize", place); addEventListener("load", place);
    const g = document.getElementById("gate"), mo = new MutationObserver(gateCheck);
    if (g) mo.observe(g, { attributes: true });
    mo.observe(document.documentElement, { attributes: true }); mo.observe(document.body, { attributes: true });
    document.addEventListener("click", () => setTimeout(gateCheck, 50), true);
  };
  if (document.body) mount(); else document.addEventListener("DOMContentLoaded", mount);
})();
