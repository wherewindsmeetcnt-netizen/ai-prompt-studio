# ai-prompt-studio

An open-source prompt management toolkit for image and video creators.

Creators who generate many AI clips end up with prompts scattered across
chats and notes, and short-video scripts that run past their time limit when
spoken. This repository holds two small, dependency-free Python tools for
that workflow. Both run anywhere with Python 3.10+, make no network calls,
and need no API keys.

## prompt_studio.py — prompt library

Keep prompts in one local JSON file, with `{variable}` templates:

```bash
python3 prompt_studio.py add "Cricket clip" "Animated {player} hitting a six, stadium lights" --tags sports,animation
python3 prompt_studio.py list
python3 prompt_studio.py search sports
python3 prompt_studio.py render "Cricket clip" player="a young batter"
python3 prompt_studio.py export > prompts.md
```

## hindi_shorts.py — Hindi script timing and captions

For Hindi / Roman-Hindi educational Shorts:

- sentence splitting that understands the Hindi danda (`।`),
- speaking-time estimate (default 140 words per minute) with a warning when
  a script is over a target such as 60 seconds,
- text-to-speech chunking (at most 180 characters per chunk by default),
- SRT captions timed from the same estimate.

```bash
python3 hindi_shorts.py script.txt
python3 hindi_shorts.py script.txt --format srt > captions.srt
python3 hindi_shorts.py script.txt --format json --max-chars 150 --wpm 150
```

## Tests

```bash
python3 -m unittest discover -s tests
```

## Why this exists

Many Hindi educational creators work with free tools on modest hardware.
Tiny standard-library-only scripts that run offline fit that workflow, and
ready-made captions help viewers who watch without sound.

## License

MIT — see [LICENSE](LICENSE).
