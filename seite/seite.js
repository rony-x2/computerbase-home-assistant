/* ComputerBase für Home Assistant – Kopieren, Menü, Vorführung der Karte */
for (const b of document.querySelectorAll('[data-kopie]')) {
  b.addEventListener('click', async () => {
    const t = document.getElementById(b.dataset.kopie)?.textContent ?? '';
    const vorher = b.dataset.vorher ??= b.textContent;
    try { await navigator.clipboard.writeText(t); b.textContent = 'Kopiert'; setTimeout(() => { b.textContent = vorher; }, 1800); } catch {}
  });
}

// Menü auf dem Smartphone
(() => {
  const kopf = document.querySelector('.kopf'), knopf = kopf?.querySelector('.menue-knopf');
  if (!knopf) return;
  const setze = (auf) => { kopf.classList.toggle('offen', auf); knopf.setAttribute('aria-expanded', String(auf)); };
  knopf.addEventListener('click', () => {
    const auf = !kopf.classList.contains('offen');
    setze(auf);
    if (auf) kopf.querySelector('nav a')?.focus({ preventScroll: true });
  });
  kopf.querySelectorAll('nav a').forEach((a) => a.addEventListener('click', () => setze(false)));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && kopf.classList.contains('offen')) { setze(false); knopf.focus(); } });
  document.addEventListener('click', (e) => { if (!kopf.contains(e.target)) setze(false); });
})();

/* Vorführung: die echte Karte der Integration mit einem nachgebildeten Home-Assistant-Zustand.
   Die Beiträge sind ein Abzug der Feeds „News“, „Tests & Berichte“ und „Downloads“; Regler und Schalter
   arbeiten wie im Dashboard. */
(() => {
  const karte = document.querySelector('computerbase-card[data-demo]');
  if (!karte) return;
  let daten = {};
  try { daten = JSON.parse(document.getElementById('demo-daten').textContent || '{}'); } catch {}
  const eintraege = (feed) => (daten[feed] || []).map((d) => ({
    title: d.titel, link: d.link, summary: d.text, art: d.art, published: d.zeit ? new Date(d.zeit).toUTCString() : undefined,
  }));
  const news = eintraege('news'), artikel = eintraege('artikel'), downloads = eintraege('downloads');
  let anzahl = 5, takt = 0;
  const zustand = () => ({
    states: {
      'sensor.computerbase_news': { entity_id: 'sensor.computerbase_news', state: String(news.length), last_updated: 'a', attributes: { feed: 'news', feed_name: 'News', entries: news } },
      'sensor.computerbase_artikel': { entity_id: 'sensor.computerbase_artikel', state: String(artikel.length), last_updated: 'a', attributes: { feed: 'artikel', feed_name: 'Tests & Berichte', entries: artikel } },
      'sensor.computerbase_downloads': { entity_id: 'sensor.computerbase_downloads', state: String(downloads.length), last_updated: 'a', attributes: { feed: 'downloads', feed_name: 'Downloads', entries: downloads } },
      'number.computerbase_count': { entity_id: 'number.computerbase_count', state: String(anzahl), last_updated: String(++takt), attributes: { min: 1, max: 10, step: 1 } },
    },
    locale: { language: 'de' }, language: 'de',
    callService: (bereich, dienst, d) => { if (dienst === 'set_value') { anzahl = Number(d.value); karte.hass = zustand(); } return Promise.resolve(); },
  });
  customElements.whenDefined('computerbase-card').then(() => {
    karte.setConfig({ entities: ['sensor.computerbase_news', 'sensor.computerbase_artikel', 'sensor.computerbase_downloads'], regler: true, anzahl_entitaet: 'number.computerbase_count', teaser: true });
    karte.hass = zustand();
  });
})();
