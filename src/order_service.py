from dataclasses import dataclass

from .infrai_client import InfraiClient

# The application-facing idiom is InfraiClient().send_email.


@dataclass(frozen=True)
class OrderRequest:
    order_id: str
    customer_email: str
    total_cents: int
    state: str
    tracking_code: str | None = None


def process_order(order: OrderRequest, client: InfraiClient) -> dict[str, str]:
    if order.state == "paid":
        result = client.send_email(order.customer_email, f"Receipt for order {order.order_id}", f"<p>Order {order.order_id}: ${order.total_cents / 100:.2f}</p>", f"receipt-{order.order_id}")
        return {"action": "receipt", "message_id": str(result.get("message_id", ""))}
    if order.state == "shipped" and order.tracking_code:
        result = client.send_email(order.customer_email, f"Order {order.order_id} is on the way", f"<p>Tracking: {order.tracking_code}</p>", f"shipping-{order.order_id}")
        return {"action": "shipping", "message_id": str(result.get("message_id", ""))}
    return {"action": "none", "message_id": ""}
