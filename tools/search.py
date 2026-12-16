"""Read the public catalogue offline. Never follows any external links."""
import argparse
import json
from pathlib import Path
import sys
if __package__:
    from .watch import TERMS
else:
    from watch import TERMS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="*", help="words that must all occur (English or Chinese)")
    parser.add_argument("--model", default="", help="case-insensitive part of a model or product name")
    parser.add_argument("--kind", choices=("demo", "mixed", "benchmark", "study", "report"))
    parser.add_argument("--category", choices=("audio", "video", "image", "robot"))
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--zh", action="store_true", help="display Chinese summaries")
    args = parser.parse_args()
    data = json.loads((Path(__file__).resolve().parents[1] / "data/cases.json").read_text(encoding="utf-8"))
    matches = []
    for x in data:
        if args.category and args.category != x["category"]:
            continue
        if args.kind and args.kind != x["kind"]:
            continue
        if not any(args.model.casefold() in model.casefold() for model in x["models"]):
            continue
        fields = [x["id"], x["input"], x["result"], x["zh"]["input"], x["zh"]["result"],
                  x["category"], x["creator"], *x["models"], TERMS.get(x["id"],"")]
        text = " ".join(fields).casefold()
        if all(word.casefold() in text for phrase in args.query for word in phrase.split()):
            matches.append(x)
    if args.json:
        print(json.dumps(matches, ensure_ascii=False, indent=2))
    else:
        for x in matches:
            s = x["zh"] if args.zh else x
            print(f'{s["input"]} [{", ".join(x["models"])}]\n{s["result"].replace("**","")}\n{x["source"]}')
            for key, href in x["more"].items():
                print(f"  {key} · {href}")
            print()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
