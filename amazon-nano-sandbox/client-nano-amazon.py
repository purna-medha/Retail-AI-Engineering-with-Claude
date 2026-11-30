import httpx

url = "http://127.0.0.1:8000"

# In Postman, use the same HTTP method, URL, and JSON body as these calls.

# Products, prices (INR) and remaining stock
# curl http://127.0.0.1:8000/products
print(httpx.get(url = f"{url}/products").json())

# Alice's orders
# curl http://127.0.0.1:8000/orders
print(httpx.get(url = f"{url}/orders").json())

# Buy two wireless mice
# curl -X POST http://127.0.0.1:8000/orders \
#   -H 'Content-Type: application/json' \
#   -d '{"product_id": "P101", "quantity": 2}'
response = httpx.post(
    url  = f"{url}/orders",
    json = {"product_id": "P101", "quantity": 2},
)
order = response.json()
print(order)

# Look up the new order
# curl http://127.0.0.1:8000/orders/<order_id>
print(httpx.get(f"{url}/orders/{order['id']}").json())

# Cancel it (stock returns to the catalogue)
# curl -X POST http://127.0.0.1:8000/orders/<order_id>/cancel
response = httpx.post(url = f"{url}/orders/{order['id']}/cancel")
print(response.json())
