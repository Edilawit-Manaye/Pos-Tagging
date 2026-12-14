"""
Task 3 CLI:
1. Worked Viterbi example on a 4-word Amharic sentence -> outputs/viterbi_worked_example.md
2. Tagged output on 4 Amharic sentences (showing morphological <UNK_*> classes)
3. Float64 underflow demonstration hitting exact 0.0 on long WIC test sequences
"""

import json
import os

import numpy as np

from src.hmm_model import load_saved_model
from src.viterbi import raw_probability_path_score, viterbi_decode

DATA_DIR = "processed_data"
OUTPUT_DIR = "outputs"


def export_worked_example(model, sentence_words):
    tags = model["tags"]
    pred_tags, best_log_prob, is_unk, V, bp, word_ids, mapped_tokens = viterbi_decode(
        sentence_words,
        model["log_pi"],
        model["log_A"],
        model["log_B"],
        model["word_to_idx"],
        model["idx_to_tag"],
        return_tables=True,
    )

    lines = ["# Task 3: Worked Viterbi Decoding Example\n"]
    display_words = [
        f"{w} (`{m}`)" if u else w
        for w, m, u in zip(sentence_words, mapped_tokens, is_unk)
    ]
    lines.append(
        f"**Sentence ({len(sentence_words)} words):** " + " ".join(display_words) + "\n"
    )
    lines.append(f"**Predicted Tag Sequence:** `{' '.join(pred_tags)}`\n")
    lines.append(f"**Best Log-Probability Score:** `{best_log_prob:.6f}`\n")

    lines.append("## 1. Initial Probabilities (log pi) and Emissions (log B)\n")
    lines.append(
        "| Tag | log pi(t) | "
        + " | ".join(f"log B(t, {w})" for w in sentence_words)
        + " |"
    )
    lines.append("|---|---:|" + "---:|" * len(sentence_words))
    for t_idx, tag in enumerate(tags):
        b_vals = " | ".join(f"{model['log_B'][t_idx, wid]:.4f}" for wid in word_ids)
        lines.append(f"| {tag} | {model['log_pi'][t_idx]:.4f} | {b_vals} |")

    lines.append("\n## 2. Viterbi Matrix V (log space)\n")
    lines.append(
        "| Tag | "
        + " | ".join(f"i={i + 1}: {w}" for i, w in enumerate(sentence_words))
        + " |"
    )
    lines.append("|---|" + "---:|" * len(sentence_words))
    for t_idx, tag in enumerate(tags):
        v_vals = " | ".join(f"{V[i, t_idx]:.4f}" for i in range(len(sentence_words)))
        lines.append(f"| {tag} | {v_vals} |")

    lines.append("\n## 3. Backpointer Matrix (bp)\n")
    lines.append(
        "| Tag | "
        + " | ".join(
            f"bp_{i + 1} ({sentence_words[i]})" for i in range(1, len(sentence_words))
        )
        + " |"
    )
    lines.append("|---|" + ":---:|" * (len(sentence_words) - 1))
    for t_idx, tag in enumerate(tags):
        bp_vals = " | ".join(tags[bp[i, t_idx]] for i in range(1, len(sentence_words)))
        lines.append(f"| {tag} | {bp_vals} |")

    lines.append("\n## 4. Termination, Backtracking & Optimal Path Verification\n")
    last_idx = int(np.argmax(V[-1]))
    lines.append(
        f"- **Termination:** `argmax_t V_{len(sentence_words)}(t) = {tags[last_idx]}` "
        f"(score `{V[-1, last_idx]:.6f}`)"
    )
    path_ids = [model["tag_to_idx"][t] for t in pred_tags]
    for i in range(len(sentence_words) - 1, 0, -1):
        lines.append(
            f"- **Backtrack i={i + 1} -> i={i}:** `bp_{i + 1}({tags[path_ids[i]]}) = {tags[path_ids[i - 1]]}`"
        )

    lines.append(
        "\n| Step | Word | Mapped Token | Winning Tag | Prev Tag | log pi / log A | log B | Cumulative V |"
    )
    lines.append("|---:|---|---|---|---|---:|---:|---:|")
    running = model["log_pi"][path_ids[0]] + model["log_B"][path_ids[0], word_ids[0]]
    lines.append(
        f"| 1 | {sentence_words[0]} | {mapped_tokens[0]} | {pred_tags[0]} | START | "
        f"{model['log_pi'][path_ids[0]]:.4f} | {model['log_B'][path_ids[0], word_ids[0]]:.4f} | {running:.4f} |"
    )
    for i in range(1, len(sentence_words)):
        la = model["log_A"][path_ids[i - 1], path_ids[i]]
        lb = model["log_B"][path_ids[i], word_ids[i]]
        running += la + lb
        lines.append(
            f"| {i + 1} | {sentence_words[i]} | {mapped_tokens[i]} | {pred_tags[i]} | {pred_tags[i - 1]} | "
            f"{la:.4f} | {lb:.4f} | {running:.4f} |"
        )
    assert np.isclose(running, best_log_prob), "Hand trace mismatch!"

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, "viterbi_worked_example.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Saved worked example to {out_path}")
    print("Predicted:", " ".join(f"{w}/{t}" for w, t in zip(sentence_words, pred_tags)))


