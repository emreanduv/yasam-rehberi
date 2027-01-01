#!/usr/bin/env python3
"""Arapça metni kaynak/ altındaki Tanzil dosyasından www/data/core.json'a yazar.

Metin tek harfi değişmeden kullanılır (Tanzil koşulu): dönüşüm yok, dosyanın özeti sabit.
Yeni Tanzil sürümü elle alınır: dosya konur, FARK çıktısı bir insanca okunur, OZET elle değişir.

    python3 tools/arapca_tanzil.py 2:181 5:31 …   → yalnız bu ayetler değişecekse core.json'u yeniler
Fark listeden bir ayet bile ayrıysa hiçbir şey yazılmaz. 1.1'e geçişte liste: 2:181 5:31 8:6 13:37 17:32 39:56.
İndirme: tanzil.net/download · Simple Plain, durak + secde + hizb işaretleri açık, uzatma (tatweel) kapalı, "text with aya numbers".
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
DOSYA = KOK / "kaynak" / "tanzil-simple-plain-1.1.txt"
OZET = "40ae884b8d3c548acaec22a7b6ce1d70b7d7b351099ea6ed9a161feffd73d3a6"


def oku() -> tuple[list[tuple[int, int]], list[str], str]:
    """(sure, ayet) listesi, ayetler, telif notu"""
    ham = DOSYA.read_bytes()
    if hashlib.sha256(ham).hexdigest() != OZET:
        raise SystemExit("Tanzil dosyasının özeti tutmuyor; metin alınmadı.")
    refs, ayet, notlar = [], [], []
    for satir in ham.decode("utf-8").split("\n"):
        if satir.startswith("#"):
            notlar.append(satir.lstrip("#").strip(" ="))
        elif satir.strip():
            s, a, metin = satir.split("|", 2)
            refs.append((int(s), int(a)))
            ayet.append(metin)
    if len(ayet) != 6236 or refs[-1][0] != 114:
        raise SystemExit("Sure ya da ayet sayısı tutmuyor; metin alınmadı.")
    return refs, ayet, "\n".join(notlar).strip()


def main() -> None:
    yol = KOK / "www" / "data" / "core.json"
    core = json.loads(yol.read_text(encoding="utf-8"))
    refs, ayet, telif = oku()
    if [list(r) for r in refs] != core["refs"]:
        raise SystemExit("Ayet sırası core.json ile aynı değil.")
    fark = [f"{s}:{a}" for (s, a), y, e in zip(refs, ayet, core["arabic"]) if y != e]
    if fark and fark != sys.argv[1:]:
        raise SystemExit(f"Beklenmeyen fark, yazılmadı: {len(fark)} ayet ({' '.join(fark[:12])}…)")
    core["arabic"] = ayet
    core["meta"]["arabic_notice"] = telif
    yol.write_text(json.dumps(core, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(ayet)} ayet; değişen {len(fark)}: {' '.join(fark)}")


if __name__ == "__main__":
    main()
