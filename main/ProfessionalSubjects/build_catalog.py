#!/usr/bin/env python3
"""Validates every subject file in subjects/ and regenerates catalog.json.

Run this after adding or editing a subject, then commit both the subject file and catalog.json:

    python3 build_catalog.py

The script exits with an error (and writes nothing) if any subject file has a problem.
"""

import json
import re
import sys
from pathlib import Path

SCHEMA_VERSION = 1
MIN_QUESTIONS = 10
ROOT = Path(__file__).resolve().parent
SUBJECTS_DIR = ROOT / "subjects"
ID_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def validate(path: Path, data: dict) -> list[str]:
    """Returns a list of problems with one subject file (empty if it's valid)."""
    problems = []

    def require(condition: bool, message: str):
        if not condition:
            problems.append(message)

    require(data.get("schemaVersion") == SCHEMA_VERSION, f"schemaVersion must be {SCHEMA_VERSION}")
    subject_id = data.get("id", "")
    require(bool(ID_PATTERN.match(subject_id)), "id must be lowercase words separated by dashes, like \"pharmacy-technician\"")
    require(path.stem == subject_id, f"file name must match id (expected {subject_id}.json)")
    require(isinstance(data.get("version"), int) and data["version"] >= 1, "version must be a whole number of 1 or more")
    for key in ("name", "symbol", "summary"):
        require(isinstance(data.get(key), str) and data[key].strip(), f"{key} is required")

    topics = data.get("topics", [])
    topic_ids = [t.get("id") for t in topics]
    require(len(topics) >= 1, "at least one topic is required")
    require(len(topic_ids) == len(set(topic_ids)), "topic ids must be unique")
    for topic in topics:
        require(bool(ID_PATTERN.match(topic.get("id", ""))), f"topic id {topic.get('id')!r} must be lowercase words separated by dashes")
        require(bool(topic.get("name", "").strip()), f"topic {topic.get('id')!r} needs a name")

    questions = data.get("questions", [])
    require(len(questions) >= MIN_QUESTIONS, f"at least {MIN_QUESTIONS} questions are required (found {len(questions)})")
    seen_prompts = set()
    for number, question in enumerate(questions, start=1):
        label = f"question {number}"
        prompt = question.get("prompt", "").strip()
        answer = question.get("answer", "").strip()
        wrong = question.get("wrong", [])
        require(question.get("topic") in topic_ids, f"{label}: topic {question.get('topic')!r} isn't one of the subject's topics")
        require(bool(prompt), f"{label}: prompt is required")
        require(bool(answer), f"{label}: answer is required")
        require(isinstance(wrong, list) and len(wrong) == 3, f"{label}: exactly 3 wrong answers are required")
        choices = [answer] + [w.strip() for w in wrong if isinstance(w, str)]
        require(len(set(choices)) == 4 and all(choices), f"{label}: the 4 choices must all be different and non-empty")
        require(prompt.lower() not in seen_prompts, f"{label}: duplicate prompt {prompt!r}")
        seen_prompts.add(prompt.lower())

    for topic_id in topic_ids:
        count = sum(1 for q in questions if q.get("topic") == topic_id)
        require(count >= 1, f"topic {topic_id!r} has no questions")

    return problems


def main() -> int:
    entries = []
    failed = False

    for path in sorted(SUBJECTS_DIR.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            print(f"✗ {path.name}: invalid JSON ({error})")
            failed = True
            continue

        problems = validate(path, data)
        if problems:
            failed = True
            print(f"✗ {path.name}")
            for problem in problems:
                print(f"    - {problem}")
            continue

        print(f"✓ {path.name}: {len(data['questions'])} questions, version {data['version']}")
        entries.append({
            "id": data["id"],
            "name": data["name"],
            "symbol": data["symbol"],
            "summary": data["summary"],
            "version": data["version"],
            "questionCount": len(data["questions"]),
            "topics": [topic["name"] for topic in data["topics"]],
            "path": f"subjects/{path.name}",
            "sizeBytes": path.stat().st_size,
        })

    if failed:
        print("\nFix the problems above. catalog.json was not changed.")
        return 1

    catalog = {"schemaVersion": SCHEMA_VERSION, "subjects": sorted(entries, key=lambda e: e["name"])}
    (ROOT / "catalog.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nWrote catalog.json with {len(entries)} subjects.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
