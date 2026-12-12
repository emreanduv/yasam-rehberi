#!/usr/bin/env bash
# İkinci okuyuş ezan sesi: ElevenLabs ses dönüştürme çıktısını (MP3) bildirim sesine çevirir.
# Kullanım: araclar/ezan2-hazirla.sh <elevenlabs-cikti.mp3>  (SURE/KAPANIS ile kesim noktası; 29 sn = iOS 30 sn sınırı, cümle arası sessizlikte)
set -euo pipefail
G="$1"; K="$(cd "$(dirname "$0")/.." && pwd)"
F="atrim=start=0:duration=${SURE:-29.0},asetpts=N/SR/TB,loudnorm=I=-16:TP=-1.5,afade=t=in:d=0.05,afade=t=out:st=${KAPANIS:-28.4}:d=0.6"
ffmpeg -loglevel error -y -i "$G" -af "$F" -ac 1 -ar 44100 -c:a adpcm_ima_qt -f caf "$K/ios/App/App/ezan2.caf"
ffmpeg -loglevel error -y -i "$G" -af "$F" -ac 1 -ar 44100 -c:a libvorbis -q:a 4 "$K/android/app/src/main/res/raw/ezan2.ogg"
ls -la "$K/ios/App/App/ezan2.caf" "$K/android/app/src/main/res/raw/ezan2.ogg"
