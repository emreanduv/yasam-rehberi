"""Gün adları iki dilde: İmsakiye çizelgesi ve Saat'in hatırlatıcı düzenleyicisi. Çevrilmiş yazı yeniden çevrilmemeli
("Pz" → "Su" → "Water", "Ct" → "Sa" → "Tu" olmuştu). Kullanım: python3 test/gunler.py (8765'te sunucu yoksa kendisi açar)"""
import datetime, sys
sys.argv = sys.argv[:1]
from kontrast import sunucu, sayfa, git, modul, dokun
from playwright.sync_api import sync_playwright
KISA = {"tr": ["Pz", "Pt", "Sa", "Ça", "Pe", "Cu", "Ct"], "en": ["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"]}   # pazardan başlar
UC = {"tr": ["Paz", "Pzt", "Sal", "Çar", "Per", "Cum", "Cmt"], "en": ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]}
OKU = "() => [...document.querySelectorAll('table.ims tbody tr td:first-child')].map(e => e.childNodes[1].nodeValue.trim())"
BAS = datetime.date(2026, 12, 24); beklenen = lambda d: [KISA[d][(BAS + datetime.timedelta(i)).isoweekday() % 7] for i in range(30)]

sunucu()
with sync_playwright() as p:
    b = p.chromium.launch()
    for dil in ("tr", "en"):
        ctx, pg = sayfa(b, "aydinlik", (390, 844))
        pg.evaluate("d => localStorage.setItem('mranduv.dil', d)", dil); pg.reload(); pg.wait_for_selector(".nav a"); pg.wait_for_timeout(800)
        git(pg, "imsakiye"); assert pg.evaluate(OKU) == beklenen(dil), (dil, pg.evaluate(OKU))
        # aynı düğümler yerinden oynatılınca da çeviri bozulmamalı
        pg.evaluate("() => { const t = document.querySelector('table.ims'), k = t.parentElement; for (let i = 0; i < 3; i++) { t.remove(); k.appendChild(t); } }"); pg.wait_for_timeout(200)
        assert pg.evaluate(OKU) == beklenen(dil), (dil, "taşınınca", pg.evaluate(OKU))
        # uygulama aynı düğüme yeni Türkçe yazı koyarsa yine çevrilir; özellikler de öyle
        d = pg.evaluate("""async () => { const bek = () => new Promise((r) => setTimeout(r, 60)), e = document.createElement('p'), y = [], oku = () => y.push(e.firstChild.nodeValue, e.title);
          e.textContent = 'Pz'; e.title = 'Ct'; document.body.appendChild(e); await bek(); oku(); e.firstChild.nodeValue = 'Su'.concat(' '); e.title = 'Pt'; await bek(); oku(); e.remove(); return y; }""")
        assert d == (["Pz", "Ct", "Su ", "Pt"] if dil == "tr" else ["Su", "Sa", "Water ", "Mo"]), (dil, d)
        f = modul(pg, "saat"); f.evaluate("go('hatir')"); dokun(f, "#types [data-new=water]")
        g = f.evaluate("() => Object.fromEntries([...document.querySelectorAll('.ov [data-day]')].map(e => [e.dataset.day, e.textContent]))")
        assert [g[str(i)] for i in range(7)] == UC[dil], (dil, g)
        print(dil, "yedi gün doğru:", *KISA[dil]); ctx.close()
    b.close()
print("gün adları: sorun yok")
