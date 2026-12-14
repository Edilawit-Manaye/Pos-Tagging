# Task 4: Integrated POS Tagger Demonstration (6 Sentences Not in WIC)

**Loaded Model:** `k=1`, `alpha_A=0.01`, `alpha_B=0.001`, `|T|=31`, `|V|=12280`

## Sentence 1

**Input:** አርቲፊሻል ኢንተለጀንስ የዘመናዊ ቴክኖሎጂ ዋና አንቀሳቃሽ ሆኗል ።

**Summary:** 8 tokens, 3 `<UNK>` tokens, `log P(W, T) = -47.1824`

| # | Word | Predicted Tag | Status | Description |
|---:|---|---|---|---|
| 1 | አርቲፊሻል | `N` | `<UNK_OTHER>` | Noun |
| 2 | ኢንተለጀንስ | `N` | `<UNK_OTHER>` | Noun |
| 3 | የዘመናዊ | `ADJP` | Known | Adjective + Preposition |
| 4 | ቴክኖሎጂ | `N` | Known | Noun |
| 5 | ዋና | `ADJ` | Known | Adjective |
| 6 | አንቀሳቃሽ | `N` | `<UNK_OTHER>` | Noun |
| 7 | ሆኗል | `V` | Known | Verb |
| 8 | ። | `PUNC` | Known | Punctuation |

## Sentence 2

**Input:** ተማሪዎች በቤተ መጽሐፍት ውስጥ ለፈተና በትጋት እያጠኑ ናቸው ።

**Summary:** 9 tokens, 4 `<UNK>` tokens, `log P(W, T) = -50.7362`

| # | Word | Predicted Tag | Status | Description |
|---:|---|---|---|---|
| 1 | ተማሪዎች | `N` | Known | Noun |
| 2 | በቤተ | `NP` | `<UNK_PREP>` | Noun + Preposition |
| 3 | መጽሐፍት | `N` | Known | Noun |
| 4 | ውስጥ | `PREP` | Known | Preposition |
| 5 | ለፈተና | `NPC` | `<UNK_PC>` | Noun + Preposition + Conjunction |
| 6 | በትጋት | `NP` | `<UNK_PREP>` | Noun + Preposition |
| 7 | እያጠኑ | `N` | `<UNK_OTHER>` | Noun |
| 8 | ናቸው | `AUX` | Known | Auxiliary Verb |
| 9 | ። | `PUNC` | Known | Punctuation |

## Sentence 3

**Input:** የአዲስ አበባ ቡና ቤቶች በየቀኑ ብዙ እንግዶችን ያስተናግዳሉ ።

**Summary:** 9 tokens, 3 `<UNK>` tokens, `log P(W, T) = -59.8750`

| # | Word | Predicted Tag | Status | Description |
|---:|---|---|---|---|
| 1 | የአዲስ | `NP` | `<UNK_PREP>` | Noun + Preposition |
| 2 | አበባ | `N` | Known | Noun |
| 3 | ቡና | `N` | Known | Noun |
| 4 | ቤቶች | `N` | Known | Noun |
| 5 | በየቀኑ | `NP` | Known | Noun + Preposition |
| 6 | ብዙ | `ADJ` | Known | Adjective |
| 7 | እንግዶችን | `N` | `<UNK_VERB_SUF>` | Noun |
| 8 | ያስተናግዳሉ | `V` | `<UNK_OTHER>` | Verb |
| 9 | ። | `PUNC` | Known | Punctuation |

## Sentence 4

**Input:** አዲሱ የሞባይል መተግበሪያ ገበሬዎች የገበያ ዋጋን እንዲያውቁ ይረዳል ።

**Summary:** 9 tokens, 2 `<UNK>` tokens, `log P(W, T) = -71.5990`

| # | Word | Predicted Tag | Status | Description |
|---:|---|---|---|---|
| 1 | አዲሱ | `ADJ` | Known | Adjective |
| 2 | የሞባይል | `NP` | Known | Noun + Preposition |
| 3 | መተግበሪያ | `N` | `<UNK_NOUN_SUF>` | Noun |
| 4 | ገበሬዎች | `N` | Known | Noun |
| 5 | የገበያ | `NP` | Known | Noun + Preposition |
| 6 | ዋጋን | `N` | `<UNK_VERB_SUF>` | Noun |
| 7 | እንዲያውቁ | `VP` | Known | Verb + Preposition |
| 8 | ይረዳል | `V` | Known | Verb |
| 9 | ። | `PUNC` | Known | Punctuation |

## Sentence 5

**Input:** የኢትዮጵያ አትሌቶች በዓለም አቀፍ ውድድር ላይ የወርቅ ሜዳሊያ አሸነፉ ።

**Summary:** 10 tokens, 1 `<UNK>` tokens, `log P(W, T) = -73.8233`

| # | Word | Predicted Tag | Status | Description |
|---:|---|---|---|---|
| 1 | የኢትዮጵያ | `NP` | Known | Noun + Preposition |
| 2 | አትሌቶች | `N` | Known | Noun |
| 3 | በዓለም | `NP` | Known | Noun + Preposition |
| 4 | አቀፍ | `N` | Known | Noun |
| 5 | ውድድር | `N` | Known | Noun |
| 6 | ላይ | `PREP` | Known | Preposition |
| 7 | የወርቅ | `NP` | Known | Noun + Preposition |
| 8 | ሜዳሊያ | `N` | `<UNK_NOUN_SUF>` | Noun |
| 9 | አሸነፉ | `V` | Known | Verb |
| 10 | ። | `PUNC` | Known | Punctuation |

## Sentence 6

**Input:** ንጹህ የመጠጥ ውሃ ለማህበረሰብ ጤና እጅግ አስፈላጊ ነው ።

**Summary:** 9 tokens, 2 `<UNK>` tokens, `log P(W, T) = -59.5669`

| # | Word | Predicted Tag | Status | Description |
|---:|---|---|---|---|
| 1 | ንጹህ | `ADJ` | Known | Adjective |
| 2 | የመጠጥ | `NP` | Known | Noun + Preposition |
| 3 | ውሃ | `N` | `<UNK_OTHER>` | Noun |
| 4 | ለማህበረሰብ | `NP` | `<UNK_PREP>` | Noun + Preposition |
| 5 | ጤና | `N` | Known | Noun |
| 6 | እጅግ | `ADV` | Known | Adverb |
| 7 | አስፈላጊ | `ADJ` | Known | Adjective |
| 8 | ነው | `AUX` | Known | Auxiliary Verb |
| 9 | ። | `PUNC` | Known | Punctuation |
