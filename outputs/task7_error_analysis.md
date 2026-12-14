<<<<<<< HEAD
# Task 7: Error Analysis (WIC Test & GPAC)

### 1. Lexical / Prefix Ambiguity (Known Word)
- **Target Word:** `ህግ` (`Is_UNK = False`)
- **Gold Tag:** `VN` | **Predicted Tag:** `N`
- **Gold Sentence:** በዚህ ረገድ/CONJ የህዝብን/NP ንቃተ ህግ/N ማሳደግ/VN ወሳኝ/N ጉዳይ/N እንደሆነ/VP የጠቀሱት/VP ሚኒስትሩ/N ፤/PUNC ፍትህ/N ሚኒስቴር/N በተያዘውና/VPC በተከታታይ/NP አመታት/N ቅድሚያ/N ከሚሰጣቸው/VP ተግባራት/N አንዱ/NUMCR የንቃተ/N ህግ/VN ማሳደጊያ/VN ስራዎችን/N ማከናወን/VN እንደሆነ/VP አስረድተዋል/V ።/PUNC
- **Predicted Sentence:** በዚህ ረገድ/NP የህዝብን/NP ንቃተ ህግ/N ማሳደግ/VN ወሳኝ/ADJ ጉዳይ/N እንደሆነ/VP የጠቀሱት/VREL ሚኒስትሩ/N ፤/PUNC ፍትህ/N ሚኒስቴር/N በተያዘውና/NPC በተከታታይ/NP አመታት/N ቅድሚያ/N ከሚሰጣቸው/VP ተግባራት/N አንዱ/NUMCR የንቃተ/NP ህግ/N ማሳደጊያ/N ስራዎችን/N ማከናወን/VN እንደሆነ/VP አስረድተዋል/V ።/PUNC
- **Root Cause:** Amharic prepositional prefixes (e.g., በ-, ለ-, ከ-) attach to both nouns (NP) and verbs (VP), and verbal nouns (VN) resemble standard nouns (N). Because the word appeared with the other tag in training, local emission probability overrode context.

### 2. Out-of-Vocabulary (<UNK>) Morphology
- **Target Word:** `መሟገት` (`Is_UNK = True`)
- **Gold Tag:** `VN` | **Predicted Tag:** `N`
- **Gold Sentence:** ለመብቱ/NP መከበር/VN በዋናነት/NP መሟገት/VN ያለበት/VP ህዝቡ/N መሆኑን/VN ፍትህ/N ሚኒስትሩ/N ገለጹ/V ።/PUNC
- **Predicted Sentence:** ለመብቱ/NP መከበር/VN በዋናነት/NP መሟገት/N ያለበት/VREL ህዝቡ/N መሆኑን/VN ፍትህ/N ሚኒስትሩ/N ገለጹ/V ።/PUNC
- **Root Cause:** The test token was unseen in training and mapped to a generic morphological <UNK> bucket. Productive Amharic inflectional prefixes/suffixes led the model to guess the majority tag for that affixes bucket.

