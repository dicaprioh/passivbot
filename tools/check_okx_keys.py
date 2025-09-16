"""
Lightweight OKX API key tester.

Usage (PowerShell):
    python tools\check_okx_keys.py

It reads api-keys.json in repo root, looks for keys with names containing 'okx', and attempts a harmless fetch_balance call.
"""
import json
import asyncio
import os
import sys

try:
    import ccxt.async_support as ccxt_async
except Exception as e:
    print("ccxt.async_support not available:", e)
    sys.exit(2)

ROOT = os.path.dirname(os.path.dirname(__file__))
KEYS_PATH = os.path.join(ROOT, "api-keys.json")

async def check_key(name, info):
    exchange_id = info.get("exchange", "okx") if isinstance(info, dict) else "okx"
    try:
        ex = getattr(ccxt_async, exchange_id)(
            {
                "apiKey": info.get("key"),
                "secret": info.get("secret"),
                "password": info.get("passphrase"),
            }
        )
        if info.get("test"):
            if hasattr(ex, "set_sandbox_mode"):
                ex.set_sandbox_mode(True)
            elif hasattr(ex, "set_sandbox"):
                ex.set_sandbox(True)
        try:
            bal = await ex.fetch_balance()
            print(f"{name}: OK (balance fetch succeeded)")
        except Exception as e:
            print(f"{name}: AUTH ERROR: {e}")
        await ex.close()
    except Exception as e:
        print(f"{name}: ERROR creating exchange instance: {e}")

async def main():
    if not os.path.exists(KEYS_PATH):
        print(f"{KEYS_PATH} not found")
        return
    data = json.load(open(KEYS_PATH))
    tasks = []
    for k, v in data.items():
        if "okx" in k.lower():
            tasks.append(asyncio.create_task(check_key(k, v)))
    if not tasks:
        print("No OKX keys found in api-keys.json (keys named like 'okx_01')")
        return
    await asyncio.gather(*tasks)

if __name__ == '__main__':
    asyncio.run(main())

