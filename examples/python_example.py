"""SimpleLedger Japan Cosmetics Ingredient Check API: Python example (standard library only).

Unofficial. Not legal or regulatory advice. Verify with MHLW or a registered importer.
Source: Ministry of Health, Labour and Welfare, Standards for Cosmetics
(English provisional translation), https://www.mhlw.go.jp/content/001257665.pdf,
used under Public Data License 1.0.
"""
import json
import os
import urllib.parse
import urllib.request

BASE = "https://japan-cosmetics-api.simulatornfl.workers.dev"


def call(method, path, key=None, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", "simpleledger-examples/1.0")
    if key:
        req.add_header("Authorization", "Bearer " + key)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def main():
    key = os.environ.get("SIMPLELEDGER_API_KEY")
    if not key:
        key = call("POST", "/v1/keys/free")["api_key"]

    lookup = call("GET", "/v1/ingredients?q=" + urllib.parse.quote("Phenoxyethanol"), key)
    print(json.dumps(lookup, indent=2, ensure_ascii=False))

    formula = call("POST", "/v1/formula", key, {
        "ingredients": [
            "Mercury and its compounds",
            {"name": "Phenoxyethanol", "amount_g_per_100g": 2},
            "water",
        ],
        "cosmetic_type": "Cosmetics that may be used for mucosa",
    })
    print(json.dumps(formula, indent=2, ensure_ascii=False))

    mcp = call("POST", "/mcp", key, {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": "list_categories", "arguments": {}},
    })
    print(mcp["result"]["content"][0]["text"])


if __name__ == "__main__":
    main()
