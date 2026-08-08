# infrai.py — tiny Infrai REST helper. No SDK to install; one Bearer key for everything.
import os
import requests
from types import SimpleNamespace

BASE = "https://api.infrai.cc"
# Get a key at https://infrai.cc, then: export INFRAI_API_KEY=...
KEY = os.environ["INFRAI_API_KEY"]


def call(method: str, path: str, payload: dict | None = None) -> dict:
    # Storage carries bucket/key in the path; the verb varies (op picks PUT vs GET).
    r = requests.request(
        method, f"{BASE}{path}", json=payload,
        headers={"Authorization": f"Bearer {KEY}"}, timeout=30,
    )
    body = r.json()  # { ok, data, error, metadata }
    if not body.get("ok"):
        err = body.get("error") or {}
        raise RuntimeError(f"{err.get('code')}: {err.get('hint') or err.get('message')}")
    return body.get("data", {})


# One namespace entry, matching the S3 call we replace: sign an object operation.
# bucket + key are path segments; op says PUT vs GET.
storage = SimpleNamespace(
    bucket=SimpleNamespace(
        create=lambda name: call("POST", "/v1/storage/bucket/create", {"name": name}),
        get=lambda name: call("GET", f"/v1/storage/bucket/get/{name}"),
        delete=lambda name: call("DELETE", f"/v1/storage/bucket/delete/{name}"),
    ),
    object=SimpleNamespace(
        presign=lambda bucket, key, **kw: call("POST", f"/v1/storage/object/presign/{bucket}/{key}", kw),
    ),
)
