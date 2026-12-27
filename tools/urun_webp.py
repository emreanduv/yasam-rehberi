"""urun_modelleri.py çıktısını Saat Vitrini için hazırlar (uygulama ve mağaza kareleri): ürüne göre kırpar, gölgeyi kenarda söndürür, 640 px WebP yapar.
  python3 tools/urun_webp.py <PNG klasörü>     (Pillow ve numpy ister; çıktı saat-vitrini/www/urunler)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
CIK = Path(__file__).resolve().parent.parent / 'saat-vitrini/www/urunler'; CIK.mkdir(parents=True, exist_ok=True)
for y in sorted(Path(sys.argv[1]).glob('*.png')):
    m = Image.open(y).convert('RGBA'); a = np.asarray(m)[..., 3]; ys, xs = np.where(a > 235); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    b = max(x1 - x0, y1 - y0) * 1.12; ox, oy = (x0 + x1) / 2, (y0 + y1) / 2; m = m.transform((640, 640), Image.EXTENT, (ox - b / 2, oy - b / 2, ox + b / 2, oy + b / 2), Image.BICUBIC)
    d = np.asarray(m).copy(); g = np.minimum(np.arange(640), np.arange(640)[::-1]); k = np.clip(np.minimum.outer(g, g) / 90, 0, 1); al = d[..., 3].astype(float); d[..., 3] = np.where(al > 235, al, al * k * k * (3 - 2 * k)); Image.fromarray(d).save(CIK / f'{y.stem}.webp', quality=88, method=6)
print(len(list(CIK.glob('*.webp'))), 'görsel')
