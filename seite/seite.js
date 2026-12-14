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
   Die Beiträge sind ausgedacht; Regler und Feed-Schalter arbeiten wie im Dashboard. */
(() => {
  const karte = document.querySelector('computerbase-card[data-demo]');
  if (!karte) return;
  let daten = [];
  try { daten = JSON.parse(document.getElementById('demo-daten').textContent || '[]'); } catch {}
  const jetzt = Date.now();
  const eintraege = (feed) => daten.map((d, i) => ({ ...d, i })).filter((d) => d.feed === feed).map((d) => ({
    title: d.titel, link: '#karte-' + d.i, summary: d.text, art: d.art, published: new Date(jetzt - d.vor * 60000).toUTCString(),
  }));
  const news = eintraege('news'), artikel = eintraege('artikel');
  let anzahl = 5, takt = 0;
  const zustand = () => ({
    states: {
      'sensor.computerbase_news': { entity_id: 'sensor.computerbase_news', state: String(news.length), last_updated: 'a', attributes: { feed: 'news', feed_name: 'News', entries: news } },
      'sensor.computerbase_artikel': { entity_id: 'sensor.computerbase_artikel', state: String(artikel.length), last_updated: 'a', attributes: { feed: 'artikel', feed_name: 'Tests & Berichte', entries: artikel } },
      'number.computerbase_count': { entity_id: 'number.computerbase_count', state: String(anzahl), last_updated: String(++takt), attributes: { min: 1, max: 10, step: 1 } },
    },
    locale: { language: 'de' }, language: 'de',
    callService: (bereich, dienst, d) => { if (dienst === 'set_value') { anzahl = Number(d.value); karte.hass = zustand(); } return Promise.resolve(); },
  });
  customElements.whenDefined('computerbase-card').then(() => {
    karte.setConfig({ entities: ['sensor.computerbase_news', 'sensor.computerbase_artikel'], regler: true, anzahl_entitaet: 'number.computerbase_count', teaser: true });
    karte.hass = zustand();
  });
})();
