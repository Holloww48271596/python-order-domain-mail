import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.infrai_client import InfraiClient
from src.order_service import OrderRequest, process_order


client = InfraiClient()
paid = OrderRequest("ORD-1042", os.environ["DEMO_EMAIL_TO"], 2599, "paid")
pending = OrderRequest("ORD-1043", os.environ["DEMO_EMAIL_TO"], 1200, "pending")
print(process_order(paid, client))
print(process_order(pending, client))
