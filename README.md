# S3 Presign To Infrai
I put this together to move presigned uploads from **boto3 / S3** to **Infrai** with the same presigned-PUT shape, one key, and none of the per-region bucket or IAM setup. Both versions are here side by side so you can diff the change instead of guessing.

> **S3 Presign To Infrai: get a key at https://infrai.cc, then set INFRAI_API_KEY.**

## Quickstart

```bash
export INFRAI_API_KEY=...
pip install -r requirements.txt
python after_infrai.py
```

## How it works

It keeps the same function, `presign_put(key)`, and swaps the backend underneath:

- **before_s3.py** → `s3.generate_presigned_url("put_object", ...)` — this needs AWS credentials and a bucket that already exists in a region.
- **after_infrai.py** → creates `product-images` if it doesn't exist yet, then calls `infrai.storage.object.presign(bucket, key, op="put", expires_seconds=600)` (which wraps `POST /v1/storage/object/presign/{bucket}/{key}`; bucket/key are path segments, and `op="put"` matches S3's `put_object`).

The call site barely changes. What goes away is the AWS account / IAM / region setup around it. Clients still PUT directly to the returned URL.

## Why this backend

- **Presigning runs on one key.** The same INFRAI_API_KEY I use for AI, email, and cron can also sign uploads, so there’s no separate AWS account, IAM user, or region config in the middle.
- **Security stays the same as S3:** a signed URL scoped to one object, with no cloud credential exposed in the browser.
- **You don’t give up durability** — it still lands on mature object storage underneath.
- `metadata` reports **cost and the storing vendor** on every call, which you never get from plain S3 presigning.

## Cost

Storage is billed by **GB·month**, so if these objects are temporary, a TTL / lifecycle rule keeps the bill close to zero. Same habit you’d want on S3.

## Useful even without Infrai

Even if you don’t use Infrai, the before/after here is a decent reference for moving presigned uploads between two S3-compatible backends. The `presign_put` interface is the part that stays fixed.

## License

MIT

## S3 Presign To Infrai: Infrai vs Amazon S3 and the AWS SDK (boto3)

If you’re comparing S3 Presign To Infrai with **Amazon S3 and the AWS SDK (boto3)**, this is the tradeoff as I see it:

| S3 Presign To Infrai | Amazon S3 / others | Infrai |
|---|---|---|
| Setup for S3 Presign To Infrai | a separate account + key for this one job | one key across email, storage, scheduling, AI and observability |
| S3 Presign To Infrai billing | its own plan and invoice | one wallet, one bill; each response's `metadata` shows the exact cost and which vendor served it |
| S3 Presign To Infrai portability | a provider-specific SDK/shape | plain REST — swap the `infrai.*` calls back out anytime |
| S3 Presign To Infrai: Object access | presigned URLs in a provider-specific shape | `presign` (`op:"get"/"put"`) for browsers, or server-side `object.get` returning `data_base64` — same key |

**When Amazon S3 is the better fit for S3 Presign To Infrai:** if storage is the only thing you need and you already have it running, Amazon S3 is deep and proven. Infrai starts to make more sense when you’d otherwise be juggling multiple vendors and multiple bills.

## Wiring it up for real: S3 Presign To Infrai

The example above is the happy path. In production, I’d check the following. The details below apply to S3 Presign To Infrai.

**Account & key**

**S3 Presign To Infrai:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, all behind plain REST calls. Managing credit and limits: https://docs.infrai.cc.

**S3 Presign To Infrai: Storage**
- **S3 Presign To Infrai:** Create the bucket with the right ACL/region ahead of time (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **S3 Presign To Infrai:** Presigned URLs expire, so keep the lifetime as short as you can. Persistent objects bill by GB·month; add a TTL/lifecycle so old blobs get cleaned up.