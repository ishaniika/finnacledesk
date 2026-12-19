# Requirements Verification Questions: Module 2

## Question 1: Rule text boundaries
When splitting the handbook into rules, should the rule's `text` field include only the paragraph content after the heading, or should it also include any nested sub-lists or bullet points that appear before the next rule heading?

**A.** Only plain paragraph text, exclude all nested content like bullet lists  
**B.** Include everything up to the next heading: paragraphs, bullet points, nested lists  
**C.** Include paragraphs and direct bullet points, but stop at nested sub-sections  
**D.** Other (please describe)

**Recommended:** B - The test expects "2,500" in FIN-001's text, which appears in a nested bullet list, so we need everything between headings.

[Answer]: B

---

## Question 2: Score clamping
Chroma's cosine distance can theoretically be negative (if vectors point in opposite directions). Should the score calculation clamp negative distances to 0, or is this expected never to happen with proper embeddings?

**A.** Clamp: `max(0, min(1, 1 - distance))` to guarantee [0, 1]  
**B.** Simple subtraction: `1 - distance`, assume distances are always in [0, 1]  
**C.** Clamp only the upper bound: `min(1, 1 - distance)`  
**D.** Other (please describe)

**Recommended:** A - Defensive coding ensures the score stays in [0, 1] as required, even if embeddings behave unexpectedly.

[Answer]: A

---

## Question 3: Rule ID extraction order
When extracting rule IDs from the AI's reply, if the same rule ID appears multiple times, should we keep only the first occurrence or list it multiple times?

**A.** Keep only the first occurrence (deduplicate, preserving order)  
**B.** List every occurrence in the reply  
**C.** Keep the first occurrence and track count  
**D.** Other (please describe)

**Recommended:** A - The requirement says "in the order the reply first names them", which implies deduplication with first-occurrence order preserved.

[Answer]: A

---

## Question 4: Whitespace in rule text
Should the extracted rule text be stripped of leading/trailing whitespace, or preserved exactly as it appears in the markdown?

**A.** Strip leading and trailing whitespace from the text  
**B.** Preserve all whitespace exactly  
**C.** Normalize internal whitespace but strip edges  
**D.** Other (please describe)

**Recommended:** A - Clean text is easier to work with for embeddings and display, and the test likely expects trimmed content.

[Answer]: A

---

## Question 5: Empty rules handling
If the handbook somehow contains a rule heading with no text before the next heading (empty rule), should we include it in the results with empty text, or skip it?

**A.** Include it with empty string for text  
**B.** Skip rules with no content  
**C.** Raise an error  
**D.** Other (please describe)

**Recommended:** A - Include every rule the pattern matches; the handbook might have placeholder rules, and the test expects exactly 12 rules.

[Answer]: A
---

## Assumptions

1. **Chroma setup is correct:** The given `open_collection()` and collection creation code properly configure cosine similarity.

2. **RULE_ID_PATTERN is accurate:** The pattern `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'` matches all and only the rule headings in the handbook.

3. **Cleaned markdown:** The `clean_markdown()` function in build_index.py has already been called before `split_into_rules()`, so escaped characters and formatting artifacts are gone.

4. **TOP_K is sufficient:** Returning 5 passages (TOP_K = 5) gives enough context for Gemini without overwhelming it.

5. **Case sensitivity:** Rule IDs are case-sensitive (FIN-001 ≠ fin-001), and the regex matches uppercase only.

6. **Reply format:** The AI's reply will contain rule IDs in natural text (e.g., "According to FIN-001..."), not structured data.