### 3. Verbal Morphology & Clause Boundary Confusion
- **Target Word:** `የትብብር` (`Is_UNK = False`)
- **Gold Tag:** `VREL` | **Predicted Tag:** `NP`
- **Gold Sentence:** "/PUNC ብዙ/ADJ ሰዎች/N ፍትህ/N ሚኒስቴርንና/NC ፍርድ ቤትን/N አንድ/NUMCR አድርገው/VP ይወስዳሉ/VP ወይም/CONJ ፍርድ ቤት/N በፍትህ/NP ሚኒስቴር/N ስር/PREP ያለ/VP ይመስላቸዋል/V "/PUNC የሚሉት/VREL አቶ/ADJ ሃርቃ/N ፤/PUNC ፍትህ/N ሚኒስቴር/N የፌዴራሉ/NP መንግስት/N ስራ/N አስፈጻሚ/N አካል/N ፤/PUNC ፍርድ/N ቤቶች/N ደግሞ/CONJ ራሱን/PRON በቻለ/VP ተቋም/N ስር/PREP ያሉ/NP በመሆናቸው/VP የሚኖረን/VREL ግንኙነት/N የትብብር/VREL ነው/AUX በማለት/VP ስለዳኝነት/NP ስራ/N መሻሻል/VN ተያይዞ/VP ለቀረበላቸው/VP ጥያቄ/N ምላሽ/N ሰጥተዋል/V ።/PUNC
- **Predicted Sentence:** "/PUNC ብዙ/ADJ ሰዎች/N ፍትህ/N ሚኒስቴርንና/NC ፍርድ ቤትን/N አንድ/NUMCR አድርገው/V ይወስዳሉ/N ወይም/CONJ ፍርድ ቤት/N በፍትህ/NP ሚኒስቴር/N ስር/PREP ያለ/VP ይመስላቸዋል/V "/PUNC የሚሉት/VREL አቶ/ADJ ሃርቃ/N ፤/PUNC ፍትህ/N ሚኒስቴር/N የፌዴራሉ/NP መንግስት/N ስራ/N አስፈጻሚ/N አካል/N ፤/PUNC ፍርድ/N ቤቶች/N ደግሞ/CONJ ራሱን/PRON በቻለ/NP ተቋም/N ስር/PREP ያሉ/VREL በመሆናቸው/NP የሚኖረን/VREL ግንኙነት/N የትብብር/NP ነው/AUX በማለት/NP ስለዳኝነት/NP ስራ/N መሻሻል/VN ተያይዞ/V ለቀረበላቸው/VP ጥያቄ/N ምላሽ/N ሰጥተዋል/V ።/PUNC
- **Root Cause:** In Amharic SOV structure, relative verbs (VREL) and finite verbs (V) share root templates with nouns/adjectives; first-order bigram transitions cannot see long-distance clause subjects.

### 4. Modifier vs. Nominal Confusion
- **Target Word:** `ውጤታማ` (`Is_UNK = False`)
- **Gold Tag:** `ADJ` | **Predicted Tag:** `N`
- **Gold Sentence:** የፍትህ/NP ሚኒስትር/N አቶ/ADJ ሃርቃ/N ሀሮየ/N ሰሞኑን/ADV እንደገለጹት/VP አስተማማኝ/VP የሆነ/VP ዴሞክራሲያዊ/ADJ ስራት/N እንዲመሰረትና/VPC የዜጎች/NP መብቶች/N እንዲከብሩ/VP በመንግስትና/NPC በፍትህ/NP ስራቱ/N በኩል/PREP ፈርጀ ብዙ/N ተግባራት/N መከናወን/VN ያለባቸው/VP ቢሆንም/CONJ ጥረቱ/N ውጤታማ/ADJ ሊሆን/VP የሚችለው/VP ህዝቡ/N መብቱን/N ሲያውቅና/VPC ለመብቱም/NPC ተሟጋች/N ሲሆን/VP ነው/AUX ።/PUNC
- **Predicted Sentence:** የፍትህ/NP ሚኒስትር/N አቶ/ADJ ሃርቃ/N ሀሮየ/N ሰሞኑን/ADV እንደገለጹት/VP አስተማማኝ/ADJ የሆነ/VREL ዴሞክራሲያዊ/ADJ ስራት/N እንዲመሰረትና/VPC የዜጎች/NP መብቶች/N እንዲከብሩ/VP በመንግስትና/NPC በፍትህ/NP ስራቱ/N በኩል/PREP ፈርጀ ብዙ/N ተግባራት/N መከናወን/VN ያለባቸው/VREL ቢሆንም/VP ጥረቱ/N ውጤታማ/N ሊሆን/VP የሚችለው/VREL ህዝቡ/N መብቱን/N ሲያውቅና/VPC ለመብቱም/VPC ተሟጋች/N ሲሆን/VP ነው/AUX ።/PUNC
- **Root Cause:** Amharic adjectives and adverbs frequently function substantively or take prepositional prefixes (ADJP), causing the HMM to default to the high-frequency N/NP tag.

