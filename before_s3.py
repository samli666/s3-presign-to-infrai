"""BEFORE: presign an S3 upload with boto3.

Needs AWS credentials in the environment plus an existing bucket in a region.
Kept for comparison — see after_infrai.py for the migration.
"""
import boto3

s3 = boto3.client("s3")
BUCKET = "product-images"


def presign_put(key: str) -> str:
    return s3.generate_presigned_url(
        "put_object",
        Params={"Bucket": BUCKET, "Key": key},
        ExpiresIn=600,
    )


if __name__ == "__main__":
    print(presign_put("skus/sku-123.jpg"))
