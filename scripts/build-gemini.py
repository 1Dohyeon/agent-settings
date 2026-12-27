#!/usr/bin/env python3
"""Generate gemini/rules/*.md and gemini/agents/*.md from Claude source files."""

from __future__ import annotations

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
RULES_SRC = ROOT / "rules"
AGENTS_SRC = ROOT / "agents"
GEMINI_RULES_DST = ROOT / "gemini" / "rules"
GEMINI_AGENTS_DST = ROOT / "gemini" / "agents"

RULE_DESCRIPTIONS = {
    "memory.md": "메모리 저장 및 수정 시 제안 원칙",
    "response.md": "한국어 응답, 오류 보고, 마크다운 표기 및 답변 순서 규칙",
    "working.md": "요청 해석, 조사·실행, 결과 보고 공통 작업 원칙",
    "python.md": "Python 파일 작업 규칙 (버전, 타입, 비밀값, 비동기)",
    "typescript.md": "TypeScript 및 JavaScript 파일 작업 규칙 (버전, 타입, 비밀값)",
}

MODEL_MAP = {
    "opus": "pro",
    "sonnet": "flash",
    "haiku": "flash_lite",
}


def split_frontmatter(text: str) -> tuple[str | None, str]:
    match = re.match(r"^---\n(.*?)\n---\n?", text, flags=re.DOTALL)
    if not match:
        return None, text
    return match.group(1), text[match.end() :].lstrip("\n")


def extract_paths(frontmatter: str | None) -> list[str]:
    if not frontmatter:
        return []
    paths: list[str] = []
    in_paths = False
    for line in frontmatter.splitlines():
        if re.match(r"^paths\s*:", line):
            in_paths = True
            continue
        if in_paths:
            item = re.match(r"^\s*-\s*(.+?)\s*$", line)
            if item:
                val = item.group(1).strip().strip('"').strip("'")
                if val:
                    paths.append(val)
            elif line.strip():
                in_paths = False
    return paths


def fallback_heading(body: str, default: str) -> str:
    for line in body.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return default


def yaml_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def parse_agent_frontmatter(frontmatter: str | None) -> dict[str, str]:
    result: dict[str, str] = {}
    if not frontmatter:
        return result
    for line in frontmatter.splitlines():
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if not m:
            continue
        key, val = m.group(1), m.group(2).strip()
        if (val.startswith('"') and val.endswith('"')) or (
            val.startswith("'") and val.endswith("'")
        ):
            val = val[1:-1]
        result[key] = val
    return result


def map_agent_tools(claude_tools_raw: str) -> list[str]:
    tokens = {t.strip().lower() for t in claude_tools_raw.split(",") if t.strip()}
    tools: list[str] = []
    if "read" in tokens or not tokens:
        tools.append("read_file")
    if tokens & {"bash", "grep", "glob"}:
        tools.append("run_command")
    if "write" in tokens:
        tools.append("write_file")
    if "edit" in tokens:
        tools.append("edit_file")
    return tools


def clean_dir(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for existing in directory.glob("*.md"):
        existing.unlink()


def build_rules() -> list[Path]:
    clean_dir(GEMINI_RULES_DST)
    generated: list[Path] = []
    for src in sorted(RULES_SRC.rglob("*.md")):
        text = src.read_text(encoding="utf-8")
        fm, body = split_frontmatter(text)
        paths = extract_paths(fm)
        desc = RULE_DESCRIPTIONS.get(src.name, fallback_heading(body, src.stem))

        lines = ["---"]
        if paths:
            lines.append("trigger: glob")
            lines.append(f"globs: {yaml_quote(', '.join(paths))}")
        else:
            lines.append("trigger: always_on")
        lines.append(f"description: {yaml_quote(desc)}")
        lines.append("---")

        out = "\n".join(lines) + "\n\n" + body.rstrip("\n") + "\n"
        dst = GEMINI_RULES_DST / src.name
        dst.write_text(out, encoding="utf-8")
        generated.append(dst)
    return generated


def build_agents() -> list[Path]:
    clean_dir(GEMINI_AGENTS_DST)
    generated: list[Path] = []
    for src in sorted(AGENTS_SRC.glob("*.md")):
        text = src.read_text(encoding="utf-8")
        fm, body = split_frontmatter(text)
        meta = parse_agent_frontmatter(fm)

        name = meta.get("name", src.stem)
        description = meta.get("description", src.stem)
        model = MODEL_MAP.get(meta.get("model", "").lower(), "inherit")
        tools = map_agent_tools(meta.get("tools", ""))

        lines = [
            "---",
            f"name: {name}",
            f"description: {yaml_quote(description)}",
            f"model: {model}",
            "mainAgent: false",
            "subagent: true",
        ]
        if tools:
            lines.append("tools:")
            for tool in tools:
                lines.append(f"  - {tool}")
        lines.append("---")

        out = "\n".join(lines) + "\n\n" + body.rstrip("\n") + "\n"
        dst = GEMINI_AGENTS_DST / src.name
        dst.write_text(out, encoding="utf-8")
        generated.append(dst)
    return generated


def main() -> None:
    rules = build_rules()
    agents = build_agents()
    print(f"Generated {len(rules)} rules and {len(agents)} agents under gemini/.")


if __name__ == "__main__":
    main()
