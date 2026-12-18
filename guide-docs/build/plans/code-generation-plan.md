# Code Generation Plan: Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text boundaries: from match.end() to next match.start() (or end of text for last rule)
- [x] Extract and strip the text content between boundaries
- [x] Build dict with rule_id, title, text, and full_content = f"{rule_id} {title}\n\n{text}"
- [x] Return list of rule dicts in handbook order

**Why this order:** Parse the matches sequentially, building a list as we go. Use enumerate or zip to pair each match with the next match's position.

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results: ids, distances, metadatas from query result
- [x] Build passage list: iterate over results, create dict for each passage
- [x] Add metadata fields: rule_id, title, text, source from metadatas
- [x] Calculate score: `max(0.0, min(1.0, 1 - distance))` for each distance
- [x] Return list of passage dicts (already sorted best-first by Chroma)

**Why this order:** Get the data (embed, open, query), then transform it (extract and score).

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract all rule IDs from reply using `RULE_ID.findall(reply)`
- [x] Build set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Filter reply IDs: keep only those in the passages set
- [x] Deduplicate while preserving order: iterate through reply IDs, skip if already seen
- [x] Return list of verified, deduplicated rule IDs in order of first mention

**Why this order:** Find what was mentioned, check what exists, filter and deduplicate.

## Step 4: Run tests and verify
- [x] Run `uv run pytest tests/test_module2.py -v` to verify all tests pass
- [x] Check test output shows 6 passed, 1 skipped
- [x] Review any failures and fix implementation

## Step 5: Build the index
- [x] Run `uv run build_index.py` to build the vector index
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

## Step 6: Integration testing via CLI
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response cites FIN-001
- [x] Verify citations list only contains rules mentioned in the reply
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation appears for FIN-099 (made-up rule)

## Step 7: Run code quality checks
- [x] Run `uv run check.py` to verify formatting and linting
- [x] Fix any issues reported
- [x] Verify all checks pass

## Implementation Notes

**For split_into_rules:**
- Use list comprehension or loop over `RULE_ID_PATTERN.finditer(text)` 
- Get positions: `[(m.start(), m.end(), m.group(1), m.group(2)) for m in matches]`
- Use zip or manual indexing to get next_start for text boundary
- Remember: last rule's text goes to `len(text)`

**For search:**
- Chroma returns: `{"ids": [[...]], "distances": [[...]], "metadatas": [[...]]}`
- Access with `[0]` to unwrap outer list: `result["ids"][0]`, etc.
- Use `zip(ids, distances, metadatas)` to iterate together

**For found_rule_ids:**
- Use dict or set for "already seen" tracking: `seen = set()`
- Build result with list comprehension + filter, or manual loop with append
- Example: `[id for id in reply_ids if id in found_set and not (id in seen or seen.add(id))]`
  (Trick: `seen.add(id)` returns None, which is falsy, so `not (... or seen.add(id))` works)
