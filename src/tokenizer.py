"""
Task 4: Amharic Tokenizer & Sentence Segmenter consistent with Task 1 rules.
- Preserves punctuation tokens (including Amharic ።, ፣, ፤, ፥, ፦, ፧, ፨ and ASCII punctuation)
- Keeps compound sentence enders (።።, ?!, !?) intact
- Keeps numbers with internal commas/decimals (e.g., 1,200 or 3.5) intact
- Segments multi-sentence input on sentence-ending punctuation and newlines
"""

import re

SENTENCE_END_TOKENS = {"።", "?", "!", "።።", "?!", "!?"}

# Order matters: compound punctuation first, then numbers with internal separators,
# then standalone punctuation, then contiguous non-space/non-punctuation word tokens.
TOKEN_PATTERN = re.compile(
    r"።።|\?!|!\?"
    r"|\d+(?:[.,]\d+)*[^\s።፣፤፥፦፧፨.,!?;:\"'()\[\]{}«»]*"
    r"|[።፣፤፥፦፧፨.,!?;:\"'()\[\]{}«»/]"
    r"|[^\s።፣፤፥፦፧፨.,!?;:\"'()\[\]{}«»/]+"
)

# Human-readable descriptions for the 31 WIC POS tags (for GUI/CLI readability)
WIC_TAG_DESCRIPTIONS = {
    "N": "Noun",
    "NP": "Noun + Preposition",
    "NC": "Noun + Conjunction",
    "NPC": "Noun + Preposition + Conjunction",
    "V": "Verb",
    "VP": "Verb + Preposition",
    "VC": "Verb + Conjunction",
    "VPC": "Verb + Preposition + Conjunction",
    "VREL": "Relative Verb",
    "VN": "Verbal Noun",
    "AUX": "Auxiliary Verb",
    "ADJ": "Adjective",
    "ADJP": "Adjective + Preposition",
    "ADJC": "Adjective + Conjunction",
    "ADJPC": "Adjective + Preposition + Conjunction",
    "ADV": "Adverb",
    "PREP": "Preposition",
    "PREPC": "Preposition + Conjunction",
    "CONJ": "Conjunction",
    "PRON": "Pronoun",
    "PRONP": "Pronoun + Preposition",
    "PRONC": "Pronoun + Conjunction",
    "PRONPC": "Pronoun + Preposition + Conjunction",
    "NUMCR": "Cardinal Numeral",
    "NUMOR": "Ordinal Numeral",
    "NUMP": "Numeral + Preposition",
    "NUMC": "Numeral + Conjunction",
    "NUMPC": "Numeral + Preposition + Conjunction",
    "PUNC": "Punctuation",
    "INT": "Interjection",
    "UNC": "Unclassified",
}


def tokenize_sentence(text: str) -> list[str]:
    """Tokenize a single Amharic sentence using Task 1 punctuation-preserving rules."""
    if not text or not text.strip():
        return []
    return TOKEN_PATTERN.findall(text.strip())


def segment_and_tokenize(text: str) -> list[list[str]]:
    """
    Split raw Amharic text (one or more sentences) into a list of tokenized sentences.
    Splits on newlines and sentence-ending punctuation (።, ?, !, ።።, ?!, !?).
    """
    sentences = []
    for line in text.splitlines():
        tokens = tokenize_sentence(line)
        if not tokens:
            continue
        current = []
        for tok in tokens:
            current.append(tok)
            if tok in SENTENCE_END_TOKENS:
                sentences.append(current)
                current = []
        if current:
            sentences.append(current)
    return sentences
