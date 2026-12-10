# Order updates with a verified sending domain

This small Python service follows an e-commerce order from checkout to fulfillment and sends the customer a receipt or a shipping update. Infrai keeps the integration to one `INFRAI_API_KEY` and plain HTTP calls, so the content of each message stays visible in the application code.

## The workflow

`src/order_service.py` accepts an `OrderRequest`, records the checkout decision, and chooses a message from the order state:

- `paid` produces a receipt containing the order number and total.
- `shipped` produces a fulfillment update with the tracking code.
- any other state is acknowledged without sending an email.

Before sending real mail, `scripts/verify_domain.py` calls the domain verification endpoint and prints the returned `verification.status`. The send path intentionally uses the account's default sender; the recipient, subject, and HTML body are the only message details this example needs.

## Run it locally

Set a key and the address used by the demo, then run the two concrete commands:

```bash
export INFRAI_API_KEY=your_key
export DEMO_EMAIL_TO=you@example.com
python scripts/verify_domain.py shop.example
python scripts/run_order.py
```

The demo prints the returned `message_id` for a paid order and skips a pending order. A real checkout handler can construct the same typed request and call `process_order`.

## What to copy

`src/infrai_client.py` decodes `{ok, data, error, metadata}` before deciding whether a response is a business result or a transport failure. It sends an explicit POST, honors `Retry-After` on 429 responses, and attaches a stable client request key to writes. The order service then turns that small client into a content-focused workflow rather than a generic mail wrapper.

The focused test names the input and expected result: a paid order sends one receipt, while a pending order sends nothing. Run it with:

```bash
pytest -q
```

## License

MIT

## Before you deploy: Python Order Domain Mail

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Python Order Domain Mail.

**Account & key**

**Python Order Domain Mail:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**Python Order Domain Mail: Email deliverability (required for real sending)**
- **Python Order Domain Mail:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Python Order Domain Mail:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Python Order Domain Mail:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
