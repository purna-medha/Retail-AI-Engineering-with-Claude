# Chatbot, RAG and agent for Nano Amazon. Start nano-amazon.py first, then run: uv run nano-amazon-ai.py
import os

import gradio as gr
import httpx
from anthropic import Anthropic, beta_tool
from dotenv import load_dotenv
from llama_index.core import Settings, SimpleDirectoryReader, VectorStoreIndex
from llama_index.embeddings.fastembed import FastEmbedEmbedding

load_dotenv()
client = Anthropic(api_key=os.environ["CLAUDE_API_KEY"])
SHOP_URL = "http://127.0.0.1:8000"


# 1. Chatbot: Claude answers with the product catalogue in the system prompt.
def chatbot(question):
    products = httpx.get(f"{SHOP_URL}/products").text
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=512,
        system=f"You are Nano Amazon's shopping assistant for Alice. Prices are whole INR. Products:\n{products}",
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


# 3. Agent: Claude decides which shop API to call. Each tool returns the shop's reply, including errors.
@beta_tool
def list_products() -> str:
    """List the products with their price in INR and remaining stock."""
    return httpx.get(f"{SHOP_URL}/products").text


@beta_tool
def list_orders() -> str:
    """List Alice's orders with their status."""
    return httpx.get(f"{SHOP_URL}/orders").text


@beta_tool
def place_order(product_id: str, quantity: int) -> str:
    """Order a quantity of one product."""
    return httpx.post(f"{SHOP_URL}/orders", json={"product_id": product_id, "quantity": quantity}).text


@beta_tool
def cancel_order(order_id: str) -> str:
    """Cancel an order. Only PLACED orders can be cancelled."""
    return httpx.post(f"{SHOP_URL}/orders/{order_id}/cancel").text


def agent(request):
    runner = client.beta.messages.tool_runner(
        model="claude-haiku-5-5",
        max_tokens=1024,
        max_iterations=5,
        system="You are Alice's shopping agent at Nano Amazon. Use the tools for products, stock and orders. All prices are whole INR.",
        tools=[list_products, list_orders, place_order, cancel_order],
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
