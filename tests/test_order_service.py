from src.order_service import OrderRequest, process_order


class FakeClient:
    def __init__(self):
        self.calls = []

    def send_email(self, to, subject, html, request_key):
        self.calls.append((to, subject, html, request_key))
        return {"message_id": "m-1"}


def test_paid_order_sends_receipt_and_pending_order_is_quiet():
    client = FakeClient()
    paid = OrderRequest("A-7", "buyer@example.com", 1999, "paid")
    pending = OrderRequest("A-8", "buyer@example.com", 1999, "pending")
    assert process_order(paid, client) == {"action": "receipt", "message_id": "m-1"}
    assert process_order(pending, client) == {"action": "none", "message_id": ""}
    assert len(client.calls) == 1
