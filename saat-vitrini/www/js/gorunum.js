/* Görünüm: Tema (Sistem / Aydınlık / Koyu) ve Dil (Türkçe / English). Saat Vitrini ve Fırsat Vitrini ortak dosyası:
   uygulamalar bu dosyanın kopyasını www/js/gorunum.js olarak taşır.
   - <head> içinde, dil.js'ten sonra yüklenir: tema ilk çizimden önce kurulur, açılışta beyaz parlama olmaz.
   - Dil dil.js'in kaydındadır (mranduv.dil), tema mranduv.gorunum'da; ikisi de yalnız bu cihazda durur, "Verilerimi sil" ikisini de siler.
   - Bilgi sekmesinde "Genel" kutusu: seçim taslağa girer, "Değişiklikleri kaydet" ile uygulanır; kaydetmeden çıkarken sorulur.
   Bir Mr. Anduv! yapımıdır. */
(() => {
  'use strict';
  const KOK = document.documentElement, KT = 'mranduv.gorunum', KD = 'mranduv.dil', DON = 'gorunum.don';
  const EN = window.DIL?.kod === 'en', T = (tr, en) => EN ? en : tr;
  const oku = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const yaz = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  const sistem = window.matchMedia?.('(prefers-color-scheme: dark)');
  const TEMALAR = ['sistem', 'aydinlik', 'koyu'];
  let tema = oku(KT); if (!TEMALAR.includes(tema)) tema = 'sistem';
  const koyuMu = (t) => t === 'koyu' || (t === 'sistem' && !!sistem?.matches);
  function uygula() {
    const k = koyuMu(tema);
    if (k) KOK.setAttribute('data-tema', 'koyu'); else KOK.removeAttribute('data-tema');
    KOK.style.colorScheme = k ? 'dark' : 'light';
  }
  KOK.lang = EN ? 'en' : 'tr';
  uygula();
  sistem?.addEventListener?.('change', () => { uygula(); if (!degisen().length) tazele(); });

  // sayfadaki sabit yazılar: <span data-en="Offers">Fırsatlar</span>
  function sayfa() { if (EN) document.querySelectorAll('[data-en]').forEach((e) => { e.innerHTML = e.dataset.en; }); }

  /* ── Genel kutusu ── */
  const $ = (s) => document.querySelector(s);
  const suanki = () => ({ dil: EN ? 'en' : 'tr', tema });
  let taslak = suanki(), hedef = null;
  const degisen = () => Object.keys(taslak).filter((k) => taslak[k] !== suanki()[k]);
  const satir = (k, b, acik, sec) => `<div class="g-satir${taslak[k] !== suanki()[k] ? ' degisti' : ''}"><span><b>${b}</b><small>${acik}</small></span>
    <span class="g-hap" role="group" aria-label="${b}">${sec.map(([v, ad]) => `<button data-g="${k}" data-v="${v}" aria-pressed="${taslak[k] === v}"${k === 'dil' ? ` lang="${v}"` : ''}>${ad}</button>`).join('')}</span></div>`;
  function kutu() {
    const n = degisen().length, koyu = !!sistem?.matches;
    return `<div class="bilgi-kutu g-kutu"><h4>⚙️ ${T('Genel', 'General')}</h4>
      ${satir('dil', T('Dil', 'Language'), T('Uygulamanın yazıları. Ürün ve kampanya yazıları kaynağındaki gibi Türkçe kalır.', 'The text of the app. Product and offer texts stay in Turkish, as in their source.'), [['tr', 'Türkçe'], ['en', 'English']])}
      ${satir('tema', T('Tema', 'Theme'), T('Sistem, cihazının açık ya da koyu ayarını izler.', 'System follows the light or dark setting of your device.'), [['sistem', T('Sistem', 'System') + (taslak.tema === 'sistem' ? ` (${koyu ? T('Koyu', 'Dark') : T('Aydınlık', 'Light')})` : '')], ['aydinlik', T('Aydınlık', 'Light')], ['koyu', T('Koyu', 'Dark')]])}
      <div class="g-alt${n ? ' var' : ''}"><span role="status">${n ? T(`${n} değişiklik kaydedilmedi`, `${n} unsaved change${n === 1 ? '' : 's'}`) : T('Kaydedilmemiş değişiklik yok', 'No unsaved changes')}</span>
        <button class="btn sec" data-gis="vazgec"${n ? '' : ' disabled'}>${T('Vazgeç', 'Discard')}</button><button class="btn" data-gis="kaydet"${n ? '' : ' disabled'}>✔ ${T('Değişiklikleri kaydet', 'Save changes')}</button></div></div>`;
  }
  const bilgide = () => $('#tabbar button.on')?.dataset.s === 'bilgi';
  function ekle() {
    const ek = $('#ekran'); if (!ek || !bilgide() || ek.querySelector('.g-kutu')) return;
    ek.insertAdjacentHTML('afterbegin', kutu());
  }
  function tazele() { const k = $('.g-kutu'); if (k) k.outerHTML = kutu(); }
  const toast = (m) => { const t = $('#toast'); if (!t) return; t.textContent = m; t.hidden = false; clearTimeout(t._g); t._g = setTimeout(() => (t.hidden = true), 2400); };

  function kaydet(don) {
    const d = degisen(); if (!d.length) return;
    tema = taslak.tema; yaz(KT, tema); uygula();
    if (d.includes('dil')) {   // yazıların hepsi yeni dilde baştan kurulsun; dönüşte kalınan sekme açılır
      yaz(KD, taslak.dil);
      try { sessionStorage.setItem(DON, don || 'bilgi'); } catch (e) {}
      location.reload(); return;
    }
    tazele(); toast(T('✔ Ayarlar kaydedildi', '✔ Settings saved'));
  }
  function sor(s) {
    hedef = s;
    $('#sheetIn').innerHTML = `<div class="s-bas"><h2>${T('Değişiklikler kaydedilmedi', 'Your changes are not saved')}</h2><button data-kapat aria-label="${T('Kapat', 'Close')}">✕</button></div>
      <div class="d-in"><p>${T('Bu ekrandan çıkmadan önce kaydedelim mi?', 'Shall we save them before you leave this screen?')}</p><div class="d-btn"><button class="btn" data-gis="cik-kaydet">✔ ${T('Kaydet', 'Save')}</button><button class="btn sec" data-gis="cik">${T('Kaydetmeden çık', "Don't save")}</button></div></div>`;
    $('#sheet').hidden = false; $('[data-gis="cik-kaydet"]').focus();
  }
  const git = (s) => { $('#sheet').hidden = true; $(`#tabbar [data-s="${s}"]`)?.click(); };

  document.addEventListener('click', (e) => {
    const sekme = e.target.closest('#tabbar button');
    if (sekme) { if (bilgide() && sekme.dataset.s !== 'bilgi' && degisen().length) { e.preventDefault(); e.stopImmediatePropagation(); sor(sekme.dataset.s); } return; }
    const g = e.target.closest('[data-g]');
    if (g) { e.stopPropagation(); const { g: k, v } = g.dataset; taslak[k] = v; tazele(); $(`.g-kutu [data-g="${k}"][data-v="${v}"]`)?.focus({ preventScroll: true }); return; }
    const b = e.target.closest('[data-gis]'); if (!b) return;
    e.stopPropagation();
    const is = b.dataset.gis;
    if (is === 'kaydet') kaydet();
    else if (is === 'vazgec') { taslak = suanki(); tazele(); }
    else if (is === 'cik-kaydet') { const s = hedef; kaydet(s); if (!degisen().length) git(s); }
    else if (is === 'cik') { taslak = suanki(); git(hedef); }
  }, true);

  function basla() {
    const ek = $('#ekran'); if (!ek) return;
    new MutationObserver(ekle).observe(ek, { childList: true });
    ekle();
    let don = null; try { don = sessionStorage.getItem(DON); sessionStorage.removeItem(DON); } catch (e) {}
    if (don) { if (!$(`#tabbar [data-s="${don}"]`)?.classList.contains('on')) git(don); toast(T('✔ Ayarlar kaydedildi', '✔ Settings saved')); }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', basla); else basla();
  window.Gorunum = { sayfa };
})();
