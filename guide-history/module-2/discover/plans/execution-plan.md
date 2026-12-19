# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**Change:** Fill the function that splits cleaned handbook text into individual rules.

**What it does:**
- Uses the given `RULE_ID_PATTERN` regex to find all rule headings
- Extracts rule_id and title from each match
- Captures text from end of heading to start of next heading (or end of document)
- Strips leading/trailing whitespace from text
- Returns list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Why here:** This is the only place that parses the handbook structure. The rest of the indexing pipeline (embedding, storing) is already implemented.

### 2. `handbook_search.py` - Implement `search()`
**Change:** Fill the function that finds the most relevant handbook passages for a question.

**What it does:**
- Calls `embed_question(question)` to get the question's vector
- Calls `open_collection()` to get the Chroma collection
- Queries the collection with the question vector, requesting TOP_K results
- Extracts metadata (rule_id, title, text, source) from results
- Calculates score as `max(0, min(1, 1 - distance))` for each result
- Returns list of passage dicts sorted best-first

**Why here:** This is the retrieval step of RAG, bridging the question and the indexed passages.

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**Change:** Fill the function that filters AI-mentioned rule IDs to only those the search found.

**What it does:**
- Uses regex `RULE_ID` to find all rule IDs in the reply text
- Collects rule IDs from passages into a set for fast lookup
- Keeps only reply IDs that exist in the search results
- Preserves order of first mention, deduplicates
- Returns list of verified rule IDs

**Why here:** This guardrail prevents hallucinated sources from appearing in citations.

## Tests to Run

### Unit tests (automated)
- `uv run pytest tests/test_module2.py` - All 6 tests must pass (live test skipped)
  - Handbook splitting (12 rules, correct structure)
  - Search ranking and scoring
  - Citation filtering

### Integration tests (manual via success criteria)
- `uv run build_index.py` - Must end with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` - Must cite FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` - Must show no citation for FIN-099
- `uv run check.py` - All checks must pass

### Key safety check (before commit)
- `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` - Must find nothing

## What We Will NOT Do

**No changes to:**
- `handler.py` - Already integrates the search and citation filtering
- `gemini_client.py` - Module 1 Gemini client works as-is
- `main.py` or `ui/` - Web interface unchanged
- `tests/test_module2.py` - Locked test file
- Download logic in `build_index.py` - Already working
- Embedding logic in `build_index.py` - Already working
- Chroma storage in `build_index.py` - Already working
- `open_collection()` in `handbook_search.py` - Already working
- `embed_question()` in `handbook_search.py` - Already working

**No new features:**
- No additional search parameters or filtering options
- No caching of embeddings or search results
- No configuration changes
- No UI enhancements
- Module 3 features (MCP server) are out of scope

## Work Units

This is one focused unit of work: implementing three functions that form a complete RAG pipeline. The functions are independent (can be written in any order) but work together as:

1. **Indexing:** `split_into_rules()` → enables building the vector index
2. **Retrieval:** `search()` → finds relevant passages for a question
3. **Verification:** `found_rule_ids()` → filters citations to prevent hallucination

Estimated complexity: Low - Each function is 10-20 lines of straightforward Python with clear test cases.
