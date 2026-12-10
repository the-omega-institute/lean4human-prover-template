"""Validate pull request metadata without executing pull request code."""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import unicodedata

TYPES = r"(?:feat|fix|docs|refactor|perf|test|build|ci|chore|revert)"
TOPIC = r"[a-z0-9]+(?:-[a-z0-9]+)*"
TITLE = re.compile(TYPES + r"(?:\([a-z0-9]+(?:[./-][a-z0-9]+)*\))?!?: \S(?:[^\r\n]*\S)?")
VERSION = r"v?\d+\.\d+\.\d+(?:-[0-9a-z]+(?:[.-][0-9a-z]+)*)?"
BRANCH = re.compile(
    rf"(?:{TYPES}/{TOPIC}|template-update/(?:{TOPIC}/)?{VERSION}|trureturing-bump/[0-9a-f]{{12}})"
)


AGENT_FIELD_LIMITS = {"tool": 32, "model": 64, "role": 80}
PLACEHOLDER_MODELS = {
    "unknown", "unknow", "未知", "未知模型", "不详", "unknown model", "model unknown",
    "n/a", "na", "none", "null", "unspecified", "unavailable", "auto", "default", "tbd", "?", "-",
}
FENCE = re.compile(r"^(?P<delimiter>`{3,}|~{3,})(?P<info>.*)$")
WORK_EVENT = re.compile(r"^<!-- chrono-agent:v[0-9]+ event=")


def disclosure_error(body: str) -> str | None:
    """Inspect visible, top-level JSON fences and work events in the original PR."""
    rows = None
    saw_event = False
    delimiter = ""
    is_json = False
    lines: list[str] = []
    in_comment = False
    for line in body.splitlines():
        if delimiter:
            if line.rstrip() != delimiter:
                if is_json:
                    lines.append(line)
                continue
            delimiter = ""
            if not is_json:
                continue
            raw = "\n".join(lines)
            try:
                obj = json.loads(raw)
            except (ValueError, RecursionError):
                if '"agentDisclosure"' in raw:
                    return "Agent 披露块必须是有效 JSON。"
                continue
            if not isinstance(obj, dict) or "agentDisclosure" not in obj:
                continue
            report = obj["agentDisclosure"]
            if rows is not None or not isinstance(report, dict) or not isinstance(report.get("agents"), list):
                return "请在一个 JSON 块的 agentDisclosure.agents 中列出所有参与者。"
            rows = report["agents"]
            continue
        if in_comment:
            in_comment = "-->" not in line
            continue
        if WORK_EVENT.match(line):
            saw_event = True
        if line.lstrip().startswith("<!--"):
            in_comment = "-->" not in line
            continue
        fence = FENCE.fullmatch(line)
        if fence:
            delimiter = fence["delimiter"]
            is_json = fence["info"].strip().lower() == "json"
            lines = []
    if rows is None:
        return "Agent PR 正文需要包含 agentDisclosure 的 JSON 块。" if saw_event else None
    if not 1 <= len(rows) <= 32:
        return "agentDisclosure.agents 需要 1 至 32 名实际参与者。"
    for row in rows:
        if not isinstance(row, dict):
            return "每个 Agent 必须指定 tool、model 和 role。"
        for field, limit in AGENT_FIELD_LIMITS.items():
            value = row.get(field)
            if (not isinstance(value, str) or not value.strip() or len(value) > limit
                    or any(unicodedata.category(char) == "Cc" for char in value)):
                return f"Agent 字段 {field} 需要有效的短文本，最长 {limit} 个字符。"
        if row["model"].strip().lower() in PLACEHOLDER_MODELS:
            return "每个 Agent 必须提供运行时可确认的实际模型。"
    return None


def utc_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() != timezone.utc.utcoffset(parsed):
        raise ValueError("时间必须包含 UTC 时区（Z 或 +00:00）")
    return parsed


def validate(pr: dict, since: str = "") -> list[str]:
    agent_error = disclosure_error(pr.get("body") or "")
    errors = [agent_error] if agent_error else []
    if since and utc_time(pr["created_at"]) < utc_time(since):
        return errors
    title, branch = pr["title"], pr["head"]["ref"]
    if not TITLE.fullmatch(title) or len(title) > 100:
        errors.append("PR 标题须为 type(scope): 摘要，scope 可省略，最长 100 个字符；见 CONTRIBUTING.md。")
    # Dependabot assigns its own branch names. Keep the title check for these PRs.
    head_repo = (pr["head"].get("repo") or {}).get("full_name")
    dependabot_branch = (
        pr.get("user", {}).get("login") == "dependabot[bot]"
        and branch.startswith("dependabot/")
        and head_repo
        and head_repo == pr.get("base", {}).get("repo", {}).get("full_name")
    )
    if not dependabot_branch and not BRANCH.fullmatch(branch):
        errors.append("源分支须为 type/lowercase-topic，或文档规定的模板升级、钉版分支；见 CONTRIBUTING.md。")
    return errors


def main() -> int:
    try:
        payload = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
        errors = validate(payload["pull_request"], os.environ.get("PR_CONVENTIONS_SINCE", ""))
    except (KeyError, TypeError, ValueError, OSError):
        errors = ["无法读取 PR 元数据或 PR_CONVENTIONS_SINCE 不是有效 UTC 时间。"]
    for error in errors:
        print(f"::error::{error}")
    if not errors:
        print("PR 元数据检查通过。")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
