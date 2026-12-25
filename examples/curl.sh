#!/usr/bin/env bash
# SimpleLedger Japan Cosmetics Ingredient Check API: curl examples.
# Unofficial. Not legal or regulatory advice. Source: MHLW, Standards for Cosmetics (English provisional translation), PDL 1.0.
set -euo pipefail
BASE="https://japan-cosmetics-api.simulatornfl.workers.dev"

echo "== health"
curl -sS "$BASE/health"

echo "== free key (100 calls/month)"
KEY="${SIMPLELEDGER_API_KEY:-$(curl -sS -X POST "$BASE/v1/keys/free" | sed -n 's/.*"api_key"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')}"

echo "== lookup Phenoxyethanol"
curl -sS -H "Authorization: Bearer $KEY" "$BASE/v1/ingredients?q=Phenoxyethanol"

echo "== formula check"
curl -sS -X POST "$BASE/v1/formula" \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"ingredients":["Mercury and its compounds",{"name":"Phenoxyethanol","amount_g_per_100g":2},"water"],"cosmetic_type":"Cosmetics that may be used for mucosa"}'

echo "== categories"
curl -sS -H "Authorization: Bearer $KEY" "$BASE/v1/categories"

echo "== MCP tools/list (open)"
curl -sS -X POST "$BASE/mcp" -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'

echo "== MCP tools/call lookup_ingredient"
curl -sS -X POST "$BASE/mcp" -H "Content-Type: application/json" -H "Authorization: Bearer $KEY" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"lookup_ingredient","arguments":{"q":"Formalin"}}}'
