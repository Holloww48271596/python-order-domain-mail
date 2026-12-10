import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.infrai_client import InfraiClient


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python scripts/verify_domain.py shop.example")
    data = InfraiClient().verify_domain(sys.argv[1])
    print("verification status:", data.get("verification", {}).get("status"))
