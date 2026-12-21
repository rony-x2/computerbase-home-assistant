/* ComputerBase-Karte für das Home-Assistant-Dashboard.
 * Zeigt die Beiträge eines oder mehrerer Feeds der Integration „ComputerBase“ wie die frühere Markdown-Karte:
 * eine gemeinsame, nach Zeit sortierte Liste mit Art (News, Test, Bericht, Download), „Uhrzeit – Schlagzeile“
 * und kurzem Anrisstext. Schalter in der Karte blenden Arten ein und aus (News, Tests, Berichte, Downloads –
 * unabhängig davon, aus welchem Feed ein Beitrag kommt; ComputerBase führt Tests auch im News-Feed) oder auf
 * Wunsch ganze Feeds; darüber der Regler für die Anzahl. Ohne Abhängigkeiten: eigenes Element mit Shadow DOM. */

const VERSION = "1.2.0";
const ARTEN = ["news", "test", "bericht", "download"];
const AKZENT = "#e8580c";

const TEXTE = {
  de: {
    titel: "ComputerBase", leer: "Keine Einträge geladen.", aus: "Keine Quelle aktiviert.", fehlt: "Entität nicht gefunden",
    anzahl: "Anzahl Beiträge", keine: "Bitte in der Karte einen Feed der Integration ComputerBase wählen.",
    arten: { news: "News", test: "Test", bericht: "Bericht", download: "Download" },
    schalter: { news: "News", test: "Tests", bericht: "Berichte", download: "Downloads" }, aus_art: "Keine Art ausgewählt.",
    f_schalter: "Schalter in der Karte", s_art: "Nach Art (News, Tests, Berichte, Downloads)", s_feed: "Nach Feed",
    f_entities: "Feeds", f_titel: "Überschrift", f_regler: "Regler für die Anzahl zeigen", f_anzahl_entitaet: "Regler-Entität",
    f_anzahl: "Anzahl (ohne Regler)", f_teaser: "Anrisstext zeigen", f_bilder: "Vorschaubilder zeigen",
    f_art: "Art zeigen (News, Test …)", f_zusammen: "Feeds in einer Liste zusammenführen (sonst Reiter)",
    name: "ComputerBase", beschreibung: "News, Tests, Berichte und Downloads von computerbase.de",
  },
  en: {
    titel: "ComputerBase", leer: "No entries loaded.", aus: "No source enabled.", fehlt: "Entity not found",
    anzahl: "Number of posts", keine: "Please choose a feed of the ComputerBase integration in the card.",
    arten: { news: "News", test: "Test", bericht: "Report", download: "Download" },
    schalter: { news: "News", test: "Tests", bericht: "Reports", download: "Downloads" }, aus_art: "No type selected.",
    f_schalter: "Toggles in the card", s_art: "By type (news, tests, reports, downloads)", s_feed: "By feed",
    f_entities: "Feeds", f_titel: "Heading", f_regler: "Show slider for the number", f_anzahl_entitaet: "Slider entity",
    f_anzahl: "Number (without slider)", f_teaser: "Show teaser", f_bilder: "Show thumbnails",
    f_art: "Show type (news, test …)", f_zusammen: "Merge feeds into one list (otherwise tabs)",
    name: "ComputerBase", beschreibung: "News, tests, reports and downloads from computerbase.de",
  },
};

