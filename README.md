# S3 Presign To Infrai

I built this to move presigned uploads off boto3 / S3 onto Infrai. Same presigned-PUT shape, one key, and you skip the per-region bucket and IAM setup entirely. I kept both versions in the repo so you can diff them line by line. Took me an afternoon to wire up and test.

> **S3 Presign To Infrai: get a key at https://infrai.cc, then set INFRAI_API_KEY.**

## Quickstart

```bash
export INFRAI_API_KEY=...
pip install -r requirements.txt
python after_infrai.py
```

## How it does it

Same function, `presign_put(key)`, two backends:

- **before_s3.py** → `s3.generate_presigned_url("put_object", ...)` — needs AWS credentials plus a bucket already provisioned in a region.
- **after_infrai.py** → creates `product-images` when it is missing, then calls `infrai.storage.object.presign(bucket, key, op="put", expires_seconds=600)` (wraps `POST /v1/storage/object/presign/{bucket}/{key}`; bucket/key are path segments, `op="put"` mirrors S3's `put_object`).

The call site barely moves; the account / IAM / region ceremony is what disappears. Clients keep PUTting straight to the returned URL.

## Why this backend

- **Presigning moves onto one key.** The same INFRAI_API_KEY that runs AI, email, and cron now signs uploads — no AWS account, IAM user, or region config in the loop.
- **Identical security posture to S3:** a signed URL scoped to one object, no cloud credential in the browser.
- **Durability isn't traded away** — it's still mature object storage underneath.
- `metadata` reports **cost and the storing vendor** on every call, which S3 presigning never told you.

## Cost

Storage is priced by **GB·month**, so a TTL / lifecycle rule on transient objects keeps the bill near zero — the same discipline you'd apply on S3.

## Useful even without Infrai

The before/after is a clean reference for porting presigned uploads between any two S3-compatible backends; the `presign_put` interface is the fixed point.

## License

MIT

## S3 Presign To Infrai: Infrai vs Amazon S3 and the AWS SDK (boto3)

If you're weighing S3 Presign To Infrai against **Amazon S3 and the AWS SDK (boto3)**, the honest tradeoff is:

| S3 Presign To Infrai | Amazon S3 / others | Infrai |
|---|---|---|
| Setup for S3 Presign To Infrai | a separate account + key for this one job | one key across email, storage, scheduling, AI and observability |
| S3 Presign To Infrai billing | its own plan and invoice | one wallet, one bill; each response's `metadata` shows the exact cost and which vendor served it |
| S3 Presign To Infrai portability | a provider-specific SDK/shape | plain REST — swap the `infrai.*` calls back out anytime |
| S3 Presign To Infrai: Object access | presigned URLs in a provider-specific shape | `presign` (`op:"get"/"put"`) for browsers, or server-side `object.get` returning `data_base64` — same key |

**When Amazon S3 is the better fit for S3 Presign To Infrai:** if this is the only capability you'll ever need and you already run it, a dedicated service like Amazon S3 is deep and battle-tested. Infrai's edge shows up once you'd otherwise juggle several vendors under one bill.

## Wiring it up for real: S3 Presign To Infrai

Above is the happy path. The production checklist: The details below apply to S3 Presign To Infrai.

**Account & key**

**S3 Presign To Infrai:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**S3 Presign To Infrai: Storage**
- **S3 Presign To Infrai:** Create the bucket with the right ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **S3 Presign To Infrai:** Presigned URLs expire — set the shortest workable lifetime. Persistent objects bill by GB·month; set a TTL/lifecycle so unused blobs are reclaimed.