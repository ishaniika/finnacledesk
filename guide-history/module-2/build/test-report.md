# Test Report: Module 2

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✓ All tests passed
```
======================== test session starts ========================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\ishanika\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                   collected 7 items                                                    
tests\test_module2.py ......s                                  [100%]
=================== 6 passed, 1 skipped in 1.69s ====================
```

**Tests passed:**
- `test_the_handbook_splits_into_its_12_rules` - Handbook correctly split into 12 rules
- `test_each_rule_has_its_id_title_and_text` - Each rule has proper structure with text boundaries
- `test_the_closest_rule_comes_first` - Best matching rule ranks first with score near 1.0
- `test_passages_are_best_first_with_all_their_fields` - Results sorted by score, all fields present
- `test_only_rule_ids_the_search_found_are_kept` - Citation filtering works correctly
- `test_a_made_up_rule_is_never_shown_as_a_source` - Made-up FIN-099 not shown in citations

**Skipped:** `test_live_the_meal_question_finds_fin_001` - Live test (requires API key and real index)

## Index Building

**Command:** `uv run build_index.py`

**Result:** ✓ Success
```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

## Integration Tests

### Test 1: Meal limit question
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✓ Success
- Reply cites FIN-001: "Your meal limit depends on your grade (FIN-001)"
- Citations list contains only FIN-001 (mentioned in reply)
- Confidence level: "verified" with score 0.71

### Test 2: Non-existent rule
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✓ Success
- Reply correctly states: "The provided handbook passages do not contain a rule with the ID FIN-099"
- No citations listed (FIN-099 not found by search)
- Confidence level: "unsure" with note "The answer cites no handbook rule."

## Code Quality

**Command:** `uv run check.py`

**Result:** ✓ All checks passed (8/8)
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
============================================================
```

## Summary

All requirements met:
1. ✓ Handbook splits into 12 rules with correct structure
2. ✓ Semantic search finds closest passages, scored 0-1, best-first
3. ✓ Citations filtered to only rules the search found
4. ✓ Made-up rule IDs never appear as sources
5. ✓ All code quality checks pass
