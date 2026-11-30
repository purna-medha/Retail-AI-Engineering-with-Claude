# Order errors

HTTP 422 means the request failed validation. A quantity must be a positive
whole number, and the request may only contain product_id and quantity.

HTTP 409 means the product does not have enough stock, or the order is no
longer PLACED and cannot be cancelled.

HTTP 404 means the product or order ID does not exist.
