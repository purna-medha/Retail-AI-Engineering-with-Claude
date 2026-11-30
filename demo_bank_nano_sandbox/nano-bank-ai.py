# Chatbot, RAG and agent for Nano Bank. Start nano-bank.py first, then run: uv run nano-bank-ai.py
import os

import gradio as gr
import httpx
from anthropic import Anthropic, beta_tool
from dotenv import load_dotenv
from llama_index.core import Settings, SimpleDirectoryReader, VectorStoreIndex
from llama_index.embeddings.fastembed import FastEmbedEmbedding

load_dotenv()
client = Anthropic(api_key=os.environ["CLAUDE_API_KEY"])
BANK_URL = "http://127.0.0.1:8000/accounts/ACC101"


# 1. Chatbot: Claude answers with the account's balance in the system prompt.
def chatbot(question):
    statement = httpx.get(f"{BANK_URL}/statement/2025/1").json()  # Every statement includes the current balance.
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=512,
        system=f"You are Nano Bank's assistant for account ACC101. The balance is {statement['current_balance']} USD.",
        messages=[{"role": "user", "content": question}],
    )
    return "\n".join(block.text for block in response.content if block.type == "text")


# 2. RAG: LlamaIndex finds the closest guide, then Claude answers from it.
Settings.embed_model = FastEmbedEmbedding(model_name="BAAI/bge-small-en-v1.5")
documents = SimpleDirectoryReader(input_dir="rag_guides").load_data()
index = VectorStoreIndex.from_documents(documents)
retriever = index.as_retriever(similarity_top_k=1)


def rag(question):
    hits = retriever.retrieve(question)
    context = "\n\n".join(hit.node.text for hit in hits)
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=512,
        system="Answer from the guide excerpts. If they do not answer the question, say so.",
        messages=[{"role": "user", "content": f"Excerpts:\n{context}\n\nQuestion: {question}"}],
    )
    answer = "\n".join(block.text for block in response.content if block.type == "text")
    sources = [hit.node.metadata["file_name"] for hit in hits]
    return f"{answer}\n\nSources: {sources}"


# 3. Agent: Claude decides which bank API to call. Each tool returns the bank's reply, including errors.
@beta_tool
def get_statement(year: int, month: int) -> str:
    """Get the statement for one month: deposits, withdrawals, net flow and current balance in USD."""
    return httpx.get(f"{BANK_URL}/statement/{year}/{month}").text


@beta_tool
def deposit_money(amount: int) -> str:
    """Deposit a whole number of USD."""
    return httpx.post(f"{BANK_URL}/deposit", json={"amount": amount}).text


@beta_tool
def withdraw_money(amount: int) -> str:
    """Withdraw a whole number of USD."""
    return httpx.post(f"{BANK_URL}/withdraw", json={"amount": amount}).text


def agent(request):
    runner = client.beta.messages.tool_runner(
        model="claude-haiku-5-5",
        max_tokens=1024,
        max_iterations=5,
        system="You are the agent for Nano Bank account ACC101. Use the tools for recorded amounts. All amounts are whole USD.",
        tools=[get_statement, deposit_money, withdraw_money],
        messages=[{"role": "user", "content": request}],
    )
    answer = runner.until_done()
    return "\n".join(block.text for block in answer.content if block.type == "text")


if __name__ == "__main__":
    chatbot_ui = gr.Interface(fn=chatbot, inputs="textbox", outputs="textbox")
    rag_ui = gr.Interface(fn=rag, inputs="textbox", outputs="textbox")
    agent_ui = gr.Interface(fn=agent, inputs="textbox", outputs="textbox")
    demo = gr.TabbedInterface([chatbot_ui, rag_ui, agent_ui], ["Chatbot", "RAG", "Agent"])
    demo.launch(server_name="127.0.0.1")
