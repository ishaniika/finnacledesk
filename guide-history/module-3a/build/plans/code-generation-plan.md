# Module 3a: Code Generation Plan

## Steps

- [x] **Step 1**: Add imports to `finnacle_mcp_server/server.py`
  - Import `csv` module for reading CSV files
  - Import `Path` from `pathlib` for file path construction
  - Place imports at the top with other imports

- [x] **Step 2**: Define the empty Pydantic input model
  - Create `GetMyExpenseClaimsInput` class inheriting from `BaseModel`
  - Add docstring: "The checked input of get_my_expense_claims."
  - Leave the class body with only `pass` (no fields)
  - This enforces that the tool accepts zero arguments

- [x] **Step 3**: Define the tool function signature and decorator
  - Add `@mcp.tool()` decorator
  - Function name: `get_my_expense_claims`
  - Single parameter: `ctx: Context` (no other parameters)
  - Return type: `str` (JSON string)
  - Add comprehensive docstring for the AI model describing what the tool returns, all 8 fields with formats, and that it takes no input

- [x] **Step 4**: Extract and validate the asker
  - Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
  - Check if `asker_id` is `None`
  - If `None`, raise `ValueError` with message: "No asker_id in request meta. Cannot determine who is asking."
  - Log to stderr: `logger.info("get_my_expense_claims called by %s", asker_id)`

- [x] **Step 5**: Load the CSV file
  - Construct path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
  - Open file with `open(csv_path, encoding="utf-8")`
  - Create `csv.DictReader` to parse rows as dictionaries

- [x] **Step 6**: Filter claims by employee
  - Iterate through CSV rows
  - Keep only rows where `row["employee_id"] == asker_id`
  - Build a list of matching claims

- [x] **Step 7**: Sort claims by submitted_on descending (newest first)
  - Use `sorted()` with key function: `key=lambda c: c["submitted_on"]`
  - Set `reverse=True` for descending order

- [x] **Step 8**: Convert amount field to integer
  - For each claim, convert `claim["amount"]` from string to int
  - Keep all other fields as strings (dates remain YYYY-MM-DD format)

- [x] **Step 9**: Return as JSON
  - Use `json.dumps(claims, ensure_ascii=False)` to return JSON string
  - `ensure_ascii=False` allows proper encoding of any non-ASCII characters

- [x] **Step 10**: Run tests and verify
  - Run `uv run pytest tests/test_module3a.py` - all tests must pass
  - Run `uv run tools_check.py --as E017` - verify only EXP-0033 appears
  - Run `uv run tools_check.py --as E012` - verify EXP-0031, EXP-0027 in that order
  - Run `uv run check.py` - every line must pass
