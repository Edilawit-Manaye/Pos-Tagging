"""
Task 2: First-Order HMM Parameter Estimation, Separate Add-Alpha Smoothing
(alpha_A for initial/transitions, alpha_B for emissions), Morphological <UNK>
Handling, Model Serialization, and Validation Evaluation.
"""

import json
import os
from collections import Counter

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from src.text_utils import UNK_CLASSES, classify_unk
from src.viterbi import viterbi_decode


def load_sentences(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def build_vocab_and_replace_unk(train_sentences, k):
    """
    Replace training words with frequency <= k by their morphological <UNK_*> class.
    """
    word_counts = Counter(w for sent in train_sentences for w, _ in sent)
    vocab = sorted([w for w, c in word_counts.items() if c > k])
    vocab_set = set(vocab)

    processed_sentences = []
    unk_replaced_count = 0
    for sent in train_sentences:
        new_sent = []
        for w, t in sent:
            if w in vocab_set:
                new_sent.append((w, t))
            else:
                new_sent.append((classify_unk(w), t))
                unk_replaced_count += 1
        processed_sentences.append(new_sent)

    return vocab, processed_sentences, unk_replaced_count


def estimate_hmm_parameters(train_sentences, k=1, alpha_A=0.01, alpha_B=0.001):
    """
    Estimate smoothed pi, A, and B via Maximum Likelihood Estimation (MLE)
    strictly from the training set.
    """
    vocab, proc_sents, unk_count = build_vocab_and_replace_unk(train_sentences, k)

    tags = sorted({t for sent in proc_sents for _, t in sent})
    tag_to_idx = {t: i for i, t in enumerate(tags)}
    idx_to_tag = {i: t for i, t in enumerate(tags)}

    words_with_unk = vocab + UNK_CLASSES
    word_to_idx = {w: i for i, w in enumerate(words_with_unk)}

    num_tags = len(tags)
    num_symbols = len(words_with_unk)  # |V| + |UNK_CLASSES|

    pi_counts = np.zeros(num_tags, dtype=np.float64)
    A_counts = np.zeros((num_tags, num_tags), dtype=np.float64)
    B_counts = np.zeros((num_tags, num_symbols), dtype=np.float64)

    for sent in proc_sents:
        if not sent:
            continue
        pi_counts[tag_to_idx[sent[0][1]]] += 1.0

        for i, (w, t) in enumerate(sent):
            t_idx = tag_to_idx[t]
            w_idx = word_to_idx[w]
            B_counts[t_idx, w_idx] += 1.0

            # Strictly within-sentence transitions
            if i < len(sent) - 1:
                next_t_idx = tag_to_idx[sent[i + 1][1]]
                A_counts[t_idx, next_t_idx] += 1.0

    # Separate add-alpha smoothing
    num_sents = np.sum(pi_counts)
    pi = (pi_counts + alpha_A) / (num_sents + alpha_A * num_tags)

    A_row_sums = np.sum(A_counts, axis=1, keepdims=True)
    A = (A_counts + alpha_A) / (A_row_sums + alpha_A * num_tags)

    B_row_sums = np.sum(B_counts, axis=1, keepdims=True)
    B = (B_counts + alpha_B) / (B_row_sums + alpha_B * num_symbols)

    assert np.isclose(np.sum(pi), 1.0), f"pi does not sum to 1: {np.sum(pi)}"
    assert np.allclose(np.sum(A, axis=1), 1.0), "Rows of A do not sum to 1"
    assert np.allclose(np.sum(B, axis=1), 1.0), "Rows of B do not sum to 1"

    return {
        "k": k,
        "alpha_A": alpha_A,
        "alpha_B": alpha_B,
        "unk_classes": UNK_CLASSES,
        "tags": tags,
        "tag_to_idx": tag_to_idx,
        "idx_to_tag": idx_to_tag,
        "vocab": vocab,
        "words_with_unk": words_with_unk,
        "word_to_idx": word_to_idx,
        "unk_train_tokens": unk_count,
        "pi_counts": pi_counts,
        "A_counts": A_counts,
        "B_counts": B_counts,
        "pi": pi,
        "A": A,
        "B": B,
        "log_pi": np.log(pi),
        "log_A": np.log(A),
        "log_B": np.log(B),
    }


def evaluate_accuracy(model, sentences):
    """Compute overall, known-word, and unknown-word accuracy on tagged sentences."""
    total = correct = 0
    known_total = known_correct = 0
    unk_total = unk_correct = 0

    for sent in sentences:
        words = [w for w, _ in sent]
        gold_tags = [t for _, t in sent]
        pred_tags, _, is_unk = viterbi_decode(
            words,
            model["log_pi"],
            model["log_A"],
            model["log_B"],
            model["word_to_idx"],
            model["idx_to_tag"],
        )
        for g, p, u in zip(gold_tags, pred_tags, is_unk):
            total += 1
            hit = int(g == p)
            correct += hit
            if u:
                unk_total += 1
                unk_correct += hit
            else:
                known_total += 1
                known_correct += hit

    return {
        "overall_acc": correct / total if total else 0.0,
        "known_acc": known_correct / known_total if known_total else 0.0,
        "unk_acc": unk_correct / unk_total if unk_total else 0.0,
        "unk_rate": unk_total / total if total else 0.0,
    }


def save_model_and_deliverables(model, tuning_df, model_dir="model", output_dir="outputs"):
    """Save trained parameters to disk and export all Task 2 tables and plots."""
    os.makedirs(model_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)

    tags = model["tags"]
    words_with_unk = model["words_with_unk"]

    # Frozen model artifacts
    np.savez_compressed(
        os.path.join(model_dir, "hmm_params.npz"),
        pi=model["pi"],
        A=model["A"],
        B=model["B"],
        log_pi=model["log_pi"],
        log_A=model["log_A"],
        log_B=model["log_B"],
    )
    meta = {
        "k": model["k"],
        "alpha_A": model["alpha_A"],
        "alpha_B": model["alpha_B"],
        "unk_classes": model["unk_classes"],
        "tags": tags,
        "vocab": model["vocab"],
        "words_with_unk": words_with_unk,
        "unk_train_tokens": model["unk_train_tokens"],
    }
    with open(os.path.join(model_dir, "hmm_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    # Validation tuning results
    tuning_df.to_csv(os.path.join(output_dir, "validation_tuning.csv"), index=False)

    # Initial probabilities (pi)
    pi_df = pd.DataFrame({
        "Tag": tags,
        "Start_Count": model["pi_counts"].astype(int),
        "Pi_Prob": model["pi"],
        "Log_Pi": model["log_pi"],
    }).sort_values("Pi_Prob", ascending=False)
    pi_df.to_csv(os.path.join(output_dir, "pi_table.csv"), index=False)

    # Transition matrix (A) CSV + Heatmap
    A_df = pd.DataFrame(model["A"], index=tags, columns=tags)
    A_df.to_csv(os.path.join(output_dir, "A_matrix.csv"))

    plt.figure(figsize=(14, 12))
    sns.heatmap(
        A_df,
        cmap="YlGnBu",
        xticklabels=True,
        yticklabels=True,
        linewidths=0.2,
        cbar_kws={"label": "Transition Probability A(t' -> t)"},
    )
    plt.title(
        f"HMM Transition Probability Matrix A "
        f"(k={model['k']}, alpha_A={model['alpha_A']}, alpha_B={model['alpha_B']})"
    )
    plt.xlabel("Next Tag (t)")
    plt.ylabel("Previous Tag (t')")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "A_heatmap.png"), dpi=300)
    plt.close()

    # Emission top-10 words per tag + full B JSON
    top_rows = []
    full_B = {}
    for t_idx, tag in enumerate(tags):
        probs = model["B"][t_idx]
        counts = model["B_counts"][t_idx]
        top_indices = np.argsort(probs)[::-1][:10]
        for rank, w_idx in enumerate(top_indices, start=1):
            top_rows.append({
                "Tag": tag,
                "Rank": rank,
                "Word": words_with_unk[w_idx],
                "Train_Count": int(counts[w_idx]),
                "Emission_Prob": float(probs[w_idx]),
            })
        full_B[tag] = {
            "unseen_smoothed_prob": float(
                model["alpha_B"] / (np.sum(counts) + model["alpha_B"] * len(words_with_unk))
            ),
            "emissions": {
                words_with_unk[w_idx]: float(probs[w_idx])
                for w_idx in np.where(counts > 0)[0]
            },
        }
        for unk_cls in model["unk_classes"]:
            u_idx = model["word_to_idx"][unk_cls]
            full_B[tag]["emissions"][unk_cls] = float(probs[u_idx])

    B_top_df = pd.DataFrame(top_rows)
    B_top_df.to_csv(
        os.path.join(output_dir, "B_top_words.csv"), index=False, encoding="utf-8-sig"
    )
    with open(os.path.join(output_dir, "B_full.json"), "w", encoding="utf-8") as f:
        json.dump(full_B, f, ensure_ascii=False, indent=2)

    return pi_df, A_df, B_top_df


def load_saved_model(model_dir="model"):
    """Load frozen HMM parameters and metadata from disk (no retraining)."""
    params = np.load(os.path.join(model_dir, "hmm_params.npz"))
    with open(os.path.join(model_dir, "hmm_meta.json"), "r", encoding="utf-8") as f:
        meta = json.load(f)

    tags = meta["tags"]
    words_with_unk = meta["words_with_unk"]
    return {
        "k": meta["k"],
        "alpha_A": meta["alpha_A"],
        "alpha_B": meta["alpha_B"],
        "unk_classes": meta["unk_classes"],
        "tags": tags,
        "tag_to_idx": {t: i for i, t in enumerate(tags)},
        "idx_to_tag": {i: t for i, t in enumerate(tags)},
        "vocab": meta["vocab"],
        "words_with_unk": words_with_unk,
        "word_to_idx": {w: i for i, w in enumerate(words_with_unk)},
        "pi": params["pi"],
        "A": params["A"],
        "B": params["B"],
        "log_pi": params["log_pi"],
        "log_A": params["log_A"],
        "log_B": params["log_B"],
    }
