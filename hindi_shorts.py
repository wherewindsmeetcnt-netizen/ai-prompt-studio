#!/usr/bin/env python3
"""Hindi Shorts Toolkit.

A small, dependency-free helper for Hindi / Roman-Hindi creators who make
short educational videos (for example 60-second Shorts):

* split a script into sentences (handles the Hindi danda "।"),
* estimate speaking time so a script fits a target length,
* chunk the script for text-to-speech engines that dislike long inputs,
* emit simple SRT captions timed from the same estimate.

It makes no network calls and needs only the Python standard library.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass

SENTENCE_END = re.compile(r"(?<=[।.!?])\s+")
DEFAULT_WPM = 140  # typical clear Hindi narration pace


@dataclass
class Chunk:
    index: int
    text: str
    words: int
    start_seconds: float
    end_seconds: float


def split_sentences(text: str) -> list[str]:
    text = " ".join(text.split())
    if not text:
        return []
    return [part.strip() for part in SENTENCE_END.split(text) if part.strip()]


def estimate_seconds(text: str, wpm: int = DEFAULT_WPM) -> float:
    words = len(text.split())
    if words == 0:
        return 0.0
    return words / wpm * 60.0


def chunk_script(text: str, max_chars: int = 180, wpm: int = DEFAULT_WPM) -> list[Chunk]:
    """Group sentences into TTS-sized chunks without splitting a sentence
    unless the sentence itself is longer than ``max_chars``."""
    pieces: list[str] = []
    current = ""
    for sentence in split_sentences(text):
        if len(sentence) > max_chars:
            if current:
                pieces.append(current)
                current = ""
            words = sentence.split()
            buf = ""
            for word in words:
                if buf and len(buf) + 1 + len(word) > max_chars:
                    pieces.append(buf)
                    buf = word
                else:
                    buf = f"{buf} {word}".strip()
            if buf:
                pieces.append(buf)
        elif current and len(current) + 1 + len(sentence) > max_chars:
            pieces.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        pieces.append(current)

    chunks: list[Chunk] = []
    clock = 0.0
    for i, piece in enumerate(pieces, start=1):
        duration = estimate_seconds(piece, wpm)
        chunks.append(
            Chunk(
                index=i,
                text=piece,
                words=len(piece.split()),
                start_seconds=round(clock, 2),
                end_seconds=round(clock + duration, 2),
            )
        )
        clock += duration
    return chunks


def _srt_time(seconds: float) -> str:
    millis = int(round(seconds * 1000))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def to_srt(chunks: list[Chunk]) -> str:
    blocks = [
        f"{c.index}\n{_srt_time(c.start_seconds)} --> {_srt_time(c.end_seconds)}\n{c.text}"
        for c in chunks
    ]
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", nargs="?", help="script text file (default: read stdin)")
    parser.add_argument("--max-chars", type=int, default=180, help="max characters per TTS chunk")
    parser.add_argument("--wpm", type=int, default=DEFAULT_WPM, help="narration words per minute")
    parser.add_argument("--target-seconds", type=float, default=60.0, help="warn above this length")
    parser.add_argument("--format", choices=["json", "srt", "text"], default="text")
    args = parser.parse_args(argv)

    if args.script:
        with open(args.script, encoding="utf-8") as fh:
            text = fh.read()
    else:
        text = sys.stdin.read()

    chunks = chunk_script(text, max_chars=args.max_chars, wpm=args.wpm)
    total = chunks[-1].end_seconds if chunks else 0.0

    if args.format == "json":
        print(json.dumps({"total_seconds": total, "chunks": [asdict(c) for c in chunks]},
                         ensure_ascii=False, indent=2))
    elif args.format == "srt":
        print(to_srt(chunks), end="")
    else:
        for c in chunks:
            print(f"[{c.start_seconds:6.2f}s - {c.end_seconds:6.2f}s] {c.text}")
        print(f"\nTotal estimated narration: {total:.1f}s "
              f"({sum(c.words for c in chunks)} words at {args.wpm} wpm)")

    if total > args.target_seconds:
        print(f"Warning: script is about {total - args.target_seconds:.1f}s over "
              f"the {args.target_seconds:.0f}s target.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
