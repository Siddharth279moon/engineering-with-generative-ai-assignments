from __future__ import annotations

from pathlib import Path

from src.common import sha256_bytes


ROOT = Path(__file__).resolve().parents[1]
STRATEGIES = ("direct", "structured")


def build_prompt(strategy: str, abstract_a: str, abstract_b: str) -> str:
    if strategy not in STRATEGIES:
        raise ValueError(f"unknown strategy: {strategy}")
    shared = (ROOT / "prompts" / "shared.txt").read_text(encoding="utf-8").strip()
    body = (ROOT / "prompts" / f"{strategy}.txt").read_text(encoding="utf-8").strip()
    return f"{shared}\n\n{body.format(abstract_a=abstract_a.strip(), abstract_b=abstract_b.strip())}"


def prompt_template_hashes() -> dict[str, str]:
    return {
        name: sha256_bytes((ROOT / "prompts" / name).read_bytes())
        for name in ("shared.txt", "direct.txt", "structured.txt")
    }

