import json
import os
import sys
from pathlib import Path
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lambda"))
os.environ["MAX_FILE_SIZE"] = "100"

import handler  # noqa: E402


def test_valid_json():
    assert handler.validate_content("data.json", b'{"ok": true}') == (True, "File passed validation")


def test_invalid_json():
    valid, reason = handler.validate_content("data.json", b"not-json")
    assert not valid
    assert "Invalid JSON" in reason


def test_rejects_unsupported_extension():
    valid, reason = handler.validate_content("payload.exe", b"abc")
    assert not valid
    assert "Unsupported extension" in reason


def test_valid_pdf_signature():
    assert handler.validate_content("report.pdf", b"%PDF-1.7 test")[0]


def test_rejects_empty_file():
    assert handler.validate_content("empty.txt", b"")[0] is False


def test_lambda_handler_reads_s3_object(monkeypatch):
    fake_s3 = MagicMock()
    fake_s3.get_object.return_value = {"Body": MagicMock(read=MagicMock(return_value=b'{"ok": true}'))}
    monkeypatch.setattr(handler, "s3", fake_s3)
    event = {"Records": [{"s3": {"bucket": {"name": "demo"}, "object": {"key": "folder%2Fdata.json", "size": 12}}}]}
    result = handler.lambda_handler(event, None)
    assert result["processed"] == 1
    assert result["results"][0]["valid"] is True
    fake_s3.get_object.assert_called_once_with(Bucket="demo", Key="folder/data.json")


def test_rejects_malformed_csv():
    # A field larger than the csv module limit raises csv.Error.
    assert handler.validate_content("big.csv", b"a" * 200_000) == (False, "Malformed CSV")
