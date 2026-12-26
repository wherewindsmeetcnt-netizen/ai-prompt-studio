#!/usr/bin/env python3
"""AI Prompt Studio.

A small, dependency-free prompt manager for image and video creators.

Creators who generate many clips end up with prompts scattered across chats
and notes. This tool keeps them in one local JSON file and can:

* add a prompt with a title, tags and ``{variable}`` placeholders,
* list and search prompts by title, tag or text,
* render a template by filling its variables,
* export the whole library as Markdown for sharing or backup.

No network calls, no API keys, Python standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

DEFAULT_STORE = Path("prompts.json")
VARIABLE = re.compile(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}")


@dataclass
class Prompt:
    title: str
    text: str
    tags: list[str] = field(default_factory=list)

    @property
    def variables(self) -> list[str]:
        return sorted(set(VARIABLE.findall(self.text)))

    def render(self, values: dict[str, str]) -> str:
        missing = [name for name in self.variables if name not in values]
        if missing:
            raise ValueError(f"missing values for: {', '.join(missing)}")
        return VARIABLE.sub(lambda match: values[match.group(1)], self.text)


class PromptLibrary:
    def __init__(self, path: Path = DEFAULT_STORE) -> None:
        self.path = path
        self.prompts: list[Prompt] = []
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            self.prompts = [Prompt(**item) for item in data]

    def save(self) -> None:
        self.path.write_text(
            json.dumps([asdict(p) for p in self.prompts], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def add(self, prompt: Prompt) -> None:
        if any(p.title.lower() == prompt.title.lower() for p in self.prompts):
            raise ValueError(f"a prompt titled {prompt.title!r} already exists")
        self.prompts.append(prompt)

    def get(self, title: str) -> Prompt:
        for prompt in self.prompts:
            if prompt.title.lower() == title.lower():
                return prompt
        raise KeyError(f"no prompt titled {title!r}")

    def search(self, query: str) -> list[Prompt]:
        needle = query.lower()
        return [
            p for p in self.prompts
            if needle in p.title.lower()
            or needle in p.text.lower()
            or any(needle in tag.lower() for tag in p.tags)
        ]

    def export_markdown(self) -> str:
        lines = ["# Prompt Library", ""]
        for prompt in self.prompts:
            lines.append(f"## {prompt.title}")
            if prompt.tags:
                lines.append(f"Tags: {', '.join(prompt.tags)}")
            lines.append("")
            lines.append(prompt.text)
            lines.append("")
        return "\n".join(lines)


def _parse_values(pairs: list[str]) -> dict[str, str]:
    values: dict[str, str] = {}
    for pair in pairs:
        if "=" not in pair:
            raise ValueError(f"expected name=value, got {pair!r}")
        name, value = pair.split("=", 1)
        values[name.strip()] = value
    return values


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", type=Path, default=DEFAULT_STORE)
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="add a prompt")
    add.add_argument("title")
    add.add_argument("text")
    add.add_argument("--tags", default="", help="comma-separated tags")

    sub.add_parser("list", help="list prompt titles")

    search = sub.add_parser("search", help="search prompts")
    search.add_argument("query")

    render = sub.add_parser("render", help="fill a prompt's {variables}")
    render.add_argument("title")
    render.add_argument("values", nargs="*", help="name=value pairs")

    sub.add_parser("export", help="print the library as Markdown")

    args = parser.parse_args(argv)
    library = PromptLibrary(args.store)

    try:
        if args.command == "add":
            tags = [tag.strip() for tag in args.tags.split(",") if tag.strip()]
            library.add(Prompt(title=args.title, text=args.text, tags=tags))
            library.save()
            print(f"Added {args.title!r}.")
        elif args.command == "list":
            for prompt in library.prompts:
                print(prompt.title)
        elif args.command == "search":
            for prompt in library.search(args.query):
                print(f"{prompt.title}: {prompt.text}")
        elif args.command == "render":
            print(library.get(args.title).render(_parse_values(args.values)))
        elif args.command == "export":
            print(library.export_markdown())
    except (KeyError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
