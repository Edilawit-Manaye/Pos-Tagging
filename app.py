"""
Task 4: Integrated Amharic POS Tagger — Modern Streamlit Web GUI.
- Loads saved HMM parameters from model/ without retraining (@st.cache_resource)
- Tokenizes raw Amharic input using Task 1 rules (src/tokenizer.py)
- Runs from-scratch log-space Viterbi decoding (src/viterbi.py)
- Displays color-coded POS tag chips, <UNK> morphological badges, interactive table,
  6-sentence non-WIC demo tab, Viterbi path inspector, and CSV/TSV export

Run:
    streamlit run app.py
"""

import html
import io
import os

import numpy as np
import pandas as pd
import streamlit as st

from src.hmm_model import load_saved_model
from src.tokenizer import WIC_TAG_DESCRIPTIONS, segment_and_tokenize
from src.viterbi import viterbi_decode

MODEL_DIR = "model"

DEMO_SENTENCES = [
    ("Tech / AI", "አርቲፊሻል ኢንተለጀንስ የዘመናዊ ቴክኖሎጂ ዋና አንቀሳቃሽ ሆኗል ።"),
    ("Education", "ተማሪዎች በቤተ መጽሐፍት ውስጥ ለፈተና በትጋት እያጠኑ ናቸው ።"),
    ("Daily Life", "የአዲስ አበባ ቡና ቤቶች በየቀኑ ብዙ እንግዶችን ያስተናግዳሉ ።"),
    ("Agriculture", "አዲሱ የሞባይል መተግበሪያ ገበሬዎች የገበያ ዋጋን እንዲያውቁ ይረዳል ።"),
    ("Sports", "የኢትዮጵያ አትሌቶች በዓለም አቀፍ ውድድር ላይ የወርቅ ሜዳሊያ አሸነፉ ።"),
    ("Health", "ንጹህ የመጠጥ ውሃ ለማህበረሰብ ጤና እጅግ አስፈላጊ ነው ።"),
]

# Semantic color palette for WIC POS tag families
TAG_FAMILY_COLORS = {
    "NOUN": ("#EFF6FF", "#1D4ED8", "#BFDBFE"),  # Blue
    "VERB": ("#ECFDF5", "#047857", "#A7F3D0"),  # Emerald
    "ADJ": ("#F5F3FF", "#6D28D9", "#DDD6FE"),  # Violet
    "ADV": ("#FFF1F2", "#BE123C", "#FECDD3"),  # Rose
    "FUNC": ("#F0FDFA", "#0F766E", "#99F6E4"),  # Teal (PREP, CONJ, PRON)
    "NUM": ("#ECFEFF", "#0E7490", "#A5F3FC"),  # Cyan
    "PUNC": ("#F1F5F9", "#475569", "#CBD5E1"),  # Slate
    "OTHER": ("#FAF5FF", "#7E22CE", "#E9D5FF"),  # Purple
}


def get_tag_colors(tag: str):
    if tag in {"N", "NP", "NC", "NPC"}:
        return TAG_FAMILY_COLORS["NOUN"]
    if tag in {"V", "VP", "VC", "VPC", "VREL", "VN", "AUX"}:
        return TAG_FAMILY_COLORS["VERB"]
    if tag in {"ADJ", "ADJP", "ADJC", "ADJPC"}:
        return TAG_FAMILY_COLORS["ADJ"]
    if tag == "ADV":
        return TAG_FAMILY_COLORS["ADV"]
    if tag in {"PREP", "PREPC", "CONJ", "PRON", "PRONP", "PRONC", "PRONPC"}:
        return TAG_FAMILY_COLORS["FUNC"]
    if tag in {"NUMCR", "NUMOR", "NUMP", "NUMC", "NUMPC"}:
        return TAG_FAMILY_COLORS["NUM"]
    if tag == "PUNC":
        return TAG_FAMILY_COLORS["PUNC"]
    return TAG_FAMILY_COLORS["OTHER"]


@st.cache_resource(show_spinner="Loading frozen HMM parameters from disk...")
def get_model(model_dir: str):
    return load_saved_model(model_dir)


