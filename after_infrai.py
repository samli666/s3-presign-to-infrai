"""AFTER: the same presigned PUT via Infrai — one key, no per-region bucket or IAM.

The call site reads infrai.storage.object.presign(...); see infrai.py for the helper.
"""
import os

import infrai

BUCKET = os.environ.get("INFRAI_BUCKET", "product-images")


def ensure_bucket() -> None:
    try:
        infrai.storage.bucket.get(BUCKET)
    except RuntimeError as error:
        if not str(error).startswith("STORAGE_BUCKET_NOT_FOUND:"):
            raise
        infrai.storage.bucket.create(BUCKET)


def presign_put(key: str) -> str:
    # bucket + key are path segments; op="put" mirrors S3's "put_object".
    ensure_bucket()
    data = infrai.storage.object.presign(BUCKET, key, op="put", expires_seconds=600)
    return data.get("url", "")


if __name__ == "__main__":
    print(presign_put("skus/sku-123.jpg"))