### 5. First-Order Markov Context & Smoothing Bias
- **Target Word:** `ቢሆንም` (`Is_UNK = False`)
- **Gold Tag:** `CONJ` | **Predicted Tag:** `VP`
- **Gold Sentence:** የፍትህ/NP ሚኒስትር/N አቶ/ADJ ሃርቃ/N ሀሮየ/N ሰሞኑን/ADV እንደገለጹት/VP አስተማማኝ/VP የሆነ/VP ዴሞክራሲያዊ/ADJ ስራት/N እንዲመሰረትና/VPC የዜጎች/NP መብቶች/N እንዲከብሩ/VP በመንግስትና/NPC በፍትህ/NP ስራቱ/N በኩል/PREP ፈርጀ ብዙ/N ተግባራት/N መከናወን/VN ያለባቸው/VP ቢሆንም/CONJ ጥረቱ/N ውጤታማ/ADJ ሊሆን/VP የሚችለው/VP ህዝቡ/N መብቱን/N ሲያውቅና/VPC ለመብቱም/NPC ተሟጋች/N ሲሆን/VP ነው/AUX ።/PUNC
- **Predicted Sentence:** የፍትህ/NP ሚኒስትር/N አቶ/ADJ ሃርቃ/N ሀሮየ/N ሰሞኑን/ADV እንደገለጹት/VP አስተማማኝ/ADJ የሆነ/VREL ዴሞክራሲያዊ/ADJ ስራት/N እንዲመሰረትና/VPC የዜጎች/NP መብቶች/N እንዲከብሩ/VP በመንግስትና/NPC በፍትህ/NP ስራቱ/N በኩል/PREP ፈርጀ ብዙ/N ተግባራት/N መከናወን/VN ያለባቸው/VREL ቢሆንም/VP ጥረቱ/N ውጤታማ/N ሊሆን/VP የሚችለው/VREL ህዝቡ/N መብቱን/N ሲያውቅና/VPC ለመብቱም/VPC ተሟጋች/N ሲሆን/VP ነው/AUX ።/PUNC
- **Root Cause:** With a 1-tag history window and add-alpha smoothing, high-prior tags (N, NP) dominate when multi-word context is needed to identify function words or auxiliaries.

### Concrete Improvement Suggestions
1. **Second-Order (Trigram) HMM:** Extending transitions to $P(t_i \mid t_{i-2}, t_{i-1})$ captures longer Amharic SOV syntactic patterns.
2. **Morphological Segmentation (e.g., HornMorpho):** Stripping proclitics (`በ-`, `ለ-`, `የ-`) and subject/object suffixes before HMM tagging dramatically reduces `<UNK>` spar
sity.
3. **Discriminative Sequence Models (CRF / BiLSTM-CRF):** Incorporating character n-gram features handles unseen inflected Amharic words far better than generative emissions.
=======
# Task 7: Error Analysis

- **WIC-test**: 21211 tokens, 3024 errors (14.26% error rate), 3945 unknown tokens (18.60%)

## 1. Error categories (primary cause per error)

| Source | Category | Errors | Share_of_errors_% | Share_of_tokens_% |
|---|---|---|---|---|
| WIC-test | Ambiguous word (tag depends on context) | 1369 | 45.27 | 6.45 |
| WIC-test | Unknown word (rich morphology) | 1184 | 39.15 | 5.58 |
| WIC-test | Unseen word-tag pair (emission smoothing) | 403 | 13.33 | 1.9 |
| WIC-test | Tokenisation / preprocessing effect | 59 | 1.95 | 0.28 |
| WIC-test | Rare tag (few training examples) | 9 | 0.3 | 0.04 |

### Contributing factors (an error can have several)

| Source | Contributing_factor | Errors_with_factor |
|---|---|---|
| WIC-test | Tokenisation / preprocessing effect | 59 |
| WIC-test | Unknown word (rich morphology) | 1231 |
| WIC-test | Rare tag (few training examples) | 24 |
| WIC-test | Unseen word-tag pair (emission smoothing) | 412 |
| WIC-test | Ambiguous word (tag depends on context) | 1381 |

### Most frequent error words (WIC test)

| word | gold_tag | pred_tag | Count |
|---|---|---|---|
| የውጭ | ADJ | NP | 27 |
| ሚሊየን | N | NUMCR | 17 |
| ለመረዳት | NP | VP | 15 |
| ሲሆን | VP | AUX | 13 |
| በላይ | PREP | NP | 12 |
| በላይ | NP | PREP | 11 |
| ወጣት | N | ADJ | 8 |
| መቶ | N | NUMCR | 8 |
| ገለጻ | V | N | 8 |
| በመሆኑም | NPC | NP | 7 |
| ቋሚ | N | ADJ | 7 |
| ለመላው | ADJP | VP | 7 |
| የውጪ | ADJ | NP | 6 |
| ወይዘሮ | N | ADJ | 6 |
| ዛሬ | N | ADV | 6 |

