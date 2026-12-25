# SimpleLedger Japan Cosmetics Ingredient Check API + MCP

Live API: https://japan-cosmetics-api.simulatornfl.workers.dev

Look up an ingredient in Japan's Standards for Cosmetics, check a formula, and list the appendix categories. The data is MHLW's English provisional translation only. JCIA material is not included.

**Unofficial. Not legal or regulatory advice.** Verify with MHLW or a registered importer. Not affiliated with the Ministry of Health, Labour and Welfare. An ingredient that is not listed in these appendices is not thereby permitted. This API does not determine that a formula complies with Japanese law.

## Plans

| Plan | Price / month | Calls / month | How to get a key |
|---|---:|---:|---|
| Free | $0 | 100 | `POST /v1/keys/free` (no email) |
| Starter | $29 | 5,000 | [Buy Starter](https://buy.stripe.com/14A8wO8v68az2qB5MIcbC2v) |
| Pro | $79 | 25,000 | [Buy Pro](https://buy.stripe.com/00w00ibHiaiHe9j4IEcbC2w) |
| Business | $199 | 100,000 | [Buy Business](https://buy.stripe.com/5kQcN43aMcqPghr5MIcbC2x) |

Paid keys are not issued automatically after checkout yet. After you pay, reply to your Stripe receipt and a paid key will be issued.

Pass the key as `Authorization: Bearer <key>` or `X-API-Key: <key>`.

## Endpoints

| Endpoint | Auth | Purpose |
|---|---|---|
| `GET /v1/ingredients?q=` | key | Look up an ingredient: prohibited, restricted with its printed limit, or on a preservative or UV-absorber list |
| `GET /v1/ingredients/{id}` | key | One structured entry |
| `POST /v1/formula` | key | Check a formula. Body: `{"ingredients": ["Boric acid", {"name": "Phenoxyethanol", "amount_g_per_100g": 2}]}`, optional `product_category` and `cosmetic_type` |
| `GET /v1/categories` | key | List the categories |
| `POST /mcp` | key for `tools/call` | MCP tools `lookup_ingredient`, `check_formula`, `list_categories` |
| `POST /v1/keys/free` | none | Free key, 100 calls/month, no email |
| `GET /health` | none | Status and entry count |
| `GET /openapi.json` | none | OpenAPI spec (also in this repo as [openapi.json](openapi.json)) |

## Quick start (curl)

```bash
# 1. Get a free key
curl -X POST https://japan-cosmetics-api.simulatornfl.workers.dev/v1/keys/free

# 2. Look up an ingredient
curl -H "Authorization: Bearer YOUR_KEY" \
  "https://japan-cosmetics-api.simulatornfl.workers.dev/v1/ingredients?q=Phenoxyethanol"

# 3. Check a formula
curl -X POST https://japan-cosmetics-api.simulatornfl.workers.dev/v1/formula \
  -H "Authorization: Bearer YOUR_KEY" -H "Content-Type: application/json" \
  -d '{"ingredients":["Mercury and its compounds",{"name":"Phenoxyethanol","amount_g_per_100g":2},"water"],"cosmetic_type":"Cosmetics that may be used for mucosa"}'
```

Live checks on Dec 24, 2026: the lookups for Boric acid, Phenoxyethanol and Mercury and its compounds matched the PDF; the formula check flagged Phenoxyethanol at 2 g per 100 g as above the printed maximum of 1.0; water was labeled not listed, which is not a permission.

## MCP

Remote MCP server: `https://japan-cosmetics-api.simulatornfl.workers.dev/mcp`

- `tools/list` is open.
- `tools/call` needs your API key in `Authorization: Bearer <key>` or `X-API-Key: <key>`.
- Tools: `lookup_ingredient` (`q`), `check_formula` (`ingredients`, optional `product_category`, `cosmetic_type`) and `list_categories`.

```bash
curl -X POST https://japan-cosmetics-api.simulatornfl.workers.dev/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'

curl -X POST https://japan-cosmetics-api.simulatornfl.workers.dev/mcp \
  -H "Content-Type: application/json" -H "Authorization: Bearer YOUR_KEY" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"lookup_ingredient","arguments":{"q":"Formalin"}}}'
```

Client config for MCP clients that support remote HTTP servers with custom headers:

```json
{
  "mcpServers": {
    "japan-cosmetics": {
      "url": "https://japan-cosmetics-api.simulatornfl.workers.dev/mcp",
      "headers": { "Authorization": "Bearer YOUR_KEY" }
    }
  }
}
```

## Examples

- [examples/curl.sh](examples/curl.sh)
- [examples/python_example.py](examples/python_example.py) (standard library only)
- [examples/javascript_example.mjs](examples/javascript_example.mjs) (Node 18+, built-in fetch)

## Source and license

- Source: Ministry of Health, Labour and Welfare, Standards for Cosmetics (Ministry of Health and Welfare Notification No.331 of 2000), English provisional translation: https://www.mhlw.go.jp/content/001257665.pdf
- The PDF is marked "Original: Japanese" and "Provisional Translation".
- Terms: https://www.mhlw.go.jp/chosakuken/index.html. MHLW content is used under Public Data License 1.0 unless marked otherwise: https://www.digital.go.jp/resources/open_data/public_data_license_v1.0. PDL 1.0 allows commercial use with attribution, and requires a note when the content is edited.
- Attribution: Source: Ministry of Health, Labour and Welfare, Standards for Cosmetics (English provisional translation), https://www.mhlw.go.jp/content/001257665.pdf, used under Public Data License 1.0. Parsed and structured by SimpleLedger; MHLW did not create this structured form.
- Edits: SimpleLedger parsed the PDF tables and structured them into records. Ingredient names, limits and category labels are copied from the English provisional translation, including its spelling.
- Blank cells in the type tables marked (*1) are recorded as prohibited, following the PDF footnote: "Blank indicates that it is prohibited to be used, and ○ indicates that there is no upper limit for the amount of ingredient."

Dataset: 136 structured entries.

| Appendix | Entries |
|---|---:|
| Appendix 1, prohibited materials | 30 |
| Appendix 2-1, restricted in all types of cosmetics | 4 |
| Appendix 2-2, restricted by type or intended purpose | 17 |
| Appendix 2-3, restricted by type of cosmetics | 3 |
| Appendix 3-1, preservatives restricted in all types | 16 |
| Appendix 3-2, preservatives restricted by type | 32 |
| Appendix 4-1, UV absorbers restricted in all types | 6 |
| Appendix 4-2, UV absorbers restricted by type | 28 |

Limits of the dataset:

- In the English PDF, the maximum-amount cell for Sodium lauroyl sarcosinate under Toothpaste is blank. The footnote that a blank means prohibited is printed for the (*1) type tables, not for that table. The API reports status `no_limit_printed` and does not infer a prohibition.
- The tar color list is in the Ministerial Ordinance for the Designation of Tar Colors That May Be Used in Medical Drugs, Etc. (Ministry of Health and Welfare Ordinance No.30 of 1966), not in this PDF, so tar colors are not included. The PDF says Red No.219 and Yellow No.204 may be incorporated only in cosmetics applied to hair and nails.
- The PDF also states: "Glycerin mixed with cosmetics should contain diethylene glycol less than 0.1g per 100g glycerin."

## License

The example code and documentation in this repository are MIT licensed; see [LICENSE](LICENSE). The MIT license covers SimpleLedger's own code and docs only. The MHLW Standards for Cosmetics content served by the API is not part of this repository and stays under Public Data License 1.0: https://www.digital.go.jp/resources/open_data/public_data_license_v1.0
