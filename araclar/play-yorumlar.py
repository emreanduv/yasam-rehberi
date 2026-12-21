"""Google Play kullanıcı yorumları (son ~7 gün, API'nin verdiği kadar). Anahtarsız giriş (play-yukle.yml ile aynı)."""
import os, google.auth, requests
from google.auth.transport.requests import Request
k, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/androidpublisher"]); k.refresh(Request())
r = requests.get(f"https://androidpublisher.googleapis.com/androidpublisher/v3/applications/{os.environ['PAKET']}/reviews",
                 headers={"Authorization": f"Bearer {k.token}"}, params={"maxResults": 100, "translationLanguage": "tr"}, timeout=60)
print("durum", r.status_code)
for x in r.json().get("reviews", []) if r.ok else []:
    for c in x.get("comments", []):
        u = c.get("userComment")
        if u:
            print(f"YORUM ★{u.get('starRating')} {u.get('appVersionName','?')} Android {u.get('androidOsVersion','?')} {u.get('device','')} :: {u.get('text','').strip()}")
if not r.ok: print(r.text[:500])
