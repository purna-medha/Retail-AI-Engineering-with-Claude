# Participant starter. Run uv run capstone-starter.py from this folder.
import os

import gradio as gr
from anthropic import Anthropic, beta_tool
from dotenv import load_dotenv

load_dotenv()
client = Anthropic(api_key=os.getenv("CLAUDE_API_KEY"))
MODEL = os.getenv("CLAUDE_MODEL")

RUNS = {
    "ORDERS-097": {"status": "SUCCEEDED", "rows_loaded": 16_920, "error_code": None},
    "ORDERS-098": {"status": "SUCCEEDED", "rows_loaded": 17_604, "error_code": None},
    "ORDERS-099": {"status": "FAILED", "rows_loaded": 0, "error_code": "DUPLICATE_ORDER_IDS"},
    "ORDERS-100": {"status": "SUCCEEDED", "rows_loaded": 19_245, "error_code": None},
    "ORDERS-101": {"status": "SUCCEEDED", "rows_loaded": 18_742, "error_code": None},
    "ORDERS-102": {"status": "FAILED", "rows_loaded": 0, "error_code": "MISSING_FILE"},
}
MORNING_RUN_ID = "ORDERS-102"


# 1. Chatbot


def chatbot(question):
    # TODO: Send the morning run record and question to Claude.
    # Use client.messages.create() with model=MODEL, max_tokens, system, and messages.
    # Put the record and instruction in system. Send the question as a user message.
    # Read the text blocks from response.content.
    # See ../slides/m3-application-patterns.md:25 for the API call and response text.
    # See ../slides/m3-application-patterns.md:74 for adding data to a callback.
    return "Complete chatbot() for Lab 1."


# 2. RAG

GUIDE_TEXT = {
    "missing-file.md": (
        "Missing orders file. Check the inbound folder and expected delivery time. "
        "Contact the source owner if the file is missing. Rerun the load after it arrives."
    ),
    "duplicate-order-ids.md": (
        "Duplicate order IDs. Quarantine duplicate rows and ask the source owner "
        "for a corrected file. Rerun the load with the corrected file."
    ),
}

# TODO: Build a one-result LlamaIndex retriever over GUIDE_TEXT.
# Import Document and VectorStoreIndex from llama_index.core.
# Import FastEmbedEmbedding from llama_index.embeddings.fastembed.
# Store each filename under file_name in its document metadata.
# Use VectorStoreIndex.from_documents() and index.as_retriever(similarity_top_k=1).
# See ../slides/m5-llamaindex-claude-rag.md:112 for embeddings and indexing.


def rag(question):
    # TODO: Retrieve one note. Ask Claude to answer from it and cite its filename.
    # Use retriever.retrieve(question). Read hit.node.text and
    # hit.node.metadata["file_name"] from the first hit.
    # See ../slides/m5-llamaindex-claude-rag.md:149 for passing excerpts to Claude.
    return "Complete rag() for Lab 2."


# 3. Agent


@beta_tool
def get_run_status(run_id: str) -> str:
    """Look up an orders load run by ID."""
    # TODO: Print the run ID and return its status as JSON.
    # Use RUNS.get(run_id) for the lookup. Import json and use json.dumps().
    # See ../slides/m7-agent-application-building.md:189 for a lookup tool example.
    raise NotImplementedError("Complete get_run_status() for Lab 3.")


def agent(question):
    # TODO: Give Claude get_run_status as its only tool and return the final answer.
    # Pass tools=[get_run_status] to client.beta.messages.tool_runner().
    # Call runner.until_done() and extract the text blocks as in the chatbot.
    # See ../slides/m7-agent-application-building.md:205 for the tool runner.
    return "Complete agent() for Lab 3."


if __name__ == "__main__":
    chatbot_ui = gr.Interface(fn=chatbot, inputs="textbox", outputs="textbox")
    rag_ui = gr.Interface(fn=rag, inputs="textbox", outputs="textbox")
    agent_ui = gr.Interface(fn=agent, inputs="textbox", outputs="textbox")
    demo = gr.TabbedInterface([chatbot_ui, rag_ui, agent_ui], ["Chatbot", "RAG", "Agent"])
    demo.launch(server_name="127.0.0.1")
