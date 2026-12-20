import sys
import urllib.request

TIMEOUT = 3


def main() -> int:
    if len(sys.argv) < 2:
        print("Використання: python3 tools/healthcheck.py http://127.0.0.1:8000")
        return 2
    url = sys.argv[1].rstrip("/") + "/health"
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT) as response:
            if response.status == 200:
                print("OK: сервіс живий")
                return 0
            print(f"Сервіс відповів кодом {response.status}")
            return 1
    except Exception as error:
        print(f"Сервіс не відповідає: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