def decode_sentences(model, text: str):
    tokenized_sents = segment_and_tokenize(text)
    decoded = []
    for sent_idx, tokens in enumerate(tokenized_sents, start=1):
        pred_tags, log_prob, is_unk, V, bp, word_ids, mapped = viterbi_decode(
            tokens,
            model["log_pi"],
            model["log_A"],
            model["log_B"],
            model["word_to_idx"],
            model["idx_to_tag"],
            return_tables=True,
        )
        rows = []
        for tok_idx, (w, t, u, sym) in enumerate(
            zip(tokens, pred_tags, is_unk, mapped), start=1
        ):
            rows.append(
                {
                    "Sentence #": sent_idx,
                    "Token #": tok_idx,
                    "Word": w,
                    "Predicted Tag": t,
                    "Description": WIC_TAG_DESCRIPTIONS.get(t, ""),
                    "Status": "<UNK>" if u else "Known",
                    "Mapped Symbol": sym if u else "—",
                    "_is_unk": u,
                    "_sym": sym,
                }
            )
        decoded.append(
            {
                "sent_idx": sent_idx,
                "tokens": tokens,
                "pred_tags": pred_tags,
                "log_prob": log_prob,
                "is_unk": is_unk,
                "mapped": mapped,
                "V": V,
                "bp": bp,
                "word_ids": word_ids,
                "rows": rows,
            }
        )
    return decoded


def render_token_chips(rows):
    """Render visual HTML cards for each tagged Amharic token."""
    cards = []
    for r in rows:
        bg, fg, border = get_tag_colors(r["Predicted Tag"])
        word_esc = html.escape(r["Word"])
        tag_esc = html.escape(r["Predicted Tag"])
        desc_esc = html.escape(r["Description"])

        if r["_is_unk"]:
            sym_esc = html.escape(r["_sym"])
            unk_badge = f'<span class="unk-badge">{sym_esc}</span>'
            card_cls = "tok-card tok-card-unk"
        else:
            unk_badge = ""
            card_cls = "tok-card"

        cards.append(
            f'<div class="{card_cls}" title="{desc_esc}">'
            f'  <div class="tok-word">{word_esc}</div>'
            f'  <div class="tok-meta">'
            f'    <span class="pos-pill" style="background:{bg}; color:{fg}; border:1px solid {border};">{tag_esc}</span>'
            f"    {unk_badge}"
            f"  </div>"
            f"</div>"
        )
    return '<div class="tok-wrap">' + "".join(cards) + "</div>"


