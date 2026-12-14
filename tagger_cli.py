"""
Task 4: Command-Line Amharic POS Tagger (No Retraining).
Loads frozen HMM parameters from model/, tokenizes raw Amharic text with Task 1 rules,
runs log-space Viterbi decoding, and displays predicted tags with <UNK> markers.

Usage:
    python tagger_cli.py                           # Interactive mode
    python tagger_cli.py --text "ኢትዮጵያ ውብ ሀገር ናት ።"
    python tagger_cli.py --demo                    # Run & export 6 non-WIC demo sentences
"""

import argparse
import os

from src.hmm_model import load_saved_model
from src.tokenizer import WIC_TAG_DESCRIPTIONS, segment_and_tokenize
from src.viterbi import viterbi_decode

MODEL_DIR = "model"
OUTPUT_DIR = "outputs"

# Six original Amharic sentences not in WIC (covering technology, daily life, education, economy, sports, health)
NON_WIC_DEMO_SENTENCES = [
    "አርቲፊሻል ኢንተለጀንስ የዘመናዊ ቴክኖሎጂ ዋና አንቀሳቃሽ ሆኗል ።",
    "ተማሪዎች በቤተ መጽሐፍት ውስጥ ለፈተና በትጋት እያጠኑ ናቸው ።",
    "የአዲስ አበባ ቡና ቤቶች በየቀኑ ብዙ እንግዶችን ያስተናግዳሉ ።",
    "አዲሱ የሞባይል መተግበሪያ ገበሬዎች የገበያ ዋጋን እንዲያውቁ ይረዳል ።",
    "የኢትዮጵያ አትሌቶች በዓለም አቀፍ ውድድር ላይ የወርቅ ሜዳሊያ አሸነፉ ።",
    "ንጹህ የመጠጥ ውሃ ለማህበረሰብ ጤና እጅግ አስፈላጊ ነው ።",
]


def tag_text(model, text: str):
    """Segment, tokenize, and Viterbi-decode one or more Amharic sentences."""
    tokenized_sents = segment_and_tokenize(text)
    results = []
    for sent_tokens in tokenized_sents:
        pred_tags, log_prob, is_unk, _, _, _, mapped = viterbi_decode(
            sent_tokens,
            model["log_pi"],
            model["log_A"],
            model["log_B"],
            model["word_to_idx"],
            model["idx_to_tag"],
            return_tables=True,
        )
        rows = []
        for word, tag, unk, sym in zip(sent_tokens, pred_tags, is_unk, mapped):
            rows.append(
                {
                    "word": word,
                    "tag": tag,
                    "description": WIC_TAG_DESCRIPTIONS.get(tag, ""),
                    "is_unk": unk,
                    "mapped": sym if unk else "Known",
                }
            )
        results.append(
            {
                "tokens": sent_tokens,
                "log_prob": log_prob,
                "rows": rows,
            }
        )
    return results


def print_tagged_results(results):
    for s_idx, res in enumerate(results, start=1):
        unk_count = sum(1 for r in res["rows"] if r["is_unk"])
        total = len(res["rows"])
        print(
            f"\nSentence {s_idx} | Tokens: {total} | <UNK>: {unk_count} | log P(W, T): {res['log_prob']:.4f}"
        )
        print(f"{'Word':<22} {'Tag':<8} {'Status':<16} {'Description'}")
        print("-" * 74)
        for r in res["rows"]:
            status = r["mapped"] if r["is_unk"] else "Known"
            print(f"{r['word']:<22} {r['tag']:<8} {status:<16} {r['description']}")


def run_demo(model):
    """Run the tagger on 6 verified non-WIC sentences and export outputs/task4_demo_results.md."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    md_lines = [
        "# Task 4: Integrated POS Tagger Demonstration (6 Sentences Not in WIC)\n",
        f"**Loaded Model:** `k={model['k']}`, `alpha_A={model['alpha_A']}`, `alpha_B={model['alpha_B']}`, "
        f"`|T|={len(model['tags'])}`, `|V|={len(model['vocab'])}`\n",
    ]

    print("=== TASK 4 DEMONSTRATION (6 AMHARIC SENTENCES NOT IN WIC) ===")
    for idx, sentence in enumerate(NON_WIC_DEMO_SENTENCES, start=1):
        res = tag_text(model, sentence)[0]
        unk_count = sum(1 for r in res["rows"] if r["is_unk"])
        print(f"\n[{idx}] {sentence}")
        print(
            f"    Tokens: {len(res['rows'])} | <UNK>: {unk_count} | log P(W, T): {res['log_prob']:.4f}"
        )
        for r in res["rows"]:
            flag = f" [{r['mapped']}]" if r["is_unk"] else ""
            print(f"    {r['word']:<20} -> {r['tag']:<6}{flag}")

        md_lines.append(f"## Sentence {idx}\n")
        md_lines.append(f"**Input:** {sentence}\n")
        md_lines.append(
            f"**Summary:** {len(res['rows'])} tokens, {unk_count} `<UNK>` tokens, "
            f"`log P(W, T) = {res['log_prob']:.4f}`\n"
        )
        md_lines.append("| # | Word | Predicted Tag | Status | Description |")
        md_lines.append("|---:|---|---|---|---|")
        for i, r in enumerate(res["rows"], start=1):
            status = f"`{r['mapped']}`" if r["is_unk"] else "Known"
            md_lines.append(
                f"| {i} | {r['word']} | `{r['tag']}` | {status} | {r['description']} |"
            )
        md_lines.append("")

    out_path = os.path.join(OUTPUT_DIR, "task4_demo_results.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))
    print(f"\nSaved demonstration report to '{out_path}'.")


def main():
    parser = argparse.ArgumentParser(description="Amharic HMM POS Tagger (CLI)")
    parser.add_argument(
        "--model-dir", default=MODEL_DIR, help="Directory with saved HMM parameters"
    )
    parser.add_argument(
        "--text", type=str, help="Tag a single Amharic text string and exit"
    )
    parser.add_argument(
        "--demo", action="store_true", help="Run demonstration on 6 non-WIC sentences"
    )
    args = parser.parse_args()

    model = load_saved_model(args.model_dir)
    print(
        f"Loaded frozen HMM from '{args.model_dir}/' "
        f"(|T|={len(model['tags'])}, |V|={len(model['vocab'])}, "
        f"k={model['k']}, alpha_A={model['alpha_A']}, alpha_B={model['alpha_B']})."
    )

    if args.demo:
        run_demo(model)
        return

    if args.text:
        results = tag_text(model, args.text)
        print_tagged_results(results)
        return

    print("\nInteractive Amharic POS Tagger (type 'exit' or 'quit' to stop):")
    while True:
        try:
            user_input = input("\nAmharic sentence> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break
        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit", "q"}:
            break
        results = tag_text(model, user_input)
        print_tagged_results(results)


if __name__ == "__main__":
    main()
