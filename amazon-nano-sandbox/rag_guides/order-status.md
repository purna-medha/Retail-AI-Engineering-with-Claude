# Order status

A new order starts as PLACED. The shop then marks it SHIPPED, and finally
DELIVERED.

Only a PLACED order can be cancelled. Cancelling returns the order's quantity
to the product's stock.

A cancelled order stays in the order history with the status CANCELLED.
