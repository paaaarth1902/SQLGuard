import json
from datetime import date, datetime
from unittest.mock import AsyncMock, MagicMock, patch
import pytest

from app.llm import (
    MAX_ROWS_FOR_SUMMARY,
    SQLPlan,
    generate_sql,
    summarize_answer,
)


# ==========================================
# Tests for generate_sql
# ==========================================

@pytest.mark.asyncio
async def test_generate_sql_success():
    """Returns a valid SQLPlan when the LLM parses an answerable query."""
    expected_plan = SQLPlan(
        answerable=True,
        sql="SELECT COUNT(*) FROM incidents WHERE assigned_to_id IS NULL LIMIT 100",
    )

    mock_response = MagicMock()
    mock_response.choices = [MagicMock(message=MagicMock(parsed=expected_plan))]

    with patch(
        "app.llm.client.chat.completions.parse",
        new_callable=AsyncMock,
        return_value=mock_response,
    ) as mock_parse:
        result = await generate_sql(
            ques="How many unassigned incidents are there?",
            schema_context="incidents(id, assigned_to_id)",
        )

        assert result == expected_plan
        assert result.answerable is True

        # Verify today's date and schema were injected into the system prompt
        call_kwargs = mock_parse.call_args.kwargs
        messages = call_kwargs["messages"]
        assert len(messages) == 2
        assert date.today().isoformat() in messages[0]["content"]
        assert "incidents(id, assigned_to_id)" in messages[0]["content"]
        assert messages[1]["content"] == "How many unassigned incidents are there?"


@pytest.mark.asyncio
async def test_generate_sql_unanswerable():
    """Handles questions outside the schema or disallowed DML/DDL requests."""
    expected_plan = SQLPlan(answerable=False, sql="")

    mock_response = MagicMock()
    mock_response.choices = [MagicMock(message=MagicMock(parsed=expected_plan))]

    with patch(
        "app.llm.client.chat.completions.parse",
        new_callable=AsyncMock,
        return_value=mock_response,
    ):
        result = await generate_sql(
            ques="Delete all incidents from last year",
            schema_context="incidents(id, created_at)",
        )

        assert result.answerable is False
        assert result.sql == ""


@pytest.mark.asyncio
async def test_generate_sql_retry_with_previous_error():
    """Appends a third retry message when prev_sql and prev_err are passed."""
    corrected_plan = SQLPlan(
        answerable=True,
        sql="SELECT id FROM incidents LIMIT 10",
    )

    mock_response = MagicMock()
    mock_response.choices = [MagicMock(message=MagicMock(parsed=corrected_plan))]

    with patch(
        "app.llm.client.chat.completions.parse",
        new_callable=AsyncMock,
        return_value=mock_response,
    ) as mock_parse:
        result = await generate_sql(
            ques="Show 10 incidents",
            schema_context="incidents(id)",
            prev_sql="SELECT bad_col FROM incidents",
            prev_err='column "bad_col" does not exist',
        )

        assert result == corrected_plan

        messages = mock_parse.call_args.kwargs["messages"]
        assert len(messages) == 3
        assert messages[2]["role"] == "user"
        assert "SELECT bad_col FROM incidents" in messages[2]["content"]
        assert 'column "bad_col" does not exist' in messages[2]["content"]


@pytest.mark.asyncio
async def test_generate_sql_raises_when_parsed_is_none():
    """Raises ValueError if the LLM fails to return a structured SQLPlan."""
    mock_response = MagicMock()
    mock_response.choices = [MagicMock(message=MagicMock(parsed=None))]

    with patch(
        "app.llm.client.chat.completions.parse",
        new_callable=AsyncMock,
        return_value=mock_response,
    ):
        with pytest.raises(ValueError, match="did not return a usable SQL plan"):
            await generate_sql(
                ques="Count incidents",
                schema_context="incidents(id)",
            )


# ==========================================
# Tests for summarize_answer
# ==========================================

@pytest.mark.asyncio
async def test_summarize_answer_truncates_rows_and_serializes_dates():
    """Caps rows_shown at MAX_ROWS_FOR_SUMMARY and handles datetime objects via default=str."""
    rows = [
        {"id": i, "created_at": datetime(2026, 12, 31, 10, 0)}
        for i in range(25)
    ]

    mock_response = MagicMock()
    mock_response.choices = [
        MagicMock(message=MagicMock(content="There are 25 incidents returned."))
    ]

    with patch(
        "app.llm.client.chat.completions.create",
        new_callable=AsyncMock,
        return_value=mock_response,
    ) as mock_create:
        summary = await summarize_answer(
            ques="List recent incidents",
            sql="SELECT id, created_at FROM incidents LIMIT 100",
            rows=rows,
        )

        assert summary == "There are 25 incidents returned."

        messages = mock_create.call_args.kwargs["messages"]
        sent_payload = json.loads(messages[1]["content"])

        assert sent_payload["total_rows"] == 25
        assert len(sent_payload["rows_shown"]) == MAX_ROWS_FOR_SUMMARY
        assert sent_payload["rows_shown"][0]["created_at"] == "2026-12-31 10:00:00"


@pytest.mark.asyncio
async def test_summarize_answer_empty_rows():
    """Sends total_rows=0 cleanly and returns the LLM response."""
    mock_response = MagicMock()
    mock_response.choices = [MagicMock(message=MagicMock(content="no results"))]

    with patch(
        "app.llm.client.chat.completions.create",
        new_callable=AsyncMock,
        return_value=mock_response,
    ) as mock_create:
        summary = await summarize_answer(
            ques="Any critical incidents today?",
            sql="SELECT * FROM incidents WHERE priority = 'critical'",
            rows=[],
        )

        assert summary == "no results"
        sent_payload = json.loads(mock_create.call_args.kwargs["messages"][1]["content"])
        assert sent_payload["total_rows"] == 0
        assert sent_payload["rows_shown"] == []


@pytest.mark.asyncio
async def test_summarize_answer_handles_none_content():
    """Falls back to an empty string if message.content is None."""
    mock_response = MagicMock()
    mock_response.choices = [MagicMock(message=MagicMock(content=None))]

    with patch(
        "app.llm.client.chat.completions.create",
        new_callable=AsyncMock,
        return_value=mock_response,
    ):
        summary = await summarize_answer(
            ques="Count users",
            sql="SELECT COUNT(*) FROM users",
            rows=[{"count": 5}],
        )

        assert summary == ""
