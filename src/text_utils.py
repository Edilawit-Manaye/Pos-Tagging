"""
Amharic text normalization (homophone unification) and morphological
unknown-word (<UNK>) classification aligned with the WIC POS tagset.
"""

# Canonical Amharic Ge'ez homophone normalization map
# Unifies ሐ/ኀ/ሃ -> ሀ, ሠ -> ሰ, ዐ/ኣ -> አ, ፀ -> ጸ across vowel orders.
HOMOPHONE_MAP = str.maketrans({
    "ሐ": "ሀ", "ሑ": "ሁ", "ሒ": "ሂ", "ሓ": "ሀ", "ሔ": "ሄ", "ሕ": "ህ", "ሖ": "ሆ", "ሗ": "ኋ",
    "ኀ": "ሀ", "ኁ": "ሁ", "ኂ": "ሂ", "ኃ": "ሀ", "ኄ": "ሄ", "ኅ": "ህ", "ኆ": "ሆ", "ኈ": "ሆ",
    "ሃ": "ሀ",
    "ሠ": "ሰ", "ሡ": "ሱ", "ሢ": "ሲ", "ሣ": "ሳ", "ሤ": "ሴ", "ሥ": "ስ", "ሦ": "ሶ", "ሧ": "ሷ",
    "ዐ": "አ", "ዑ": "ኡ", "ዒ": "ኢ", "ዓ": "አ", "ዔ": "ኤ", "ዕ": "እ", "ዖ": "ኦ", "ኣ": "አ",
    "ፀ": "ጸ", "ፁ": "ጹ", "ፂ": "ጺ", "ፃ": "ጻ", "ፄ": "ጼ", "ፅ": "ጽ", "ፆ": "ጾ",
})

ETH_DIGITS = set("0123456789፩፪፫፬፭፮፯፰፱፲፳፴፵፶፷፸፹፺፻፼")
PUNC_CHARS = set("።፣፤፥፦፧፨.,!?;:\"'()[]{}«»-–—/%")

PREP_PREFIXES = ("በ", "ለ", "ከ", "የ", "ወደ", "እንደ", "ስለ", "እስከ", "ያለ")
VREL_PREFIXES = ("የሚ", "የማይ", "የማ", "የተ", "የምት", "የምን", "የም")
VP_PREFIXES = (
    "እንዲ", "እንደሚ", "ሲ", "ቢ", "ሊ", "ሳይ", "ባይ", "እስኪ",
    "በመ", "ለመ", "ከመ", "እየ", "ስለሚ", "በሚ", "ለሚ", "ከሚ",
)
CONJ_SUFFIXES = ("ና", "ም")
VERB_SUFFIXES = (
    "አል", "አለች", "አሉ", "አለሁ", "አለን", "አላችሁ",
    "ታል", "ች", "ኩ", "ሁ", "ን", "ዋል", "ነው", "ናት", "ናቸው", "ነበር", "ነበሩ",
)
NOUN_SUFFIXES = ("ዎች", "ኦች", "ነት", "አችን", "አቸው", "ውያን", "ዊ", "ዋ", "ቱ", "ያ")

UNK_CLASSES = [
    "<UNK_ORD>",
    "<UNK_NUMP>",
    "<UNK_NUM>",
    "<UNK_PUNC>",
    "<UNK_VREL>",
    "<UNK_VPC>",
    "<UNK_VP>",
    "<UNK_PC>",
    "<UNK_PREP>",
    "<UNK_CONJ>",
    "<UNK_NOUN_SUF>",
    "<UNK_VERB_SUF>",
    "<UNK_OTHER>",
]


def normalize_amharic(word: str) -> str:
    """Normalize Amharic homophonous characters to their canonical forms."""
    return word.translate(HOMOPHONE_MAP)


def classify_unk(word: str) -> str:
    """
    Assign an unseen or rare Amharic word to a morphological <UNK> class
    based on digits, punctuation, and Amharic prefix/suffix structure.
    """
    norm_word = normalize_amharic(word)

    if any(ch in ETH_DIGITS for ch in norm_word):
        if norm_word.endswith("ኛ"):
            return "<UNK_ORD>"
        if norm_word.startswith(PREP_PREFIXES):
            return "<UNK_NUMP>"
        return "<UNK_NUM>"

    if norm_word and all(ch in PUNC_CHARS for ch in norm_word):
        return "<UNK_PUNC>"

    if len(norm_word) >= 4 and norm_word.startswith(VREL_PREFIXES):
        return "<UNK_VREL>"

    if len(norm_word) >= 4 and norm_word.startswith(VP_PREFIXES):
        if norm_word.endswith(CONJ_SUFFIXES):
            return "<UNK_VPC>"
        return "<UNK_VP>"

    if len(norm_word) >= 3 and norm_word.startswith(PREP_PREFIXES):
        if norm_word.endswith(CONJ_SUFFIXES):
            return "<UNK_PC>"
        return "<UNK_PREP>"

    if len(norm_word) >= 3 and norm_word.endswith(CONJ_SUFFIXES):
        return "<UNK_CONJ>"

    if len(norm_word) >= 4 and norm_word.endswith(NOUN_SUFFIXES):
        return "<UNK_NOUN_SUF>"

    if len(norm_word) >= 3 and norm_word.endswith(VERB_SUFFIXES):
        return "<UNK_VERB_SUF>"

    return "<UNK_OTHER>"
