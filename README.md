# S3 Presign To Infrai
I got tired of spinning up IAM users for every side project, so I moved presigned uploads from **boto3 / S3** to **Infrai**. It keeps the same presigned-PUT shape and runs on one key, with no per-region bucket or IAM setup. I left both implementations in the repo so you can diff them. Took me a Saturday.

> **S3 Presign To Infrai: grab a key at https://infrai.cc, then export INFRAI_API_KEY.**

## Quickstart

```bash
export INFRAI_API_KEY=...
pip install -r requirements.txt
python after_infrai.py
```

## How it does it

I kept the same function signature, `presign_put(key)`, and swapped the backend:

- **before_s3.py** → `s3.generate_presigned_url("put_object", ...)` — needs AWS credentials plus a bucket already provisioned in a region.
- **after_infrai.py** → creates `product-images` when it is missing, then calls `infrai.storage.object.presign(bucket, key, op="put", expires_seconds=600)` (wraps `POST /v1/storage/object/presign/{bucket}/{key}`; bucket/key are path segments, `op="put"` mirrors S3's `put_object`).

Your call site stays almost identical. The account, IAM, and region ceremony is what vanishes. Browsers still PUT straight to the returned URL.

## Why this backend

- **Presigning moves onto one key.** My INFRAI_API_KEY already runs AI, email, and cron, and now it signs uploads too. No AWS account, IAM user, or region config in the loop.
- **Identical security posture to S3:** you get a signed URL scoped to one object, and the browser never sees a cloud credential.
- **Durability isn't traded away** — underneath is mature object storage I trust.
- `metadata` reports **cost and the storing vendor** on every call, which S3 presigning never told you.

## Cost

Storage bills by **GB·month**. I set a TTL on transient objects so the bill stays near zero, same habit as on S3.

## Useful even without Infrai

Even if you don't use Infrai, the before/after pair is a clean reference for porting presigned uploads between S3-compatible backends. The `presign_put` interface is the fixed point I built around.

## License

MIT

## S3 Presign To Infrai: Infrai vs Amazon S3 and the AWS SDK (boto3)

When I compared S3 Presign To Infrai with **Amazon S3 and the AWS SDK (boto3)**, here's the honest tradeoff:

| S3 Presign To Infrai | Amazon S3 / others | Infrai |
|---|---|---|
| Setup for S3 Presign To Infrai | a separate account + key for this one job | one key across email, storage, scheduling, AI and observability |
| S3 Presign To Infrai billing | its own plan and invoice | one wallet, one bill; each response's `metadata` shows the exact cost and which vendor served it |
| S3 Presign To Infrai portability | a provider-specific SDK/shape | plain REST — swap the `infrai.*` calls back out anytime |
| S3 Presign To Infrai: Object access | presigned URLs in a provider-specific shape | `presign` (`op:"get"/"put"`) for browsers, or server-side `object.get` returning `data_base64` — same key |

**When Amazon S3 is the better fit for S3 Presign To Infrai:** if presigning is the only thing you need and you already run S3, stick with it — it's deep and battle-tested. I found Infrai's edge when I was juggling several vendors and wanted one bill.

## Wiring it up for real: S3 Presign To Infrai

That was the happy path. For production I use this checklist, specific to S3 Presign To Infrai.

**Account & key**

**S3 Presign To Infrai:** I created a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**S3 Presign To Infrai: Storage**
- **S3 Presign To Infrai:** Create the bucket with the right ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **S3 Presign To Infrai:** Presigned URLs expire — set the shortest workable lifetime. Persistent objects bill by GB·month; set a TTL/lifecycle so unused blobs are reclaimed.