"""
Task 3: From-scratch Log-Space Viterbi Decoder for First-Order HMM POS Tagging.

Complexity:
    Time:  O(n * |T|^2)
    Space: O(n * |T|)
"""

import numpy as np

from src.text_utils import classify_unk, normalize_amharic


def map_words_to_ids(words, word_to_idx):
    """
    Normalize raw word tokens and map them to vocabulary indices.
    Out-of-vocabulary words are mapped to their morphological <UNK_*> class.
    """
    word_ids = []
    mapped_tokens = []
    is_unk = []

    for w in words:
        nw = normalize_amharic(w)
        if nw in word_to_idx:
            word_ids.append(word_to_idx[nw])
            mapped_tokens.append(nw)
            is_unk.append(False)
        else:
            unk_cls = classify_unk(nw)
            word_ids.append(word_to_idx[unk_cls])
            mapped_tokens.append(unk_cls)
            is_unk.append(True)

    return word_ids, mapped_tokens, is_unk


def viterbi_initialize(log_pi, log_B, first_word_idx):
    """
    Step 1: Initialization (i = 0)
    V_1(t) = log(pi(t)) + log(B(t, w_1))
    """
    return log_pi + log_B[:, first_word_idx]


def viterbi_recursion(V, bp, log_A, log_B, word_ids):
    """
    Step 2: Recursion (i = 1 ... n-1)
    V_i(t)  = max_{t'} [ V_{i-1}(t') + log(A(t' -> t)) ] + log(B(t, w_i))
    bp_i(t) = argmax_{t'} [ V_{i-1}(t') + log(A(t' -> t)) ]
    """
    for i in range(1, len(word_ids)):
        scores = V[i - 1, :, np.newaxis] + log_A
        bp[i] = np.argmax(scores, axis=0)
        V[i] = np.max(scores, axis=0) + log_B[:, word_ids[i]]
    return V, bp


def viterbi_terminate(V):
    """
    Step 3: Termination
    t_n* = argmax_t V_n(t)
    """
    best_last_tag = int(np.argmax(V[-1]))
    best_log_prob = float(V[-1, best_last_tag])
    return best_last_tag, best_log_prob


def viterbi_backtrack(bp, best_last_tag):
    """
    Step 4: Backtracking (i = n-1 ... 1)
    t_{i-1}* = bp_i(t_i*)
    """
    n = bp.shape[0]
    best_path = [0] * n
    best_path[-1] = best_last_tag
    for i in range(n - 1, 0, -1):
        best_path[i - 1] = int(bp[i, best_path[i]])
    return best_path


def viterbi_decode(
    words, log_pi, log_A, log_B, word_to_idx, idx_to_tag, return_tables=False
):
    """
    Decode a sequence of words into the most likely POS tag sequence.

    Returns:
        pred_tags (list[str]), best_log_prob (float), is_unk (list[bool])
        If return_tables=True, also returns (V, bp, word_ids, mapped_tokens).
    """
    n = len(words)
    if n == 0:
        if return_tables:
            return [], 0.0, [], None, None, [], []
        return [], 0.0, []

    num_tags = log_pi.shape[0]
    word_ids, mapped_tokens, is_unk = map_words_to_ids(words, word_to_idx)

    V = np.zeros((n, num_tags), dtype=np.float64)
    bp = np.zeros((n, num_tags), dtype=np.int32)

    # 1. Initialization
    V[0] = viterbi_initialize(log_pi, log_B, word_ids[0])

    # 2. Recursion
    V, bp = viterbi_recursion(V, bp, log_A, log_B, word_ids)

    # 3. Termination
    best_last_tag, best_log_prob = viterbi_terminate(V)

    # 4. Backtracking
    best_path_ids = viterbi_backtrack(bp, best_last_tag)
    pred_tags = [idx_to_tag[idx] for idx in best_path_ids]

    if return_tables:
        return pred_tags, best_log_prob, is_unk, V, bp, word_ids, mapped_tokens
    return pred_tags, best_log_prob, is_unk


def raw_probability_path_score(word_ids, tag_ids, pi, A, B):
    """
    Compute the raw (non-log) joint probability P(W, T) along a tag path.
    Demonstrates float64 underflow on long sentences.
    """
    prob = float(pi[tag_ids[0]]) * float(B[tag_ids[0], word_ids[0]])
    for i in range(1, len(word_ids)):
        prob *= float(A[tag_ids[i - 1], tag_ids[i]]) * float(B[tag_ids[i], word_ids[i]])
    return prob
