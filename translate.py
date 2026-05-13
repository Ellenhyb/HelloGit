#!/usr/bin/env python3
"""
English → Chinese vocabulary / idiom translator.

Usage:
  python translate.py                  # interactive mode
  python translate.py "bite the bullet"
  python translate.py "synergy" "leverage" "bandwidth"
"""

import sys
import os
import anthropic

SYSTEM_PROMPT = """You are an expert English-Chinese language tutor helping a Chinese professional learn English vocabulary and idioms for daily work and life.

For each English word or phrase the user gives you, provide a structured explanation with these sections:

1. **词汇 / Word or Phrase** – repeat the input in bold
2. **中文翻译 / Chinese Translation** – natural Chinese equivalent(s)
3. **拼音 / Pinyin** – pinyin romanisation of the Chinese translation
4. **Plain English Meaning** – explain what it means in simple, everyday English (avoid jargon)
5. **Work Example** – one short, realistic sentence using it in a professional / workplace context
6. **Daily Life Example** – one short, realistic sentence using it in a casual, everyday context
7. **Usage Tips** – 1–2 bullet points: register (formal/informal), common collocations, or pitfalls to avoid

Keep explanations concise and practical. Use a warm, encouraging tone."""


def translate(client: anthropic.Anthropic, terms: list[str]) -> None:
    user_msg = "\n".join(f"- {t}" for t in terms) if len(terms) > 1 else terms[0]

    print()
    with client.messages.stream(
        model="claude-opus-4-7",
        max_tokens=2048,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_msg}],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
    print("\n")


def interactive_mode(client: anthropic.Anthropic) -> None:
    print("=" * 60)
    print("  English → Chinese Vocabulary Translator")
    print("  Type a word or idiom, then press Enter.")
    print("  You can enter multiple terms separated by commas.")
    print("  Type 'quit' or press Ctrl-C to exit.")
    print("=" * 60)

    while True:
        try:
            raw = input("\n🔤  Enter word / phrase: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye! 再见！")
            break

        if not raw or raw.lower() in {"quit", "exit", "q"}:
            print("Goodbye! 再见！")
            break

        terms = [t.strip() for t in raw.split(",") if t.strip()]
        if terms:
            translate(client, terms)


def main() -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY environment variable is not set.")
        print("  export ANTHROPIC_API_KEY='your-key-here'")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)

    args = [a.strip() for a in sys.argv[1:] if a.strip()]
    if args:
        translate(client, args)
    else:
        interactive_mode(client)


if __name__ == "__main__":
    main()