def main():
    model = load_saved_model("model")

    print("=== 1. WORKED EXAMPLE ===")
    export_worked_example(model, ["ኢትዮጵያ", "ሰላም", "ትፈልጋለች", "።"])

    print("\n=== 2. SAMPLE AMHARIC SENTENCES ===")
    samples = [
        ["ኢትዮጵያ", "ውብ", "ሀገር", "ናት", "።"],
        ["ተማሪዎች", "ትምህርት", "ቤት", "ሄዱ", "።"],
        ["አዲስ", "አበባ", "የኢትዮጵያ", "ዋና", "ከተማ", "ናት", "።"],
        ["የስማርትፎን", "ቴክኖሎጂ", "በፍጥነት", "እያደገ", "ነው", "።"],
    ]
    for idx, sent in enumerate(samples, start=1):
        pred_tags, log_prob, is_unk, _, _, _, mapped = viterbi_decode(
            sent,
            model["log_pi"],
            model["log_A"],
            model["log_B"],
            model["word_to_idx"],
            model["idx_to_tag"],
            return_tables=True,
        )
        print(f"\nSentence {idx} (log-score = {log_prob:.4f}):")
        for w, m, t, u in zip(sent, mapped, pred_tags, is_unk):
            flag = f" [{m}]" if u else ""
            print(f"  {w}{flag:<16} -> {t}")

    print("\n=== 3. FLOAT64 UNDERFLOW DEMONSTRATION ===")
    with open(os.path.join(DATA_DIR, "test.json"), "r", encoding="utf-8") as f:
        test_sents = json.load(f)

    by_len = sorted(test_sents, key=len, reverse=True)
    cases = [
        ("Longest single WIC test sentence", [w for w, _ in by_len[0]]),
        (
            "Two longest WIC test sentences combined",
            [w for s in by_len[:2] for w, _ in s],
        ),
    ]
    for label, words in cases:
        pred_tags, log_prob, _, _, _, word_ids, _ = viterbi_decode(
            words,
            model["log_pi"],
            model["log_A"],
            model["log_B"],
            model["word_to_idx"],
            model["idx_to_tag"],
            return_tables=True,
        )
        tag_ids = [model["tag_to_idx"][t] for t in pred_tags]
        raw_prob = raw_probability_path_score(
            word_ids, tag_ids, model["pi"], model["A"], model["B"]
        )
        print(f"\n{label} ({len(words)} tokens):")
        print(f"  Raw probability product P(W, T) : {raw_prob}")
        print(f"  Log-space score log P(W, T)     : {log_prob:.6f}")


if __name__ == "__main__":
    main()
