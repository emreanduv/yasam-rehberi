/* Sofra kaydı (tansiyon, şeker, hastalık, kilo, öğün) iCloud'a gitmez. esitle.js'ten SONRA yüklenir; dışarıda bırakan ayar index.html'deki ESITLE_HARIC.
   Bu dosya eski sürümlerin iCloud'a koyduğu kopyayı cihaza alır, sonra buluttan kaldırır. Kurallar:
   - Alma: cihazda kayıt yoksa buluttaki alınır, varsa her zaman sormadan birleştirilir (birles); biri öbürünün yerine geçmez.
   - Kaldırma ASLA okunduğu açılışta yapılmaz: diske yazılmadan kapanmış ya da iCloud'un bayat kopyası okunmuş olabilir. İçindekilerin
     hepsi bu cihazda bulunduktan sonra üç açılış ve en az 24 saat geçmeli (onayla), sonra 15 sn arayla iki okuyuş aynı olmalı. Arada bulut
     değişirse, giriş eksik çıkarsa, çevrimdışı kalınırsa ya da saat geri giderse baştan sayılır.
   - Anahtar iCloud'dan silinmez: eski sürüm kendi kaydını yeniden yüklerdi. {t: sayı, v: null} de yazılmaz: eski sürüm "silindi" sayıp cihazdaki
     kaydı silerdi. Sayı olmayan "t" ile yazılır (esitle.js v2 ile aynı işaret). v'si null olan hiçbir değere dokunulmaz: iki betik birbirini ezmez.
   - Çevrimdışı kalmış eski bir cihaz sonradan yine yükleyebilir: her açılış, dönüş ve iCloud değişikliğinde yeniden bakılır. */
