// SimpleLedger Japan Cosmetics Ingredient Check API: JavaScript example (Node 18+, built-in fetch).
// Unofficial. Not legal or regulatory advice. Source: MHLW, Standards for Cosmetics (English provisional translation), PDL 1.0.
const BASE = "https://japan-cosmetics-api.simulatornfl.workers.dev";

async function call(method, path, { key, body } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (key) headers.Authorization = `Bearer ${key}`;
  const res = await fetch(BASE + path, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`${method} ${path} -> ${res.status}: ${await res.text()}`);
  return res.json();
}

let key = process.env.SIMPLELEDGER_API_KEY;
if (!key) key = (await call("POST", "/v1/keys/free")).api_key;

const lookup = await call("GET", "/v1/ingredients?q=" + encodeURIComponent("Phenoxyethanol"), { key });
console.log(JSON.stringify(lookup, null, 2));

const formula = await call("POST", "/v1/formula", {
  key,
  body: {
    ingredients: ["Mercury and its compounds", { name: "Phenoxyethanol", amount_g_per_100g: 2 }, "water"],
    cosmetic_type: "Cosmetics that may be used for mucosa",
  },
});
console.log(JSON.stringify(formula, null, 2));

const mcp = await call("POST", "/mcp", {
  key,
  body: {
    jsonrpc: "2.0",
    id: 1,
    method: "tools/call",
    params: { name: "lookup_ingredient", arguments: { q: "Formalin" } },
  },
});
console.log(mcp.result.content[0].text);
