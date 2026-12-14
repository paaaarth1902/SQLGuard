# Used Gemini to generate these test cases

import pytest
from app.validator import validate  # Replace 'your_module' with your actual filename

# 1. Valid query without LIMIT (should strip trailing semicolon and append 'limit 100')
def test_valid_select_appends_limit():
    query = "  SELECT id, name FROM users;  "
    assert validate(query) == "SELECT id, name FROM users limit 100"

# 2. Valid query that already has a LIMIT (should not append a second limit)
def test_valid_select_preserves_existing_limit():
    query = "select * from orders LIMIT 50;"
    assert validate(query) == "select * from orders LIMIT 50"

# 3. Empty or whitespace-only query (should raise ValueError)
def test_empty_query_raises_error():
    with pytest.raises(ValueError, match="Query cannot be empty"):
        validate("   ")

# 4. Multiple SQL statements (should raise ValueError)
def test_multiple_statements_raises_error():
    with pytest.raises(ValueError, match="Multiple SQL statements are not allowed!"):
        validate("SELECT * FROM users; SELECT * FROM orders;")

# 5. Non-SELECT or forbidden keyword query (should raise ValueError)
@pytest.mark.parametrize("bad_query, expected_msg", [
    ("UPDATE users SET active = 0", "Only Select queries are allowed"),
    ("SELECT * FROM users WHERE name = 'drop'", "Forbidden word in this query"),
])
def test_forbidden_queries_raise_error(bad_query, expected_msg):
    with pytest.raises(ValueError, match=expected_msg):
        validate(bad_query)

# -------------------------------------------------------------------------------------------

"""
(base) parth@Parths-MacBook-Air sqlguard % pytest
==================================== test session starts ====================================
platform darwin -- Python 3.13.9, pytest-8.4.2, pluggy-1.5.0
rootdir: /Users/parth/sqlguard
configfile: pyproject.toml
plugins: anyio-4.10.0
collected 6 items                                                                           

tests/test_validator.py ......                                                        [100%]

===================================== 6 passed in 0.01s =====================================
"""

# -------------------------------------------------------------------------------------------