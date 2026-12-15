import os
import pandas as pd
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

CSV_PATH = os.path.join("outputs", "task6_gpac_25_manual.csv")
OUT_REPORT = os.path.join("outputs", "task6_gpac_evaluation.md")

def main():
    df = pd.read_csv(CSV_PATH, encoding="utf-8-sig")
    y_true = df["Gold_Tag"].astype(str).str.strip()
    y_pred = df["Predicted_Tag"].astype(str).str.strip()

    acc = accuracy_score(y_true, y_pred) * 100
    _, _, macro_f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )

    # Collect GPAC mistakes so you can include 1-2 in Task 7 Error Analysis
    mistakes = df[y_true != y_pred]

    lines = [
        "# Task 6B: Out-of-Domain GPAC Evaluation (25 Manually Annotated Sentences)\n",
        f"- **Evaluated Sentences:** {df['Sentence_ID'].nunique()}",
        f"- **Evaluated Tokens:** {len(df)}",
        f"- **Out-of-Domain Accuracy:** **{acc:.2f}%**",
        f"- **Out-of-Domain Macro F1:** **{macro_f1 * 100:.2f}%**",
        f"- **Misclassified Tokens:** {len(mistakes)} / {len(df)}\n",
        "## Sample GPAC Errors (for Task 7 Domain-Shift Analysis)",
    ]

    for _, r in mistakes.head(5).iterrows():
        lines.append(
            f"- Sentence `{r['Sentence_ID']}`: Word **`{r['Word']}`** — Gold: `{r['Gold_Tag']}`, Predicted: `{r['Predicted_Tag']}`"
        )

    with open(OUT_REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("\n".join(lines))
    print(f"\nSaved {OUT_REPORT}")

if __name__ == "__main__":
    main()
