/* Sofra kaydı (tansiyon, şeker, hastalık, kilo, öğün) iCloud'a gitmez. esitle.js'ten SONRA yüklenir; dışarıda bırakan ayar index.html'deki ESITLE_HARIC.
   Bu dosya eski sürümlerin iCloud'a koyduğu kopyayı kaldırır. Kurallar:
   - Bu cihazdaki kayıt değiştirilmez. Cihazda kayıt yoksa (yeniden kurulum, yeni telefon) buluttaki önce cihaza yazılır.
     Bulutta başka cihazın farklı kaydı varsa "_sofra-buluttan" içinde bu cihazda saklanır. Yazılamazsa bulut kopyasına dokunulmaz.
   - Anahtar iCloud'dan silinmez: eski sürüm kendi kaydını yeniden yüklerdi. {t, v:null} de yazılmaz: eski sürüm onu "silindi" sayıp cihazdaki
     kaydı silerdi. Zamansız {"v":null} yazılır: eski esitle.js'te undefined ile karşılaştırmaların hepsi yanlıştır; ne siler, ne ezer, ne yükler.
   - Çevrimdışı kalmış eski bir cihaz sonradan yine yükleyebilir: her açılış, dönüş ve iCloud değişikliğinde yeniden bakılır. */
(function () {
  'use strict';
  var A = 'sofra.v1', SAKLA = '_sofra-buluttan', SILINDI = '_sofra-silindi', BOS = '{"v":null}';
  var C = window.Capacitor, P = C && C.isNativePlatform && C.isNativePlatform() ? ((C.Plugins && C.Plugins.Esitle) || (C.isPluginAvailable && C.isPluginAvailable('Esitle') && C.registerPlugin ? C.registerPlugin('Esitle') : null)) : null;
  var LS = window.localStorage, D = {};
  D[A] = BOS;
  function bosalt() { return P.yaz({ degerler: D }); }
  function ozet(v) { var h = 5381; for (var i = 0; i < v.length; i++) h = ((h << 5) + h + v.charCodeAt(i)) | 0; return v.length + ':' + h; }   // esitle.js ile aynı
  // Sofra yalnız açılmış, hiçbir şey girilmemiş
  function kayitsiz(s) {
    try {
      var o = JSON.parse(s), h = o.hlog || {}, g = o.days || {};
      return !o.profile && !(o.weights || []).length && !Object.keys(h).some(function (k) { return (h[k] || []).length; }) && !Object.keys(g).some(function (k) {
        var d = g[k], m = d.meals || {}; return d.water || d.steps || (d.ex || []).length || Object.keys(m).some(function (x) { return (m[x] || []).length; });
      });
    } catch (e) { return false; }
  }
  // Buluttaki değer bu cihazda güvende mi; değilse önce güvene al. false: bulut kopyası yerinde kalsın
  function guvenceyeAl(v) {
    if (LS.getItem(SILINDI)) return true;   // burada "Verilerimi sil" denmiş: başka cihazın kaydı buraya geri gelmez, kendi cihazında durur
    var y = LS.getItem(A);
    if (y === v || (y != null && LS.getItem(A + '·h') === ozet(v))) return true;   // aynısı ya da bu cihazın kendi eski yüklemesi
    if (kayitsiz(v)) return true;
    if (y == null || kayitsiz(y)) {
      LS.setItem(A, v); if (LS.getItem(A) !== v) return false;
      var f = document.querySelector('iframe[src*="sofra"]'); if (f) f.src = f.src;   // açık Sofra ekranı boş haliyle üstüne yazmasın
      return true;
    }
    var l = []; try { l = JSON.parse(LS.getItem(SAKLA) || '[]'); } catch (e) {}
    if (l.indexOf(v) < 0) { l.push(v); LS.setItem(SAKLA, JSON.stringify(l)); }
    return true;
  }
  function bak() {
    return P.oku({ anahtarlar: [A] }).then(function (r) {
      var b = r && r.degerler && r.degerler[A], v;
      if (!b || b === BOS) return;
      try { v = JSON.parse(b).v; } catch (e) { return; }
      if (typeof v !== 'string' || guvenceyeAl(v)) return bosalt();
    }).catch(function () { /* bulut kopyası durur, sonraki açılışta yeniden denenir */ });
  }
  // "Verilerimi sil" (js/rehber.js): yerel depo temizlendikten sonra
  window.SAGLIK_CIHAZDA = { silindi: function () { LS.setItem(SILINDI, '1'); return P ? bosalt() : Promise.resolve(); } };
  if (!P) return;
  bak();
  P.addListener('degisti', bak);
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible') bak(); });
})();
