from __future__ import annotations

import json
from pathlib import Path

import pytest

import generate_report
import generate_wrapped


@pytest.mark.parametrize("generator", [generate_report, generate_wrapped])
def test_only_opening_fences_count(generator, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    example = Path(__file__).resolve().parents[1] / "examples" / "synthetic-export"
    monkeypatch.setattr(generator, "EXPORT", example)
    assert generator.analyze()["code_langs"] == {"python": 1}

    conversations = json.loads((example / "conversations.json").read_text(encoding="utf-8"))
    message = conversations[0]["mapping"]["assistant-1"]["message"]
    message["content"]["parts"] = [
        "````md\n```python\n```\n~~~js\n````\n~~~\ntext\n~~~~"
    ]
    (tmp_path / "conversations.json").write_text(json.dumps(conversations), encoding="utf-8")
    monkeypatch.setattr(generator, "EXPORT", tmp_path)
    assert generator.analyze()["code_langs"] == {"md": 1, "plain": 1}


@pytest.mark.parametrize("generator", [generate_report, generate_wrapped])
def test_inline_snippet_at_line_start_is_not_a_code_block(
    generator, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    example = Path(__file__).resolve().parents[1] / "examples" / "synthetic-export"
    conversations = json.loads((example / "conversations.json").read_text(encoding="utf-8"))
    message = conversations[0]["mapping"]["assistant-1"]["message"]
    message["content"]["parts"] = ["```inline``` is short\n```python\nx = 1\n```"]
    (tmp_path / "conversations.json").write_text(json.dumps(conversations), encoding="utf-8")
    monkeypatch.setattr(generator, "EXPORT", tmp_path)
    assert generator.analyze()["code_langs"] == {"python": 1}

@pytest.mark.parametrize("generator", [generate_report, generate_wrapped])
@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("```inline``` is short", {}),
        ("~~~python\nx = 1\n~~~", {"python": 1}),
    ],
)
def test_inline_only_and_tilde_fence(generator, text, expected, tmp_path, monkeypatch):
    example = Path(__file__).resolve().parents[1] / "examples" / "synthetic-export"
    conversations = json.loads((example / "conversations.json").read_text(encoding="utf-8"))
    message = conversations[0]["mapping"]["assistant-1"]["message"]
    message["content"]["parts"] = [text]
    (tmp_path / "conversations.json").write_text(json.dumps(conversations), encoding="utf-8")
    monkeypatch.setattr(generator, "EXPORT", tmp_path)
    assert generator.analyze()["code_langs"] == expected