def inject_custom_css():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Ethiopic:wght@400;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Noto Sans Ethiopic', 'Ebrima', 'Nyala', 'Segoe UI', sans-serif;
        }
        .hero-box {
            background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
            color: #FFFFFF;
            padding: 1.4rem 1.8rem;
            border-radius: 14px;
            margin-bottom: 1.2rem;
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.14);
        }
        .hero-title {
            font-size: 1.65rem;
            font-weight: 700;
            margin: 0 0 0.35rem 0;
            letter-spacing: -0.01em;
        }
        .hero-sub {
            font-size: 0.92rem;
            color: #CBD5E1;
            margin: 0;
        }
        .tok-wrap {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            padding: 14px;
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            margin: 0.5rem 0 1rem 0;
        }
        .tok-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 8px 12px;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 6px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
            transition: transform 0.12s ease;
        }
        .tok-card:hover {
            transform: translateY(-2px);
        }
        .tok-card-unk {
            background: #FFFBEB;
            border: 1.5px solid #F59E0B;
        }
        .tok-word {
            font-size: 1.18rem;
            font-weight: 600;
            color: #0F172A;
        }
        .tok-meta {
            display: flex;
            align-items: center;
            gap: 5px;
        }
        .pos-pill {
            font-size: 0.76rem;
            font-weight: 700;
            padding: 2px 8px;
            border-radius: 999px;
            letter-spacing: 0.02em;
        }
        .unk-badge {
            font-size: 0.70rem;
            font-weight: 700;
            padding: 2px 7px;
            border-radius: 999px;
            background: #FEF3C7;
            color: #92400E;
            border: 1px solid #F59E0B;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main():
    st.set_page_config(
        page_title="Amharic HMM POS Tagger",
        page_icon="🇪🇹",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_custom_css()

    if not os.path.exists(os.path.join(MODEL_DIR, "hmm_params.npz")):
        st.error(
            f"Saved HMM parameters not found in `{MODEL_DIR}/`. "
            "Please run `python train_hmm.py` first to train and save the model."
        )
        st.stop()

    model = get_model(MODEL_DIR)

    # Sidebar: Frozen Model Info & Tagset Reference
    with st.sidebar:
        st.header("Model Configuration")
        # st.success(f"Loaded from `{MODEL_DIR}/` (No Retraining)")
        st.markdown(
            f"""
            - **Algorithm:** First-Order HMM + Log-Space Viterbi
            - **Tagset Size (`|T|`):** `{len(model["tags"])}` WIC tags
            - **Vocabulary (`|V|`):** `{len(model["vocab"]):,}` words
            - **Rare-Word Cutoff (`k`):** `{model["k"]}`
            - **Transition Smoothing (`alpha_A`):** `{model["alpha_A"]}`
            - **Emission Smoothing (`alpha_B`):** `{model["alpha_B"]}`
            - **Morphological `<UNK>` Classes:** `{len(model["unk_classes"])}`
            """
        )

        st.divider()
        st.subheader("POS Tag Color Legend")
        legend_html = []
        for label, fam in [
            ("Nouns (N, NP, NC, NPC)", "NOUN"),
            ("Verbs (V, VP, VREL, VN, AUX)", "VERB"),
            ("Adjectives (ADJ, ADJP...)", "ADJ"),
            ("Adverbs (ADV)", "ADV"),
            ("Function (PREP, CONJ, PRON)", "FUNC"),
            ("Numerals (NUMCR, NUMOR...)", "NUM"),
            ("Punctuation (PUNC)", "PUNC"),
        ]:
            bg, fg, border = TAG_FAMILY_COLORS[fam]
            legend_html.append(
                f'<div style="margin-bottom:6px;">'
                f'<span class="pos-pill" style="background:{bg};color:{fg};border:1px solid {border};">{label}</span>'
                f"</div>"
            )
        legend_html.append(
            '<div style="margin-top:8px;"><span class="unk-badge">Amber Border = &lt;UNK&gt; Token</span></div>'
        )
        st.markdown("".join(legend_html), unsafe_allow_html=True)

        st.divider()
        with st.expander("Full 31-Tag WIC Reference"):
            ref_df = pd.DataFrame(
                [
                    {"Tag": t, "Description": WIC_TAG_DESCRIPTIONS.get(t, "")}
                    for t in model["tags"]
                ]
            )
            st.dataframe(ref_df, use_container_width=True, hide_index=True, height=340)

    # Hero Banner
    st.markdown(
        f"""
        <div class="hero-box">
            <div class="hero-title">Amharic Part-of-Speech Tagger</div>
            <div class="hero-sub">
                Supervised First-Order Hidden Markov Model &bull; From-Scratch Log-Space Viterbi Decoder &bull;
                31 WIC POS Tags &bull; {len(model["unk_classes"])} Morphological &lt;UNK&gt; Classes
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_tagger, tab_demo, tab_viterbi = st.tabs(
        [
            "Live POS Tagger",
            "6-Sentence Non-WIC Demo",
            "Viterbi Decoder Inspector",
        ]
    )

    # TAB 1: LIVE POS TAGGER
    with tab_tagger:
        if "amharic_input" not in st.session_state:
            st.session_state.amharic_input = DEMO_SENTENCES[0][1]

        st.markdown("**Quick-Load Non-WIC Sample Sentences:**")
        btn_cols = st.columns(len(DEMO_SENTENCES) + 1)
        for col, (label, sent_text) in zip(btn_cols[:-1], DEMO_SENTENCES):
            if col.button(label, use_container_width=True):
                st.session_state.amharic_input = sent_text
        if btn_cols[-1].button(
            "Load All 6", use_container_width=True, type="secondary"
        ):
            st.session_state.amharic_input = "\n".join(s for _, s in DEMO_SENTENCES)

        user_text = st.text_area(
            "Enter one or more Amharic sentences:",
            key="amharic_input",
            height=110,
            placeholder="የአማርኛ ዓረፍተ ነገር እዚህ ያስገቡ (ለምሳሌ፡ ኢትዮጵያ ውብ ሀገር ናት ።)",
        )

        if user_text.strip():
            decoded = decode_sentences(model, user_text)
            all_rows = [r for d in decoded for r in d["rows"]]
            total_tokens = len(all_rows)
            unk_count = sum(1 for r in all_rows if r["_is_unk"])
            known_count = total_tokens - unk_count
            unk_pct = (unk_count / total_tokens * 100.0) if total_tokens else 0.0
            total_log_prob = sum(d["log_prob"] for d in decoded)

            m1, m2, m3, m4, m5 = st.columns([1, 1, 1, 1.6, 1.6])
            m1.metric("Sentences", len(decoded))
            m2.metric("Total Tokens", total_tokens)
            m3.metric("Known Words", known_count)
            m4.metric("<UNK> Tokens", f"{unk_count}({unk_pct:.1f}%)")
            m5.metric("Total log P(W, T)", f"{total_log_prob:.4f}")

            st.subheader("Annotated Output")
            for d in decoded:
                if len(decoded) > 1:
                    st.caption(
                        f"Sentence {d['sent_idx']}  |  {len(d['tokens'])} tokens  |  log P(W, T) = {d['log_prob']:.4f}"
                    )
                st.markdown(render_token_chips(d["rows"]), unsafe_allow_html=True)

            # Inline copyable format
            inline_lines = [
                " ".join(
                    f"{r['Word']}[{r['_sym']}]/{r['Predicted Tag']}"
                    if r["_is_unk"]
                    else f"{r['Word']}/{r['Predicted Tag']}"
                    for r in d["rows"]
                )
                for d in decoded
            ]
            with st.expander("Inline Tagged Text (Copyable)", expanded=False):
                st.code("\n".join(inline_lines), language="text")

            # Structured Table + Export
            st.subheader("Token-by-Token Breakdown")
            clean_df = pd.DataFrame(all_rows).drop(columns=["_is_unk", "_sym"])
            st.dataframe(clean_df, use_container_width=True, hide_index=True)

            exp1, exp2, _ = st.columns([1, 1, 3])
            csv_bytes = clean_df.to_csv(index=False).encode("utf-8-sig")
            tsv_bytes = clean_df.to_csv(index=False, sep="\t").encode("utf-8-sig")
            exp1.download_button(
                "Download CSV",
                data=csv_bytes,
                file_name="tagged_output.csv",
                mime="text/csv",
                use_container_width=True,
            )
            exp2.download_button(
                "Download TSV",
                data=tsv_bytes,
                file_name="tagged_output.tsv",
                mime="text/tab-separated-values",
                use_container_width=True,
            )
        else:
            st.info(
                "Enter an Amharic sentence above or click a sample button to see live POS tagging."
            )

    # TAB 2: 6-SENTENCE NON-WIC DEMO
    with tab_demo:
        st.subheader("Demonstration on 6 Sentences Not in WIC")
        st.caption(
            "All 6 sentences below are original Amharic sentences verified absent from WIC (train, validation, and test)."
        )

        md_export = [
            "# Task 4: Integrated POS Tagger Demonstration (6 Sentences Not in WIC)\n",
            f"**Model:** `k={model['k']}`, `alpha_A={model['alpha_A']}`, `alpha_B={model['alpha_B']}`, "
            f"`|T|={len(model['tags'])}`, `|V|={len(model['vocab'])}`\n",
        ]

        for idx, (domain, sent_text) in enumerate(DEMO_SENTENCES, start=1):
            d = decode_sentences(model, sent_text)[0]
            unk_c = sum(1 for r in d["rows"] if r["_is_unk"])
            st.markdown(
                f"**{idx}. {domain}** — `{len(d['tokens'])} tokens` | `{unk_c} <UNK>` | `log P(W, T) = {d['log_prob']:.4f}`"
            )
            st.markdown(render_token_chips(d["rows"]), unsafe_allow_html=True)

            md_export.append(f"## Sentence {idx} ({domain})\n**Input:** {sent_text}\n")
            md_export.append("| # | Word | Predicted Tag | Status | Description |")
            md_export.append("|---:|---|---|---|---|")
            for i, r in enumerate(d["rows"], start=1):
                st_str = f"`{r['_sym']}`" if r["_is_unk"] else "Known"
                md_export.append(
                    f"| {i} | {r['Word']} | `{r['Predicted Tag']}` | {st_str} | {r['Description']} |"
                )
            md_export.append("")

        st.download_button(
            "Download 6-Sentence Demo Report (.md)",
            data="\n".join(md_export).encode("utf-8"),
            file_name="task4_demo_results.md",
            mime="text/markdown",
        )

    # TAB 3: VITERBI INSPECTOR (LIVE PRESENTATION AID)
    with tab_viterbi:
        st.subheader("Live Viterbi Path & Trellis Inspector")
        if user_text.strip():
            d0 = decode_sentences(model, user_text)[0]
            words = d0["tokens"]
            tags = model["tags"]
            V = d0["V"]
            bp = d0["bp"]
            word_ids = d0["word_ids"]
            pred_tags = d0["pred_tags"]
            path_ids = [model["tag_to_idx"][t] for t in pred_tags]

            st.markdown(
                f"**Inspecting Sentence 1:** `{' '.join(words)}` -> `{' '.join(pred_tags)}`"
            )

            # Step-by-step optimal path breakdown
            trace = []
            running = float(
                model["log_pi"][path_ids[0]] + model["log_B"][path_ids[0], word_ids[0]]
            )
            trace.append(
                {
                    "Step": 1,
                    "Word": words[0],
                    "Mapped": d0["mapped"][0],
                    "Prev Tag": "START",
                    "Winning Tag": pred_tags[0],
                    "log pi / log A": round(float(model["log_pi"][path_ids[0]]), 4),
                    "log B": round(float(model["log_B"][path_ids[0], word_ids[0]]), 4),
                    "Cumulative V": round(running, 4),
                }
            )
            for i in range(1, len(words)):
                la = float(model["log_A"][path_ids[i - 1], path_ids[i]])
                lb = float(model["log_B"][path_ids[i], word_ids[i]])
                running += la + lb
                trace.append(
                    {
                        "Step": i + 1,
                        "Word": words[i],
                        "Mapped": d0["mapped"][i],
                        "Prev Tag": pred_tags[i - 1],
                        "Winning Tag": pred_tags[i],
                        "log pi / log A": round(la, 4),
                        "log B": round(lb, 4),
                        "Cumulative V": round(running, 4),
                    }
                )

            st.markdown("**Optimal Backtracked Path (Verified Exact Sum):**")
            st.dataframe(pd.DataFrame(trace), use_container_width=True, hide_index=True)

            with st.expander("Full Viterbi Score Matrix V (log space)"):
                V_df = pd.DataFrame(
                    V.T,
                    index=tags,
                    columns=[f"i={i + 1}: {w}" for i, w in enumerate(words)],
                )
                st.dataframe(V_df.round(4), use_container_width=True)

            if len(words) > 1:
                with st.expander("Full Backpointer Matrix (bp)"):
                    bp_labels = [
                        [tags[bp[i, t_idx]] for i in range(1, len(words))]
                        for t_idx in range(len(tags))
                    ]
                    bp_df = pd.DataFrame(
                        bp_labels,
                        index=tags,
                        columns=[
                            f"bp_{i + 1} ({words[i]})" for i in range(1, len(words))
                        ],
                    )
                    st.dataframe(bp_df, use_container_width=True)
        else:
            st.info(
                "Enter a sentence in the 'Live POS Tagger' tab to inspect its Viterbi decoding matrices."
            )


if __name__ == "__main__":
    main()
