"""Validate files uploaded to the configured S3 bucket."""
from __future__ import annotations

import csv
import io
import json
import logging
import os
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError

logger = logging.getLogger()
logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))

s3 = boto3.client("s3")
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", str(5 * 1024 * 1024)))
ALLOWED_EXTENSIONS = {".txt", ".csv", ".json", ".pdf", ".png", ".jpg", ".jpeg"}


def validate_content(filename: str, content: bytes) -> tuple[bool, str]:
    """Return (is_valid, reason) after checking extension and basic content."""
    lower_name = filename.lower()
    extension = os.path.splitext(lower_name)[1]
    if extension not in ALLOWED_EXTENSIONS:
        return False, f"Unsupported extension: {extension or 'none'}"
    if not content:
        return False, "Empty file"

    if extension == ".json":
        try:
            json.loads(content.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return False, "Invalid JSON or non-UTF-8 content"
    elif extension == ".csv":
        try:
            text = content.decode("utf-8-sig")
            list(csv.reader(io.StringIO(text)))
        except UnicodeDecodeError:
            return False, "CSV must be UTF-8 encoded"
        except csv.Error:
            return False, "Malformed CSV"
    elif extension == ".txt":
        try:
            content.decode("utf-8")
        except UnicodeDecodeError:
            return False, "Text file must be UTF-8 encoded"
    elif extension == ".pdf" and not content.startswith(b"%PDF-"):
        return False, "Invalid PDF signature"
    elif extension == ".png" and not content.startswith(b"\x89PNG\r\n\x1a\n"):
        return False, "Invalid PNG signature"
    elif extension in {".jpg", ".jpeg"} and not content.startswith(b"\xff\xd8\xff"):
        return False, "Invalid JPEG signature"

    return True, "File passed validation"


def process_record(record: dict[str, Any]) -> dict[str, Any]:
    bucket = record["s3"]["bucket"]["name"]
    from urllib.parse import unquote_plus
    key = unquote_plus(record["s3"]["object"]["key"])
    size = int(record["s3"]["object"].get("size", 0))

    if size > MAX_FILE_SIZE:
        logger.warning("Rejected s3://%s/%s: file exceeds maximum size", bucket, key)
        return {"bucket": bucket, "key": key, "valid": False, "reason": "File exceeds maximum size"}
    if size == 0:
        return {"bucket": bucket, "key": key, "valid": False, "reason": "Empty file"}

    response = s3.get_object(Bucket=bucket, Key=key)
    content = response["Body"].read(MAX_FILE_SIZE + 1)
    if len(content) > MAX_FILE_SIZE:
        return {"bucket": bucket, "key": key, "valid": False, "reason": "File exceeds maximum size"}

    valid, reason = validate_content(key, content)
    logger.info("File validation: bucket=%s key=%s valid=%s reason=%s", bucket, key, valid, reason)
    return {"bucket": bucket, "key": key, "valid": valid, "reason": reason}


def lambda_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    results = []
    for record in event.get("Records", []):
        try:
            results.append(process_record(record))
        except (ClientError, BotoCoreError, KeyError, ValueError):
            logger.exception("Could not process S3 event record")
            raise
    return {"processed": len(results), "results": results}