const sprache = (hass) => ((hass?.locale?.language || hass?.language || navigator.language || "de").startsWith("de") ? "de" : "en");
const text = (hass, k) => TEXTE[sprache(hass)][k];
const maskiere = (w) => String(w ?? "").replace(/[&<>"']/g, (z) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[z]);
const sichereUrl = (url) => { try { const u = new URL(url, location.origin); return u.protocol === "https:" || u.protocol === "http:" ? u.href : ""; } catch { return ""; } };
const kuerzen = (t, n = 150) => (t.length <= n ? t : t.slice(0, n + 1).replace(/\s+\S*$/, "") + "…");
const zwei = (n) => String(n).padStart(2, "0");
const zeitText = (z) => {
  const uhr = `${zwei(z.getHours())}:${zwei(z.getMinutes())}`;
  return z.toDateString() === new Date().toDateString() ? uhr : `${zwei(z.getDate())}.${zwei(z.getMonth() + 1)}. ${uhr}`;
};
const speicher = {
  lesen(k) { try { return JSON.parse(localStorage.getItem(k) || "null"); } catch { return null; } },
  schreiben(k, w) { try { localStorage.setItem(k, JSON.stringify(w)); } catch { /* privat oder voll */ } },
};

// Favicon von ComputerBase (Verwendung für diese Integration mit Genehmigung der ComputerBase GmbH, widerruflich;
// inoffizielles Community-Projekt). Hell: blau mit weißem C und B; dunkel: schwarz mit weißem C und orangem B.
const CB_C = "M38.68 8.762c-1.56-.901-3.339-1.6-5.28-2.063C31.465 6.236 29.344 6 27.101 6c-2.803 0-5.525.536-8.068 1.584-2.559 1.048-4.777 2.527-6.605 4.396-1.869 1.926-3.356 4.233-4.42 6.866-1.065 2.64-1.609 5.606-1.609 8.84 0 4.151 1.251 7.393 3.713 9.628 2.446 2.234 5.948 3.363 10.408 3.363 1.633 0 2.933-.08 3.86-.243a28.058 28.058 0 002.957-.707 21.721 21.721 0 002.543-.926c.861-.366 1.617-.683 2.259-.943a.477.477 0 00.292-.341l1.885-7.751c.033-.147 0-.301-.089-.423a.478.478 0 00-.39-.187h-.861c-.114 0-.22.04-.309.106a23.365 23.365 0 01-4.85 3.014 12.801 12.801 0 01-5.396 1.162c-2.071 0-3.664-.536-4.712-1.6-1.056-1.057-1.584-2.836-1.584-5.274 0-3.883 1.015-7.125 3.014-9.62 2.007-2.494 4.485-3.705 7.572-3.705 1.747 0 3.283.333 4.559.992 1.3.666 2.632 1.73 3.956 3.16.09.098.22.155.358.155h.95a.495.495 0 00.48-.374l1.901-7.865a.508.508 0 00-.235-.545z";
const CB_B = "M51.835 40.312c1.747-.666 3.096-1.56 4.038-2.69 1.146-1.373 1.73-3.12 1.73-5.208 0-2.494-1.112-4.46-3.306-5.833-2.12-1.325-5.2-2-9.157-2H33.383a.496.496 0 00-.48.383l-.82 3.567c.024-.017.049-.033.073-.057.26-.211.585-.325.918-.325h.862c.455 0 .877.203 1.162.569.284.357.381.82.268 1.267l-1.885 7.751a1.477 1.477 0 01-.886 1.024c-.626.252-1.365.56-2.242.934-.31.13-.618.252-.919.374L25.47 57.383c-.032.146 0 .3.098.422a.493.493 0 00.382.195h13.95c5.152 0 9.214-1 12.058-2.957 2.909-2.007 4.38-4.835 4.38-8.402 0-1.868-.505-3.34-1.488-4.387-.739-.796-1.755-1.446-3.014-1.942zm-6.663 9.628c-1.226.747-3.022 1.13-5.338 1.13H36.26l1.625-7.094h3.957c1.82 0 3.153.244 3.965.723.74.44 1.097 1.146 1.097 2.153 0 1.365-.569 2.381-1.73 3.088zm1.35-13.52c-.927.642-2.26.967-3.966.967h-3.169l1.35-5.875h3.347c1.235 0 2.202.195 2.868.577.593.342.877.87.877 1.65 0 1.194-.43 2.072-1.308 2.681z";
const zeichen = (dunkel) => `<svg viewBox="0 0 64 64" role="img" aria-label="ComputerBase" focusable="false"><rect width="64" height="64" rx="10" fill="${dunkel ? "#121212" : "#2c5b9c"}"/><path d="${CB_C}" fill="#fff"/><path d="${CB_B}" fill="${dunkel ? "#e84d0e" : "#fff"}"/></svg>`;

const STIL = `
:host { --cb-akzent: var(--primary-color, ${AKZENT}); }
ha-card { overflow: hidden; height: 100%; display: flex; flex-direction: column; }
.regler { display: grid; grid-template-columns: auto minmax(0, 1fr) 2.2em; align-items: center; gap: 12px; padding: 12px 16px 4px; }
.regler label { color: var(--primary-text-color); white-space: nowrap; }
.regler output { text-align: right; font-variant-numeric: tabular-nums; color: var(--primary-text-color); font-weight: 600; }
.regler input { width: 100%; height: 40px; margin: 0; accent-color: var(--cb-akzent); cursor: pointer; }
.kopf { display: flex; align-items: center; gap: .5em; padding: 14px 16px 6px; }
.kopf svg { width: 1.6em; height: 1.6em; flex: none; }
.kopf h2 { margin: 0; font-size: var(--ha-card-header-font-size, 1.25rem); font-weight: 500; line-height: 1.2; color: var(--ha-card-header-color, var(--primary-text-color)); }
.reiter { display: flex; gap: 6px; padding: 4px 16px 6px; overflow-x: auto; scrollbar-width: none; }
.reiter::-webkit-scrollbar { display: none; }
.reiter button { font: inherit; font-size: .85rem; border: 1px solid var(--divider-color); background: none; color: var(--primary-text-color);
  border-radius: 999px; padding: 0 12px; min-height: 32px; cursor: pointer; white-space: nowrap; transition: background-color .15s, border-color .15s, color .15s; }
.reiter button[aria-pressed="true"] { background: var(--cb-akzent); border-color: var(--cb-akzent); color: var(--text-primary-color, #fff); }
.reiter button:focus-visible, a:focus-visible, input:focus-visible { outline: 2px solid var(--cb-akzent); outline-offset: 2px; }
.liste { padding: 6px 16px 16px; }
.beitrag { margin: 0 0 1.1em; display: flex; gap: 12px; align-items: flex-start; }
.beitrag:last-child { margin-bottom: 0; }
.beitrag .text { min-width: 0; flex: 1; }
.beitrag img { width: 96px; aspect-ratio: 16 / 9; object-fit: cover; border-radius: 6px; flex: none; background: var(--secondary-background-color); }
.beitrag a { color: var(--cb-akzent); font-weight: 700; text-decoration: none; line-height: 1.35; }
.beitrag a:hover { text-decoration: underline; }
.art { display: inline-block; font-size: .72rem; font-weight: 600; letter-spacing: .02em; padding: 0 6px; margin-right: 6px; border-radius: 4px;
  line-height: 1.5; vertical-align: 1px; border: 1px solid var(--divider-color); color: var(--secondary-text-color); }
.art.test, .art.bericht { border-color: color-mix(in srgb, var(--cb-akzent) 55%, transparent); color: var(--primary-text-color); }
.beitrag small { display: block; font-size: .8rem; opacity: .7; margin-top: 3px; line-height: 1.4; color: var(--primary-text-color); }
.beitrag.neu { animation: cb-neu .35s ease both; }
@keyframes cb-neu { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: none; } }
.hinweis { padding: 8px 16px 16px; color: var(--secondary-text-color); }
@media (prefers-reduced-motion: reduce) { .beitrag.neu { animation: none; } .reiter button { transition: none; } }
`;

class ComputerBaseCard extends HTMLElement {
  static getConfigForm() {
    const de = document.documentElement.lang?.startsWith("de") !== false;
    return {
      schema: [
        { name: "entities", required: true, selector: { entity: { multiple: true, filter: { integration: "computerbase", domain: "sensor" } } } },
        { name: "titel", selector: { text: {} } },
        { name: "zusammen", selector: { boolean: {} } },
        { name: "schalter", selector: { select: { mode: "dropdown", options: [
          { value: "art", label: TEXTE[de ? "de" : "en"].s_art }, { value: "feed", label: TEXTE[de ? "de" : "en"].s_feed },
        ] } } },
        { type: "grid", name: "", schema: [
          { name: "regler", selector: { boolean: {} } },
          { name: "anzahl_entitaet", selector: { entity: { filter: { domain: ["number", "input_number"] } } } },
          { name: "anzahl", selector: { number: { min: 1, max: 100, mode: "box" } } },
          { name: "teaser", selector: { boolean: {} } },
          { name: "art", selector: { boolean: {} } },
          { name: "bilder", selector: { boolean: {} } },
        ] },
      ],
      computeLabel: (s) => TEXTE[de ? "de" : "en"]["f_" + s.name] ?? s.name,
    };
  }

  static getStubConfig(hass) {
    const vorhanden = ["sensor.computerbase_news", "sensor.computerbase_artikel"].filter((e) => hass.states[e]);
    return { entities: vorhanden.length ? vorhanden : ["sensor.computerbase_news"], zusammen: true, schalter: "art", regler: true, anzahl_entitaet: "number.computerbase_count", teaser: true, art: true };
  }

  setConfig(config) {
    const roh = config.entities ?? (config.entity ? [config.entity] : []);
    if (!Array.isArray(roh)) throw new Error("entities muss eine Liste sein");
    this._config = { zusammen: true, schalter: "art", regler: true, anzahl_entitaet: "number.computerbase_count", anzahl: 10, teaser: true, art: true, bilder: false, ...config, entities: roh };
    if (!this._aktiv || !roh.includes(this._aktiv)) this._aktiv = roh[0];
    this._schluessel = "computerbase-card:" + roh.join(",");
    const gespeichert = speicher.lesen(this._schluessel);
    this._an = new Set(Array.isArray(gespeichert) ? gespeichert.filter((e) => roh.includes(e)) : roh);
    const arten = speicher.lesen(this._schluessel + "|art");
    this._artAn = new Set(Array.isArray(arten) ? arten.filter((a) => ARTEN.includes(a)) : ARTEN);
    this._abdruck = null;
    this._bekannt = null;
    this._zeichne();
  }

  set hass(hass) {
    this._hass = hass;
    const cfg = this._config || { entities: [] };
    const abdruck = [...cfg.entities, cfg.anzahl_entitaet].map((e) => hass.states[e]?.last_updated).join("|") + sprache(hass) + (hass.themes?.darkMode ? "|d" : "");
    if (abdruck === this._abdruck) return;
    this._abdruck = abdruck;
    this._zeichne();
  }

  getCardSize() { return 2 + Math.min(this._anzahl(), 40) * 2; }

  getGridOptions() { return { columns: 12, min_columns: 4, rows: "auto" }; }

  _anzahl() {
    const cfg = this._config || {};
    const zustand = cfg.regler && cfg.anzahl_entitaet ? this._hass?.states[cfg.anzahl_entitaet] : null;
    const n = zustand ? parseInt(zustand.state, 10) : cfg.anzahl;
    return Number.isFinite(n) && n > 0 ? n : 10;
  }

  _nachArt() { return Boolean(this._config?.zusammen) && this._config.schalter !== "feed"; }

  // Arten, für die ein Schalter erscheint: News, Tests und Berichte immer, Downloads nur mit Downloads-Feed
  _artenWahl() {
    const feeds = this._config.entities.map((e) => this._hass?.states[e]?.attributes.feed);
    const downloads = feeds.includes("downloads") || this._config.entities.some(
      (e) => (this._hass?.states[e]?.attributes.entries || []).some((x) => x.art === "download"));
    return ARTEN.filter((a) => a !== "download" || downloads);
  }

  _eintraege(entitaeten, artPasst = () => true) {
    const gesehen = new Set();
    const alle = [];
    for (const id of entitaeten) {
      for (const e of this._hass?.states[id]?.attributes.entries || []) {
        if (!e.link || gesehen.has(e.link)) continue; // derselbe Beitrag in News und Themen-Feed nur einmal
        gesehen.add(e.link);
        if (!artPasst(e.art || "news")) continue;
        const zeit = new Date(e.published);
        if (!Number.isNaN(zeit.getTime())) alle.push({ ...e, zeit });
      }
    }
    return alle.sort((a, b) => b.zeit - a.zeit).slice(0, this._anzahl());
  }

  _zeichne() {
    if (!this._config) return;
    if (!this.shadowRoot) {
      this.attachShadow({ mode: "open" });
      this.shadowRoot.addEventListener("click", (e) => {
        const knopf = e.target.closest("button[data-entity], button[data-art]");
        if (!knopf) return;
        const id = knopf.dataset.entity;
        if (knopf.dataset.art) {
          const a = knopf.dataset.art;
          if (this._artAn.has(a)) this._artAn.delete(a); else this._artAn.add(a);
          speicher.schreiben(this._schluessel + "|art", [...this._artAn]);
        } else if (this._config.zusammen) {
          if (this._an.has(id)) this._an.delete(id); else this._an.add(id);
          speicher.schreiben(this._schluessel, [...this._an]);
        } else {
          this._aktiv = id;
        }
        this._bekannt = null;
        this._zeichne();
      });
      this.shadowRoot.addEventListener("input", (e) => {
        if (e.target.matches("input[type=range]")) this.shadowRoot.querySelector("output").textContent = e.target.value;
      });
      this.shadowRoot.addEventListener("pointerdown", (e) => {
        if (!e.target.matches("input[type=range]")) return;
        this._ziehen = true;
        // Loslassen ohne Wertänderung löst kein „change“ aus: dann hier freigeben, nach einem möglichen „change“.
        const los = () => setTimeout(() => {
          if (!this._ziehen) return;
          this._ziehen = false;
          if (this._verpasst) this._zeichne();
        });
        window.addEventListener("pointerup", los, { once: true });
        window.addEventListener("pointercancel", los, { once: true });
      });
      this.shadowRoot.addEventListener("change", (e) => {
        if (!e.target.matches("input[type=range]")) return;
        this._ziehen = false;
        const ziel = this._config.anzahl_entitaet;
        const bereich = ziel.split(".")[0] === "input_number" ? "input_number" : "number";
        this._hass?.callService(bereich, "set_value", { entity_id: ziel, value: Number(e.target.value) });
      });
    }
    const hass = this._hass;
    const cfg = this._config;
    if (this._ziehen) { this._verpasst = true; return; } // nicht unter dem Finger neu zeichnen
    this._verpasst = false;

    let regler = "";
    const rz = cfg.regler && cfg.anzahl_entitaet ? hass?.states[cfg.anzahl_entitaet] : null;
    if (rz) {
      const min = rz.attributes.min ?? 1, max = rz.attributes.max ?? 40, schritt = rz.attributes.step ?? 1;
      regler = `<div class="regler"><label for="anzahl">${text(hass, "anzahl")}</label>
        <input id="anzahl" type="range" min="${min}" max="${max}" step="${schritt}" value="${maskiere(parseInt(rz.state, 10) || 10)}">
        <output for="anzahl">${maskiere(parseInt(rz.state, 10) || "")}</output></div>`;
    }
    const nachArt = this._nachArt();
    const gedrueckt = (e) => (cfg.zusammen ? this._an.has(e) : e === this._aktiv);
    let reiter = "";
    if (nachArt && cfg.entities.length) {
      const wahl = this._artenWahl(), namen = text(hass, "schalter");
      reiter = `<div class="reiter" role="group">${wahl.map((a) => `<button type="button" data-art="${a}" aria-pressed="${this._artAn.has(a)}">${maskiere(namen[a])}</button>`).join("")}</div>`;
    } else if (cfg.entities.length > 1) {
      reiter = `<div class="reiter" role="group">${cfg.entities.map((e) => `<button type="button" data-entity="${maskiere(e)}" aria-pressed="${gedrueckt(e)}">${maskiere(hass?.states[e]?.attributes.feed_name || e)}</button>`).join("")}</div>`;
    }

    const quellen = nachArt ? cfg.entities : cfg.zusammen ? cfg.entities.filter((e) => this._an.has(e)) : [this._aktiv].filter(Boolean);
    const artenAn = nachArt ? this._artenWahl().filter((a) => this._artAn.has(a)) : null;
    const fehlend = quellen.find((e) => hass && !hass.states[e]);
    let inhalt = "";
    if (!cfg.entities.length) inhalt = `<div class="hinweis">${text(hass, "keine")}</div>`;
    else if (!quellen.length) inhalt = `<div class="hinweis">${text(hass, "aus")}</div>`;
    else if (artenAn && !artenAn.length) inhalt = `<div class="hinweis">${text(hass, "aus_art")}</div>`;
    else if (fehlend) inhalt = `<div class="hinweis">${text(hass, "fehlt")}: ${maskiere(fehlend)}</div>`;
    else if (hass) {
      const eintraege = this._eintraege(quellen, artenAn ? (a) => artenAn.includes(a) : undefined);
      const vorher = this._bekannt;
      this._bekannt = new Set(eintraege.map((e) => e.link));
      const arten = text(hass, "arten");
      inhalt = eintraege.length
        ? `<div class="liste">${eintraege.map((e) => {
            const bild = cfg.bilder && e.bild ? sichereUrl(e.bild) : "";
            return `<div class="beitrag${vorher && !vorher.has(e.link) ? " neu" : ""}"><div class="text">
            ${cfg.art && e.art ? `<span class="art ${maskiere(e.art)}">${maskiere(arten[e.art] || e.art)}</span>` : ""}<a href="${maskiere(sichereUrl(e.link))}" target="_blank" rel="noopener noreferrer">${maskiere(zeitText(e.zeit))} – ${maskiere(e.title)}</a>
            ${cfg.teaser && e.summary ? `<small>${maskiere(kuerzen(e.summary))}</small>` : ""}</div>
            ${bild ? `<img src="${maskiere(bild)}" alt="" loading="lazy" referrerpolicy="no-referrer">` : ""}</div>`;
          }).join("")}</div>`
        : `<div class="hinweis">${text(hass, "leer")}</div>`;
    }
    const einzel = cfg.entities.length === 1 ? hass?.states[cfg.entities[0]] : null;
    const titel = cfg.titel ?? (einzel && !["news", "artikel"].includes(einzel.attributes.feed) ? `${text(hass, "titel")} · ${einzel.attributes.feed_name}` : text(hass, "titel"));
    this.shadowRoot.innerHTML = `<style>${STIL}</style><ha-card>${regler}<div class="kopf">${zeichen(Boolean(this._hass?.themes?.darkMode))}<h2>${maskiere(titel)}</h2></div>${reiter}${inhalt}</ha-card>`;
  }
}

if (!customElements.get("computerbase-card")) {
  customElements.define("computerbase-card", ComputerBaseCard);
  window.customCards = window.customCards || [];
  const de = (document.documentElement.lang || navigator.language || "de").startsWith("de");
  window.customCards.push({ type: "computerbase-card", name: TEXTE[de ? "de" : "en"].name, description: TEXTE[de ? "de" : "en"].beschreibung,
    preview: true, documentationURL: "https://github.com/rony-x2/computerbase-home-assistant" });
  console.info(`%c COMPUTERBASE-KARTE %c ${VERSION} `, `background:${AKZENT};color:#fff;font-weight:600`, "");
}