## 2. Analysed examples

### Example 1: Tokenisation / preprocessing effect (WIC-test)

- **Sentence:** ድርጅቶቹ [[ከ57 ሚሊየን]] ብር በላይ የፕሮጀክቶች ግንባታ አስጀመሩ ።
- **Word:** ከ57 ሚሊየን  |  **Gold:** NUMCR  |  **Predicted:** NUMP  |  **Mapped token:** <UNK_NUMP>
 - **Most likely cause:** 'ከ57 ሚሊየን' contains an embedded digit sequence and letter text, with the two words staying in the same surface form. It is outside the normal vocabulary pattern and was mapped to <UNK_NUMP>, leaving the model with little evidence for NUMCR.

### Example 2: Tokenisation / preprocessing effect (WIC-test)

- **Sentence:** በመጨረሻም [[የ4ኛና]] የ5ኛ መደበኛ ስብሰባዎችን ቃለ ጉባኤዎች መርምሮ አእድቋል ።
- **Word:** የ4ኛና  |  **Gold:** NUMPC  |  **Predicted:** NUMP  |  **Mapped token:** <UNK_NUMP>
 - **Most likely cause:** 'የ4ኛና' combines an Amharic prefix with an embedded digit and ordinal suffix. It was not handled as an ordinary word and was mapped to <UNK_NUMP>; that broad class did not provide enough evidence to recover NUMPC.

### Example 3: Unknown word (rich morphology) (WIC-test)

- **Sentence:** በጋምቤላ [[በጁኒየር]] ነርስነት የሰለጠኑ ተመረቁ ።
- **Word:** በጁኒየር  |  **Gold:** ADJP  |  **Predicted:** NP  |  **Mapped token:** <UNK_PREP>
 - **Most likely cause:** 'በጁኒየር' is outside the learned vocabulary and was mapped to the broad <UNK_PREP> class. The surface form has no strong learned morphology here, while the unknown-class and context scores favor NP over ADJP.

### Example 4: Unknown word (rich morphology) (WIC-test)

- **Sentence:** ወርልድቪዥን [[በከንባታ]] ተንባሮ የልማት ስራዎች አስጀመረ ።
- **Word:** በከንባታ  |  **Gold:** N  |  **Predicted:** NP  |  **Mapped token:** <UNK_PREP>
 - **Most likely cause:** 'በከንባታ' is unseen and was mapped to <UNK_PREP>, which groups morphologically varied forms. The model retained little word-specific evidence for N and chose the NP alternative in this context.

### Example 5: Rare tag (few training examples) (WIC-test)

- **Sentence:** በቆጠራውም 13 ሺ 515 የመስክ መረጃ ሰብሳቢዎች ፣ 2ሺ 400 የመስክ ተቆጣጣሪዎች ፣ 300 ባለሙያዎች ኢንደሚሳተፉና [[ለዚህም]] ከ210 በላይ ተሽከርካሪዎች መመደባቸውን አስረድተዋል ።
- **Word:** ለዚህም  |  **Gold:** PRONPC  |  **Predicted:** PRON  |  **Mapped token:** ለዚህም
 - **Most likely cause:** PRONPC has only 61 training tokens (0.038% of the data), making its emission and transition estimates weak. Smoothing and the much better-supported PRON tag likely made PRON beat the rare gold tag.

### Example 6: Rare tag (few training examples) (WIC-test)

- **Sentence:** የደቡብ ዩኒቨርስቲ አዲስ የተከፈቱትን [[10]] አዳዲስ የትምህርት ፕሮግራሞች ቸምሮ ከ1ሺ 200 በላይ የተማሪዎችን ተቀብሎ እንደሚያስተምርና ለዚህም 30 ሚሊየን ብር የሚጠጋ በጀት እንደተመደበለት ለማወቅ ተችሏል ።
- **Word:** 10  |  **Gold:** NUMPC  |  **Predicted:** NUMCR  |  **Mapped token:** 10
 - **Most likely cause:** NUMPC has only 36 training tokens (0.022% of the data), so its model estimates are sparse. The context and better-supported NUMCR class likely outweighed the rare NUMPC emission.

### Example 7: Unseen word-tag pair (emission smoothing) (WIC-test)

