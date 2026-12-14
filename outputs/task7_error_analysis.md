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
2. **Morphological Segmentation (e.g., HornMorpho):** Stripping proclitics (`በ-`, `ለ-`, `የ-`) and subject/object suffixes before HMM tagging dramatically reduces `<UNK>` sparsity.
3. **Discriminative Sequence Models (CRF / BiLSTM-CRF):** Incorporating character n-gram features handles unseen inflected Amharic words far better than generative emissions.