# Requirements: Module 2 - RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions using the company's handbook instead of Gemini's general knowledge. The system retrieves relevant handbook rules, provides them as context to Gemini, and shows only verified sources to users, ensuring the finance team can audit every answer.

## Functional Requirements

### FR1: Split handbook into searchable rules
The system parses the Finance handbook into 12 individual rules, each identified by its rule ID (e.g., FIN-001), title, and text content. Each rule becomes one searchable passage.

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` verify that splitting produces exactly 12 rules with correct IDs, titles, and that text boundaries stop at the next heading.

### FR2: Find relevant rules by semantic similarity
Given a user's question, the system finds the TOP_K (5) most relevant handbook passages using vector embeddings and cosine similarity. Results are ranked best-first, with each passage scored from 0 (completely unrelated) to 1 (identical meaning).

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` verify that the most similar rule ranks first, scores are in [0, 1] range, passages are sorted by score descending, and all required fields are present.

### FR3: Show only verified citations
The desk displays as sources only those rule IDs that (a) the AI reply mentions AND (b) the search actually found. If Gemini invents a rule ID like FIN-099 that wasn't in the search results, it never appears in the citations list.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` verify that made-up rule IDs are filtered out, and citation order matches the reply's first mention of each rule.

## Guardrails

### G1: No hallucinated sources
**What must never happen:** A made-up rule ID appearing in the citations list.

**How code enforces it:** The `found_rule_ids()` function uses plain Python string matching (no AI call) to extract rule IDs from the reply, then filters against the actual search results. Only IDs present in `passages` are returned.

**Verification:** The test `test_a_made_up_rule_is_never_shown_as_a_source()` confirms that when Gemini mentions "FIN-099" (not in search results) alongside "FIN-001" (found), only FIN-001 appears in citations.

### G2: Preserve existing functionality
**What must never happen:** Breaking Module 1's basic chat functionality or modifying locked test files.

**How code enforces it:** Only three functions are implemented: `split_into_rules()`, `search()`, and `found_rule_ids()`. No changes to `handler.py`, `main.py`, UI files, or the locked `tests/test_module2.py`.

**Verification:** The execution plan explicitly lists unchanged files. All Module 1 functionality continues to work through `handler.py`'s conditional index check.

### G3: No leaked API keys
**What must never happen:** Exposing the GEMINI_API_KEY in code, commits, or logs.

**How code enforces it:** Keys remain in `.env` (gitignored). Functions use `os.getenv()` to read keys, never print them, and the finish stage runs a key check on staged files before commit.

**Verification:** The command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must return nothing before commit.

## Technical Approach

**Rule splitting:** Use regex `RULE_ID_PATTERN` to find headings. Extract text from end of heading to start of next heading (or EOF). Include all content: paragraphs, lists, nested bullets.

**Semantic search:** Embed the question using Gemini's `gemini-embedding-2` with task type `RETRIEVAL_QUERY`. Query Chroma collection with cosine distance. Score = `max(0, min(1, 1 - distance))` to guarantee [0, 1] range.

**Citation filtering:** Extract all rule IDs from reply using regex `\b[A-Z]+-\d{3}\b`. Keep only IDs found in search results, preserving order of first mention, deduplicating.

## Success Criteria

1. All pytest tests pass except the skipped live test
2. Building the index reports "Rules indexed: 12"
3. Asking about meal limits cites FIN-001 (and only rules mentioned in reply)
4. Asking about non-existent FIN-099 shows no citation for it
5. `uv run check.py` passes all checks
