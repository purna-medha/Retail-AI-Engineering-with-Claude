# Nano Amazon

A small FastAPI + SQLite shop for classroom exercises, built like Nano Bank. `nano-amazon.py` is the shop. `nano-amazon-ai.py` adds a chatbot, RAG and an agent that use the shop's API.

| File | What it is |
|---|---|
| `nano-amazon.py` | The shop: products, orders and five API routes. Needs no API key. |
| `client-nano-amazon.py` | A script that calls the shop's API over HTTP |
| `nano-amazon-ai.py` | Chatbot, RAG and agent in a Gradio page. Talks to the shop over HTTP. |
| `nano-amazon-rag-client.py` | Retrieval experiment: compares a matched sentence with its sentence window |
| `rag_guides/` | The two guides the RAG features search: order status and order errors |
| `orders-sample.csv` | A messy orders file for data-processing exercises |

## Run

Requires Python 3.13+ and `uv`. From this folder:

```bash
uv sync
uv run nano-amazon.py
```

Open http://127.0.0.1:8000/docs to try the API. Stop Nano Bank first if it is already using port 8000.

## Run the client

Keep the server running. In a second terminal, from this folder:

```bash
uv run client-nano-amazon.py
```

The client lists products and orders, buys two mice, looks up the new order and cancels it. Stock returns to its previous level, and the cancelled order stays in history. Each run adds one cancelled order.

## Run the AI features

Keep the server running. In a second terminal, from this folder:

```bash
uv run nano-amazon-ai.py
```

Open http://127.0.0.1:7860. Each tab is one application pattern, and each talks to the shop over HTTP:

- **Chatbot**: one Claude call, with the product catalogue in the system prompt.
- **RAG**: LlamaIndex embeds the `rag_guides/` files, retrieves the one closest to the question, and Claude answers from it.
- **Agent**: Claude calls `list_products`, `list_orders`, `place_order` and `cancel_order`, which call the shop's API. The shop's checks still apply, so out-of-stock orders and cancelling a shipped order are refused.

The AI features need `CLAUDE_API_KEY` in a `.env` file in this folder or a parent folder. The shop itself needs no key.

## Run the retrieval experiment

Keep the server running, then:

```bash
uv run nano-amazon-rag-client.py
```

It asks whether a SHIPPED order can be cancelled and what happens to stock. The best-matching sentence holds one of the two facts. Its sentence window, the sentence plus its neighbours, holds both.

## The entire API

| Request | What it does |
|---|---|
| `GET /products` | List the five products, prices and remaining stock |
| `GET /orders` | List Alice's orders |
| `GET /orders/ORD101` | Look up a single order |
| `POST /orders` | Place an order with `{"product_id": "P101", "quantity": 2}` |
| `POST /orders/ORD101/cancel` | Cancel a PLACED order and restore stock |

Seeded products: P101 Wireless Mouse ₹500; P102 Keyboard ₹1,000; P103 USB Cable ₹300; P104 Notebook ₹250; P105 Laptop Stand ₹750 (out of stock).

Seeded orders: ORD101 PLACED, ORD102 SHIPPED, ORD103 DELIVERED. Only PLACED orders can be cancelled. Repeated cancellation returns the cancelled order without restoring stock twice. Unknown IDs return 404; insufficient stock or blocked cancellation returns 409; invalid quantities or extra request fields return 422. The server calculates totals from catalogue prices.

Data persists in `nano_amazon_simple.db` in the folder you start the server from. To reset, stop the server and delete that file. Set `AMAZON_DATABASE_URL` to use a different SQLite file. Like Nano Bank, this uses one shared database session for sequential, single-user classroom requests.

## Verify the sandbox

```bash
uv run python -m unittest discover -s tests -v
```

The tests use temporary databases and check server-calculated totals, stock changes, cancellation, invalid requests and seed preservation.
