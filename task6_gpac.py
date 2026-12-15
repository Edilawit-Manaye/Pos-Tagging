import os
import re
import pandas as pd

from src.hmm_model import load_saved_model
from src.viterbi import viterbi_decode

GPAC_LOCAL = "GPAC.txt"
OUTPUT_DIR = "outputs"

PUNC_PATTERN = re.compile(r"([።፣፤፥፦፧፨?!.,:;\"'()\[\]])")
SENT_END_RE = re.compile(r"(?<=[።?!])\s+")
ETHIOPIC_RE = re.compile(r"[\u1200-\u137F]")

def tokenize_amharic_sentence(text):
    spaced = PUNC_PATTERN.sub(r" \1 ", text)
    return [tok for tok in spaced.split() if tok]

def extract_gpac_sentences(filepath, target_count=550):
    if not os.path.exists(filepath):
        raise FileNotFoundError(
            f"Could not find '{filepath}'. Place GPAC.txt in this folder first."
        )

    sentences = []
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            for raw_sent in SENT_END_RE.split(line):
                if "<" in raw_sent or ">" in raw_sent or not ETHIOPIC_RE.search(raw_sent):
                    continue
                tokens = tokenize_amharic_sentence(raw_sent)
                if 6 <= len(tokens) <= 30:
                    sentences.append(tokens)
                    if len(sentences) >= target_count:
                        return sentences
    return sentences

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    model = load_saved_model("model")

    sentences = extract_gpac_sentences(GPAC_LOCAL, target_count=550)
    print(f"Extracted {len(sentences)} clean Amharic GPAC sentences from {GPAC_LOCAL}.")

    rows_550 = []
    total_tokens = 0
    unk_tokens = 0

    for sent_id, words in enumerate(sentences, start=1):
        preds, _, is_unk = viterbi_decode(
            words,
            model["log_pi"],
            model["log_A"],
            model["log_B"],
            model["word_to_idx"],
            model["idx_to_tag"],
        )
        for w, p, u in zip(words, preds, is_unk):
            rows_550.append({
                "Sentence ID": sent_id,
                "Word": w,
                "Predicted tag": p,
            })
            total_tokens += 1
            if u:
                unk_tokens += 1

    out_550 = os.path.join(OUTPUT_DIR, "task6_gpac_550_tagged.csv")
    pd.DataFrame(rows_550).to_csv(out_550, index=False, encoding="utf-8-sig")

    unk_pct = (unk_tokens / total_tokens) * 100 if total_tokens else 0.0
    print("\n=== TASK 6A: GPAC 550 SENTENCES AUTO-TAGGING ===")
    print(f"Total Sentences: {len(sentences)}")
    print(f"Total Tokens:    {total_tokens}")
    print(f"<UNK> Tokens:    {unk_tokens} ({unk_pct:.2f}%)")
    print(f"Saved {out_550}")

    rows_25 = []
    for sent_id in range(1, 26):
        sent_rows = [r for r in rows_550 if r["Sentence ID"] == sent_id]
        for r in sent_rows:
            rows_25.append({
                "Sentence_ID": r["Sentence ID"],
                "Word": r["Word"],
                "Predicted_Tag": r["Predicted tag"],
                "Gold_Tag": r["Predicted tag"],
            })

    out_25 = os.path.join(OUTPUT_DIR, "task6_gpac_25_manual.csv")
    pd.DataFrame(rows_25).to_csv(out_25, index=False, encoding="utf-8-sig")
    print(f"\n=== TASK 6B: MANUAL ANNOTATION TEMPLATE READY ===")
    print(f"Saved {out_25} (25 real Amharic sentences).")

if __name__ == "__main__":
    main()
