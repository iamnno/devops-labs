import sys

import requests

n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
for i in range(1, n + 1):
    try:
        r = requests.get(f"http://localhost:8000/orders/{i}", timeout=5)
        print(i, r.status_code)
    except requests.RequestException as e:
        print(i, "error", e)