(function () {
  'use strict';
  var A = 'sofra.v1', FOTO = '_sofra-foto.v1', SAKLA = '_sofra-buluttan', SILINDI = '_sofra-silindi', ALINDI = '_sofra-bulut', BOS = '{"t":"-","v":null,"haric":1}';
  var C = window.Capacitor, P = C && C.isNativePlatform && C.isNativePlatform() ? ((C.Plugins && C.Plugins.Esitle) || (C.isPluginAvailable && C.isPluginAvailable('Esitle') && C.registerPlugin ? C.registerPlugin('Esitle') : null)) : null;
  var LS = window.localStorage, D = {}, bekleyen = 0, ACILIS;
  D[A] = BOS;
  // Uygulamanın bu açılışı: sayfa yenilenince aynı kalır, uygulama kapanınca değişir
  try { ACILIS = sessionStorage.getItem('_sofra-acilis'); if (!ACILIS) sessionStorage.setItem('_sofra-acilis', ACILIS = Date.now().toString(36) + Math.random().toString(36).slice(2, 8)); } catch (e) { ACILIS = null; }
  function bosalt() { return P.yaz({ degerler: D }); }
  function ozet(v) { if (v == null) return 'yok'; var h = 5381; for (var i = 0; i < v.length; i++) h = ((h << 5) + h + v.charCodeAt(i)) | 0; return v.length + ':' + h; }   // esitle.js ile aynı
  function nesne(s) { try { var o = JSON.parse(s); return o && typeof o === 'object' && !Array.isArray(o) ? o : null; } catch (e) { return null; } }
  function koy(k, v) { try { LS.setItem(k, v); } catch (e) { return false; } return LS.getItem(k) === v; }
  function dizi(x) { return Array.isArray(x) ? x : []; }
  // Alan sırasından bağımsız metin: iki girişin içeriği aynı mı
  function duz(x) { return x && typeof x === 'object' ? Array.isArray(x) ? '[' + x.map(duz) + ']' : '{' + Object.keys(x).sort().map(function (k) { return JSON.stringify(k) + ':' + duz(x[k]); }) + '}' : JSON.stringify(x === undefined ? null : x); }

  // ---- Birleştirme: hiçbir giriş düşmez; ayarlar (profil, mod, liste) en yenisinden gelir
  function kimlik(x) { return x && x.id ? 'i' + x.id : duz(x); }
  function kimliksiz(x) { x = Object.assign({}, x); delete x.id; return duz(x); }
  // Aynı giriş (kimliği, yoksa bütün içeriği aynı) bir kez kalır; bir tarafta iki kez girilmişse ikisi de kalır
  function birlik(yeni, eski, anahtar) {
    var say = {}, ek; yeni = dizi(yeni);
    yeni.forEach(function (x) { var a = anahtar(x); say[a] = (say[a] || 0) + 1; });
    ek = dizi(eski).filter(function (x) { var a = anahtar(x); if (say[a]) { say[a]--; return false; } return true; });
    return ek.concat(yeni);
  }
  function doldur(yeni, eski) { var r = Object.assign({}, yeni); for (var k in eski) if (r[k] == null) r[k] = eski[k]; return r; }
  function sirala(l, ad, yon) { return l.map(function (x, i) { return [x, i]; }).sort(function (a, b) { var x = (a[0] || {})[ad], y = (b[0] || {})[ad]; return x < y ? -yon : x > y ? yon : a[1] - b[1]; }).map(function (x) { return x[0]; }); }
  function ml(g) { return dizi(g.wlog).reduce(function (a, w) { return a + (+w.ml || 0); }, 0); }
  function gunBirles(a, b) {
    a = a || {}; b = b || {};                                      // tek tarafta olan gün de aynı biçime girer: karşılaştırma şaşmaz
    var y = (+b.updatedAt || 0) > (+a.updatedAt || 0) ? b : a, e = y === a ? b : a, r = doldur(y, e), m = {};
    [e.meals || {}, y.meals || {}].forEach(function (x) { for (var s in x) m[s] = 1; });
    for (var s in m) m[s] = birlik((y.meals || {})[s], (e.meals || {})[s], kimlik);
    r.meals = m;
    r.ex = birlik(y.ex, e.ex, duz);                                // buradaki id hareketin türüdür, girişin kimliği değil
    r.photos = birlik(y.photos, e.photos, kimlik);
    r.wlog = sirala(birlik(y.wlog, e.wlog, duz), 't', 1);
    r.water = Math.max(0, (+y.water || 0) - ml(y), (+e.water || 0) - ml(e)) + ml(r);   // dökümü tutulmamış su + birleşen döküm
    r.steps = Math.max(+y.steps || 0, +e.steps || 0);
    r.updatedAt = Math.max(+y.updatedAt || 0, +e.updatedAt || 0);
    return r;
  }
  // a bu cihazdaki, b buluttaki. kayip: aynı günün geçersiz kalan tartısı (Sofra günde tek tartı tutar) saklansın diye buraya konur
  function birles(a, b, kayip) {
    var y = (+b.updatedAt || 0) > (+a.updatedAt || 0) ? b : a, e = y === a ? b : a, r = doldur(y, e), k, h = {}, g = {};
    if (!y.profile && e.profile) r.mode = e.mode;
    if (a.full || b.full) r.full = a.full || b.full;               // satın alma hakkı kaybolmaz
    [a.days || {}, b.days || {}].forEach(function (x) { for (var d in x) g[d] = 1; });
    r.days = {}; for (k in g) r.days[k] = gunBirles((a.days || {})[k], (b.days || {})[k]);
    r.weights = sirala(dizi(y.weights).concat(dizi(e.weights).filter(function (w) {
      var ayni = dizi(y.weights).filter(function (x) { return x.d === w.d; });
      if (ayni.length && kayip && !ayni.some(function (x) { return x.kg === w.kg; })) kayip.push(w);
      return !ayni.length;
    })), 'd', 1);
    [e.hlog || {}, y.hlog || {}].forEach(function (x) { for (var t in x) h[t] = 1; });
    for (k in h) h[k] = sirala(birlik((y.hlog || {})[k], (e.hlog || {})[k], k === 'bp' ? kimlik : kimliksiz), 'd', 1);
    r.hlog = h;
    var okundu = {}; dizi(a.inbox).concat(dizi(b.inbox)).forEach(function (x) { if (x && x.read) okundu[kimlik(x)] = 1; });
    r.inbox = sirala(birlik(y.inbox, e.inbox, kimlik).map(function (x) { return x && !x.read && okundu[kimlik(x)] ? Object.assign({}, x, { read: true }) : x; }), 'ts', -1);
    r.updatedAt = Math.max(+y.updatedAt || 0, +e.updatedAt || 0);
    return r;
  }

  // ---- Bu cihazdaki kayıt; öğün fotoğrafları ayrı anahtardadır (moduller/sofra.html yerelYaz ile aynı düzen)
  function yerel(ham) {
    var o = nesne(ham), f = nesne(LS.getItem(FOTO)) || {};
    if (o) for (var k in f) if (o.days && o.days[k]) o.days[k].photos = f[k];
    return o;
  }
  function yaz(o, ham) {
    var f = nesne(LS.getItem(FOTO)) || {}, fotolu = false;
    for (var k in o.days || {}) { var g = o.days[k]; if (g && dizi(g.photos).length) { f[k] = birlik(g.photos, f[k], kimlik); fotolu = true; } }
    if (fotolu && !koy(FOTO, JSON.stringify(f))) return null;
    if (fotolu || !ham) ham = JSON.stringify(o, function (a, v) { return a === 'photos' ? undefined : v; });
    return koy(A, ham) ? ham : null;
  }
  function saklanan() { try { return dizi(JSON.parse(LS.getItem(SAKLA) || '[]')); } catch (e) { return []; } }
  function tarti(l) { return JSON.stringify({ weights: l }); }
  function sakla(v) { var l = saklanan(); if (l.indexOf(v) >= 0) return true; l.push(v); return koy(SAKLA, JSON.stringify(l)); }
  // Sofra yalnız açılmış, hiçbir şey girilmemiş
  function kayitsiz(o) {
    var h = o.hlog || {}, g = o.days || {};
    return !o.profile && !dizi(o.weights).length && !Object.keys(h).some(function (k) { return dizi(h[k]).length; }) && !Object.keys(g).some(function (k) {
      var d = g[k] || {}, m = d.meals || {}; return d.water || d.steps || dizi(d.ex).length || Object.keys(m).some(function (x) { return dizi(m[x]).length; });
    });
  }

  // Buluttaki değerin tamamı bu cihazda mı
  function burada(v) {
    var ham = LS.getItem(A), b = nesne(v), y, i = nesne(LS.getItem(ALINDI)), kayip = [], tam;
    if (!b) return saklanan().indexOf(v) >= 0;
    if (ham == null) return false;
    if (ham === v || LS.getItem(A + '·h') === ozet(v)) return true;             // aynısı ya da bu cihazın kendi eski yüklemesi
    if (i && i.o === ozet(v) && i.once !== ozet(ham)) return true;              // daha önce alındı ve yazıldı; sonradan silinen giriş geri getirilmez
    y = yerel(ham); tam = !!y && duz(birles(y, b, kayip)) === duz(birles(y, y));
    return tam && (!kayip.length || saklanan().indexOf(tarti(kayip)) >= 0);
  }
  function al(v) {
    var ham = LS.getItem(A), b = nesne(v), y = yerel(ham), cerceve = document.querySelector('iframe[src*="sofra"]'), sonuc, kayip = [];
    if (!b) return sakla(v);                                                    // okunamayan kopya: olduğu gibi saklanır
    if (y && cerceve && !kayitsiz(y)) return false;                             // açık Sofra ekranı elindeki kayıtla üstüne yazardı: sonraki dönüşte
    if (ham != null && !y && !sakla(ham)) return false;
    if (!y) {
      sonuc = yaz(b, v);
      if (sonuc == null || !koy(A + '·h', ozet(sonuc))) return false;
    } else {
      sonuc = birles(y, b, kayip);
      if ((kayip.length && !sakla(tarti(kayip))) || yaz(sonuc) == null) return false;
    }
    if (cerceve) cerceve.src = cerceve.src;                                     // boş Sofra ekranı gelen kayıtla açılsın
    return { once: ozet(ham) };
  }
  /* Bulut kopyası (özeti o) cihazda bulundu. true: kaldırılabilir. n: ilk bulunuştan sonraki açılış sayısı; sure: iki bakış arası sürelerin
     toplamı; enb: en uzun iki ara. Bu ikisi sayılmaz: saat yanlışken ileri alınmışsa sıçrama 24 saati doldurmuş gibi göstermesin. */
  function onayla(o) {
    var i = nesne(LS.getItem(ALINDI)), simdi = Date.now(), g;
    if (!i || i.o !== o) i = { o: o, once: '' };
    if (navigator.onLine === false) delete i.n;                                 // çevrimdışıyken okunan kopya bayat olabilir
    else if (i.n == null || !(simdi >= i.son)) { i.n = 0; i.a = ACILIS; i.son = simdi; i.sure = 0; i.enb = [0, 0]; }
    else {
      if (i.a !== ACILIS) { i.a = ACILIS; i.n++; }
      g = simdi - i.son; i.son = simdi; i.sure += g; i.enb = i.enb.concat(g).sort(function (a, b) { return b - a; }).slice(0, 2);
    }
    return koy(ALINDI, JSON.stringify(i)) && !!ACILIS && i.n >= 3 && i.sure - i.enb[0] - i.enb[1] >= 864e5;
  }
  // onceki: 15 sn önce okunan değer (ikinci okuyuş)
  function bak(onceki) {
    return P.oku({ anahtarlar: [A] }).then(function (r) {
      var v = (nesne(r && r.degerler && r.degerler[A]) || {}).v, a;
      if (typeof v !== 'string') return;                                        // yok, boşaltılmış ya da eski sürümde silinmiş
      if (LS.getItem(SILINDI)) return bosalt();                                 // burada silinmiş: başka cihazın kaydı buraya geri gelmez, kendi cihazında durur
      if (!burada(v)) { a = al(v); if (a) koy(ALINDI, JSON.stringify({ o: ozet(v), once: a.once || '' })); return; }
      if (!onayla(ozet(v))) return;
      if (onceki === v) return bosalt();
      if (!bekleyen) bekleyen = setTimeout(function () { bekleyen = 0; bak(v); }, 15000);
    }).catch(function () { /* bulut kopyası durur, sonraki açılışta yeniden denenir */ });
  }
  // "Verilerimi sil" (js/rehber.js, yerel depo temizlendikten sonra) ve Sofra'nın kendi silmesi (moduller/sofra.html)
  window.SAGLIK_CIHAZDA = { silindi: function () { LS.setItem(SILINDI, '1'); [SAKLA, ALINDI].forEach(function (k) { LS.removeItem(k); }); return P ? bosalt() : Promise.resolve(); } };
  if (!P) return;
  bak();
  P.addListener('degisti', function () { bak(); });
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible') bak(); });
})();
