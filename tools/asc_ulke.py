"""App Store'da uygulamanın hangi ülkelerde satışta olduğunu raporlar, istenen ülkeleri açar. Bir Mr. Anduv! yapımıdır.

Kullanım: python tools/asc_ulke.py <bundle_id> [ÜLKE,ÜLKE,...|HEPSI]   (ör. com.anduv.yasamrehberi USA)
Ülke kodları App Store territory kodlarıdır (USA, GBR, DEU...). Ülke verilmezse yalnız rapor eder; hiçbir ülkeyi kapatmaz.
Ortam: ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_PATH (.p8)
"""
import os, sys, time
import jwt, requests

API = "https://api.appstoreconnect.apple.com/"
S = requests.Session()


def token():
    key = open(os.environ["ASC_KEY_PATH"]).read()
    now = int(time.time())
    return jwt.encode({"iss": os.environ["ASC_ISSUER_ID"], "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"},
                      key, algorithm="ES256", headers={"kid": os.environ["ASC_KEY_ID"], "typ": "JWT"})


def api(method, path, **kw):
    S.headers["Authorization"] = "Bearer " + token()
    r = S.request(method, path if path.startswith("http") else API + path, timeout=120, **kw)
    if r.status_code >= 400:
        print(f"::warning::{method} {path} → {r.status_code} {r.text[:600]}")
        return None
    return r.json() if r.content else {}


def main(bundle, istek):
    app = api("GET", "v1/apps", params={"filter[bundleId]": bundle})["data"][0]
    print("uygulama:", app["attributes"]["name"], app["id"])
    av = api("GET", f"v1/apps/{app['id']}/appAvailabilityV2")
    if not av:
        print("::error::erişilebilirlik bilgisi alınamadı"); sys.exit(1)
    url, satirlar = f"v2/appAvailabilities/{av['data']['id']}/territoryAvailabilities?limit=200&include=territory", []
    while url:
        d = api("GET", url)
        if not d: break
        satirlar += d["data"]
        url = d.get("links", {}).get("next")
    kod = lambda x: x["relationships"]["territory"]["data"]["id"]
    acik = sorted(kod(x) for x in satirlar if x["attributes"].get("available"))
    kapali = sorted(kod(x) for x in satirlar if not x["attributes"].get("available"))
    print(f"satışta: {len(acik)} ülke · kapalı: {len(kapali)} → {','.join(kapali) or '-'}")
    if not istek:
        return
    hedef = set(kapali) if istek.upper() == "HEPSI" else {k.strip().upper() for k in istek.split(",") if k.strip()}
    for x in satirlar:
        if kod(x) in hedef and not x["attributes"].get("available"):
            r = api("PATCH", f"v1/territoryAvailabilities/{x['id']}",
                    json={"data": {"type": "territoryAvailabilities", "id": x["id"], "attributes": {"available": True}}})
            print(("açıldı: " if r is not None else "açılamadı: ") + kod(x))
    eksik = hedef - {kod(x) for x in satirlar}
    if eksik:
        print("listede olmayan ülke kodu:", ",".join(sorted(eksik)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "")
