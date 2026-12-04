"""Bold 1-2 word-at-a-time captions (Not So Dumb / Ricks Clips look) as an .ass file.

Usage:
  python3 tools/captions.py work/words.json captions.ass \\
      [--fix "boughs=bows,trapped door=trapdoor"] \\
      [--max-words 2] [--max-chars 14] [--y 1380] [--size 98] [--gap 0.38]

Defaults:
- 1-2 bold white words at a time (smartly pairs short adjacent words with no pause or
  sentence-ending punctuation; keeps punchy/long words solo for crisp hook/reveal pacing).
- Font: Lilita One (bold), 98 px, pure white (&H00FFFFFF), crisp 10 px black outline
  (&H00000000) + soft 4 px dark drop shadow (&H82000000).
- Lower safe zone: centred at y=1380 on 1080x1920 (~72% height) so captions NEVER overlap
  3D storefront signs or character faces AND stay clear of the bottom Shorts UI overlay.
- Subtle snappy pop animation (88% -> 100% in 70 ms). Gaps under --gap (default 0.38 s)
  are bridged so captions never flicker off mid-sentence.
- Always read words back and fix Whisper mishearings with --fix.
"""
import argparse
import json
import sys

def _parse_fixes(raw):
    fixes = {}
    if not raw:
        return fixes
    for pair in raw.split(","):
        if "=" not in pair:
            continue
        a, b = pair.split("=", 1)
        fixes[a.strip().lower()] = b.strip()
    return fixes

def _apply_fixes(words, fixes):
    if not fixes:
        return words
    out = [dict(w) for w in words]
    # Multi-word fixes ("trapped door" -> "trapdoor")
    i = 0
    while i < len(out) - 1:
        two = (out[i]["w"] + " " + out[i + 1]["w"]).lower().strip(".,!?\"'")
        if two in fixes:
            out[i] = {"w": fixes[two], "s": out[i]["s"], "e": out[i + 1]["e"]}
            del out[i + 1]
            continue
        i += 1
    for w in out:
        core = w["w"].strip(".,!?\"'").lower()
        if core in fixes:
            w["w"] = w["w"].lower().replace(core, fixes[core])
    return out

def _group_words(words, max_words=2, max_chars=14, pair_gap=0.16):
    """Group into punchy 1-2 word beats without crossing punctuation breaks or long pauses."""
    if max_words <= 1:
        return [dict(w) for w in words]
    groups = []
    i = 0
    n = len(words)
    stop_punct = (".", "!", "?", ",", ";", ":", "—")
    while i < n:
        cur = words[i]
        text = cur["w"].strip()
        start, end = float(cur["s"]), float(cur["e"])
        count = 1
        while (
            count < max_words
            and i + 1 < n
            and not text.endswith(stop_punct)
        ):
            nxt = words[i + 1]
            ntext = nxt["w"].strip()
            gap = float(nxt["s"]) - end
            combined = f"{text} {ntext}"
            dur = float(nxt["e"]) - start
            # Pair only when both words sit tight together, stay compact, and keep rapid pacing
            if gap <= pair_gap and len(combined) <= max_chars and dur <= 0.68:
                text = combined
                end = float(nxt["e"])
                count += 1
                i += 1
            else:
                break
        groups.append({"w": text, "s": start, "e": end})
        i += 1
    return groups

def _ts(t):
    t = max(0.0, float(t))
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"

def main(argv=None):
    ap = argparse.ArgumentParser(description="Generate 1-2 word bold .ass Shorts captions in the lower safe zone.")
    ap.add_argument("src", help="Input Whisper word-timing JSON ([{w, s, e}, ...])")
    ap.add_argument("dst", help="Output .ass subtitle file path")
    ap.add_argument("--fix", default="", help='Comma-separated replacements, e.g. "boughs=bows,trapped door=trapdoor"')
    ap.add_argument("--max-words", type=int, default=2, help="Max words per caption beat (default: 2; use 1 for single-word)")
    ap.add_argument("--max-chars", type=int, default=14, help="Max combined characters when pairing 2 words (default: 14)")
    ap.add_argument("--y", type=int, default=1380, help="Vertical anchor on 1080x1920 lower safe zone (default: 1380)")
    ap.add_argument("--size", type=int, default=98, help="Font size in px on 1080x1920 (default: 98)")
    ap.add_argument("--gap", type=float, default=0.38, help="Max silence gap (s) to bridge without flicker (default: 0.38)")
    ap.add_argument("--pair-gap", type=float, default=0.16, help="Max gap (s) allowed inside a 2-word pair (default: 0.16)")
    args = ap.parse_args(argv)

    raw_words = json.load(open(args.src, encoding="utf-8"))
    words = _apply_fixes(raw_words, _parse_fixes(args.fix))
    beats = _group_words(words, max_words=args.max_words, max_chars=args.max_chars, pair_gap=args.pair_gap)

    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: W,Lilita One,{args.size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H82000000,-1,0,0,0,100,100,1.2,0,1,10,4,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for k, b in enumerate(beats):
        if k + 1 < len(beats) and beats[k + 1]["s"] - b["e"] < args.gap:
            end = beats[k + 1]["s"]
        else:
            end = b["e"] + 0.10
        txt = b["w"].replace("{", "(").replace("}", ")")
        lines.append(
            f"Dialogue: 0,{_ts(b['s'])},{_ts(end)},W,,0,0,0,,"
            f"{{\\pos(540,{args.y})\\fscx88\\fscy88\\t(0,70,\\fscx100\\fscy100)}}{txt}"
        )
    with open(args.dst, "w", encoding="utf-8") as fh:
        fh.write(head + "\n".join(lines) + "\n")
    print(f"{len(words)} words -> {len(lines)} caption beats (max {args.max_words} w/beat, y={args.y}) -> {args.dst}")

if __name__ == "__main__":
    main(sys.argv[1:])