- **Sentence:** ሚኒስቴሩ [[የአሰሪና]] ሰራተኛ የሀብረት ድርድር ማብራሪያ አዘጋጀ ።
- **Word:** የአሰሪና  |  **Gold:** NP  |  **Predicted:** NPC  |  **Mapped token:** የአሰሪና
 - **Most likely cause:** 'የአሰሪና' occurs four times in training, all as NPC, and never as NP. That makes the NP emission only the alpha-floor value, while the learned word and context strongly favor NPC.

### Example 8: Unseen word-tag pair (emission smoothing) (WIC-test)

- **Sentence:** የሀብረት ስራ ማሀበራትን የሚያደራጅ ኮሚሽን [[ሊቋቋም]] ነው ።
- **Word:** ሊቋቋም  |  **Gold:** NP  |  **Predicted:** VP  |  **Mapped token:** ሊቋቋም
 - **Most likely cause:** 'ሊቋቋም' occurs twice in training and both examples are VP; it is never NP. The NP emission receives only the smoothing floor, while the surrounding tags and VP evidence favor VP.

### Example 9: Ambiguous word (tag depends on context) (WIC-test)

- **Sentence:** [[በሶስት]] ከተሞች ችግረኛ ህጻናትን ማቋቋም ተጀመሬ ።
- **Word:** በሶስት  |  **Gold:** NUMCR  |  **Predicted:** NUMP  |  **Mapped token:** በሶስት
 - **Most likely cause:** 'በሶስት' is strongly associated with NUMP in training (21 times, versus NUMCR twice). At the sentence start, no preceding context can counter that distribution, so NUMP is a plausible mistake even though this use is NUMCR.

### Example 10: Ambiguous word (tag depends on context) (WIC-test)

- **Sentence:** አንድ የአሜሪካን ዶላር [[በብር]] 8.5592 ተሸጠ ።
- **Word:** በብር  |  **Gold:** N  |  **Predicted:** NP  |  **Mapped token:** በብር
 - **Most likely cause:** 'በብር' is much more often NP than N in training (50 versus 9). In this phrase, the strong NP distribution and the preceding predicted N outweighed the less common N reading.

## 3. Effect of smoothing (alpha results from Task 2)

Best validation accuracy per alpha_B (max over other settings):

| alpha_B | val_overall_acc | val_known_acc | val_unk_acc |
|---|---|---|---|
| 0.0001 | 85.65 | 90.7 | 66.25 |
| 0.001 | 85.67 | 90.69 | 66.28 |
| 0.01 | 85.65 | 90.68 | 66.36 |
| 0.1 | 85.34 | 90.52 | 65.84 |
| 1.0 | 82.74 | 88.1 | 64.82 |

Best per alpha_A:

| alpha_A | val_overall_acc |
|---|---|
| 0.01 | 85.67 |
| 0.1 | 85.66 |

Best per k:

| k | val_overall_acc |
|---|---|
| 1.0 | 85.67 |
| 2.0 | 85.01 |

Interpretation guide: alpha_B controls how much probability unseen word-tag pairs get. Too large and rare/unseen emissions drown the real counts; too small and unseen pairs become near-impossible (log-probability very negative), which blocks the gold path for 'unseen_word_tag_pair' errors above. alpha_A has the same effect on transitions, mostly for rare tags.

## 4. Improvement suggestions

1. **Suffix/affix-based unknown-word model**: estimate P(tag | suffix) from rare training words and use it in B for unknown words instead of 13 hand-written <UNK_*> classes.
2. **Morphological segmentation**: split clitics (prepositions, conjunctions, pronouns) so fused tags such as NP, NC, VP, VPC become sequences of simple tags.
3. **Second-order (trigram) HMM** with interpolated smoothing, so a tag depends on the previous two tags.
4. **Consistent normalisation**: apply the homophone normaliser before building the vocabulary and the counts, so training and decoding see identical spellings (see tokenisation errors).
5. **Discriminative taggers** (CRF, BiLSTM-CRF, fine-tuned multilingual transformer) that use word shape, affixes and wider context features.
6. **More data / domain adaptation**: add annotated GPAC-style sentences; the GPAC error rate shows the cost of domain shift.
7. **Tune rare-word handling**: merge or back off rare composite tags, or use class-based smoothing for rare tags.
>>>>>>> d3b0fbe (feat(task7): extract misclassified tokens and generate error analysis report)
