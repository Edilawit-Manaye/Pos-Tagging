"""
Task 2 CLI: Train the First-Order HMM on processed_data/train.json,
tune (k, alpha_A, alpha_B) strictly on processed_data/val.json,
save the frozen model to model/, and export all deliverables to outputs/.
"""

import os
import pandas as pd

from src.hmm_model import (
    estimate_hmm_parameters,
    evaluate_accuracy,
    load_sentences,
    save_model_and_deliverables,
)

DATA_DIR = "processed_data"
K_CANDIDATES = [1, 2]
ALPHA_A_CANDIDATES = [0.1, 0.01]
ALPHA_B_CANDIDATES = [1.0, 0.1, 0.01, 0.001, 0.0001]


def main():
    train_sents = load_sentences(os.path.join(DATA_DIR, "train.json"))
    val_sents = load_sentences(os.path.join(DATA_DIR, "val.json"))

    print(f"Loaded {len(train_sents)} training sentences and {len(val_sents)} validation sentences.")
    print("\n=== VALIDATION TUNING (k, alpha_A, alpha_B) ===")

    results = []
    best_model = None
    best_acc = -1.0

    for k in K_CANDIDATES:
        for alpha_A in ALPHA_A_CANDIDATES:
            for alpha_B in ALPHA_B_CANDIDATES:
                model = estimate_hmm_parameters(
                    train_sents, k=k, alpha_A=alpha_A, alpha_B=alpha_B
                )
                metrics = evaluate_accuracy(model, val_sents)
                row = {
                    "k": k,
                    "alpha_A": alpha_A,
                    "alpha_B": alpha_B,
                    "vocab_size": len(model["vocab"]),
                    "val_overall_acc": round(metrics["overall_acc"] * 100, 2),
                    "val_known_acc": round(metrics["known_acc"] * 100, 2),
                    "val_unk_acc": round(metrics["unk_acc"] * 100, 2),
                    "val_unk_rate": round(metrics["unk_rate"] * 100, 2),
                }
                results.append(row)
                print(
                    f"k={k}, alpha_A={alpha_A:<4}, alpha_B={alpha_B:<6} | |V|={row['vocab_size']:<5} | "
                    f"Val Acc={row['val_overall_acc']:6.2f}% "
                    f"(Known={row['val_known_acc']:6.2f}%, UNK={row['val_unk_acc']:5.2f}%, "
                    f"UNK rate={row['val_unk_rate']:5.2f}%)"
                )
                if metrics["overall_acc"] > best_acc:
                    best_acc = metrics["overall_acc"]
                    best_model = model

    tuning_df = pd.DataFrame(results).sort_values("val_overall_acc", ascending=False)
    print("\n=== BEST VALIDATION CONFIGURATION ===")
    print(
        f"Best k = {best_model['k']}, alpha_A = {best_model['alpha_A']}, "
        f"alpha_B = {best_model['alpha_B']}, Validation Accuracy = {best_acc * 100:.2f}%"
    )

    save_model_and_deliverables(best_model, tuning_df, model_dir="model", output_dir="outputs")
    print("Saved model to 'model/' and all Task 2 deliverables to 'outputs/'.")


if __name__ == "__main__":
    main()
