"""
relay.py — клієнт публічного «дзеркала» (за замовчуванням jsonblob.com).
Дзеркало — це спільна точка в вебі, куди Alice кладе океан шуму, а Bob його забирає
з будь-якої мережі (телефон 4G, Wi-Fi, інший континент). Веб = спільне середовище.

API дзеркала (сумісне з jsonblob):
    POST  {base}          + JSON  -> 201, заголовок Location = {base}/{id}
    GET   {base}/{id}             -> JSON
    PUT   {base}/{id}     + JSON  -> 200

--relay дозволяє підмінити базовий URL (напр. на локальний мок для тестів).
"""
import json
import urllib.request

DEFAULT_RELAY = "https://jsonblob.com/api/jsonBlob"
_HDRS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "CovertResearch/1.0",
}


def create(payload: dict, base: str = DEFAULT_RELAY) -> str:
    """POST -> повертає id створеного blob."""
    req = urllib.request.Request(base, data=_enc(payload), headers=_HDRS, method="POST")
    with urllib.request.urlopen(req) as r:
        loc = r.getheader("Location") or ""
    return loc.rstrip("/").split("/")[-1]


def put(blob_id: str, payload: dict, base: str = DEFAULT_RELAY) -> None:
    """PUT — перезаписати вміст blob."""
    req = urllib.request.Request(f"{base}/{blob_id}", data=_enc(payload),
                                 headers=_HDRS, method="PUT")
    urllib.request.urlopen(req).read()


def get(blob_id: str, base: str = DEFAULT_RELAY) -> dict:
    """GET — забрати вміст blob."""
    req = urllib.request.Request(f"{base}/{blob_id}", headers=_HDRS)
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


def _enc(payload: dict) -> bytes:
    return json.dumps(payload).encode("utf-8")
