# Text-to-SQL Agent

Ask a sales database questions in plain English. Built with LangGraph, SQLite and Streamlit. The data is synthetic.

## Run
1. Install [Ollama](https://ollama.com), then `ollama pull qwen2.5:7b` (free, runs locally).
2. `pip install -r requirements.txt`
3. `python seed.py`
4. `streamlit run app.py`

Another OpenAI-compatible service also works: set `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL`. Never commit a key.

## Check
    python -m pytest -q     # logic and safety tests, no model needed
    python evaluate.py      # 15 questions against the real model

**My result:** _add model name and score after running evaluate.py_

## How it works
`write_sql -> execute -> (error? back to write_sql, max 3 tries) -> end`

The model sees only the table definitions and the question, never the rows.

## Safety
The database opens read-only, an authorizer permits only reads, one statement runs at a time, and queries stop after 5 seconds with at most 500 rows.

## Limits
A query can run successfully and still answer the wrong question. Always check the SQL.

## Questions to be able to answer
- What makes this an agent rather than one prompt? It acts, sees the result and retries.
- Why not rely on the prompt to prevent deletes? A model can ignore instructions; the database cannot.
- Why compare results instead of SQL text? Different queries can be equally correct.
