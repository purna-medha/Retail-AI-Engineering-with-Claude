# Nano Amazon Capstone for Data Engineers

**Did the morning orders load succeed?**

You're on call for the retail orders pipeline. Build three small features that help the team read a run result, find the right runbook, and look up a run by ID.

| Lab | What you build | Time |
| --- | --- | --- |
| 1. Chatbot | Summarize a supplied run record | 10 min |
| 2. RAG | Find and cite a runbook note | 15 min |
| 3. Agent | Look up a run using one tool | 15 min |

## Setup on Windows

From the repository folder in PowerShell, run these commands and open the URL printed by Gradio.

```powershell
cd amazon-nano-sandbox
uv run capstone-starter.py
```

`uv run` installs the project dependencies as needed. [uv project setup](https://docs.astral.sh/uv/concepts/projects/sync/#automatic-lock-and-sync)

For first-time Claude setup, create an `.env` in `amazon-nano-sandbox` from `.env.example`. Open it with `notepad .env`, set `CLAUDE_API_KEY` and `CLAUDE_MODEL`, and save.

If `uv` is missing, run this once in PowerShell and then reopen your terminal. [uv installation on Windows](https://docs.astral.sh/uv/getting-started/installation/#winget)

```powershell
winget install --id=astral-sh.uv -e
```

Edit the three numbered sections in [capstone-starter.py](capstone-starter.py). The hints and slide references are beside the TODOs. The starter follows the same layout as [nano-amazon-ai.py](nano-amazon-ai.py) and includes the six sample runs and two runbook notes. Restart the script after each lab.

## Lab 1. Chatbot for the Morning Handover

1. In `chatbot(question)`, read the morning record from `RUNS` using `MORNING_RUN_ID`.
2. Use the supplied `client` and `MODEL` to send the record and question to Claude. Ask for a short handover with the status, rows loaded, and any recorded error.
3. In the Chatbot tab, ask **Did the morning orders load succeed?** Compare the reply to the supplied record.

## Lab 2. RAG for the Orders Runbook

1. Above `rag(question)`, build a LlamaIndex retriever from `GUIDE_TEXT`. Put each filename in its document metadata and set the retriever to return one match. Use the FastEmbed model from `nano-amazon-ai.py`. The model may download on the first run.
2. In `rag(question)`, retrieve the best match and pass its text and filename to Claude with the question. Ask for an answer grounded in the note and a filename citation.
3. Ask **What should I do when the orders file is missing?** Then ask **How do I handle duplicate order IDs?** Check which note each question retrieves.

## Lab 3. Agent for Run Status

1. Complete `get_run_status(run_id)` to look up the ID in `RUNS` and return a JSON string. Return a clear result for an unknown ID and print the ID requested by the tool.
2. In `agent(question)`, register that one tool with Claude's tool runner. Tell Claude to use the tool for run status.
3. Ask **Did ORDERS-102 succeed?** Check the terminal for the tool call. Then ask **How many orders did ORDERS-100 load?** and try the unknown ID `ORDERS-999`.
4. If you finish early, ask the agent to compare the morning run with any earlier run. Check whether it calls the same tool twice.

## Walkthrough

Show one handover summary, one RAG answer with its source, and one agent answer with its terminal tool call.
