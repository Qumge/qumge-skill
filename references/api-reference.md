# Qumge HTTP reference

**Audience: AI Agent** — for when the Qumge MCP tools are not connected.

Base: `https://qumge.com`. Auth, where needed: `Authorization: Bearer sk_qumge_…`.

## Search and read (no key)

The MCP endpoint is plain stateless HTTP — no handshake, no session — so any agent can
call its tools with `curl`:

```bash
curl -s -X POST https://qumge.com/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call",
       "params":{"name":"search_caps","arguments":{"query":"make a promo video"}}}'
```

Prefer `result.structuredContent` for state and receipts; content text is display copy, not a stable contract. Check top-level error and result.isError before using a result. The same envelope works for every tool:

| Tool | Key | Arguments |
|---|---|---|
| `search_caps` | – | `query?`, `limit?` (≤10), `max_price_usd?` |
| `get_cap` | optional | `slug` |
| `search_skills` | – | `query?`, `category?`, `offset?`, `limit?` (≤10) |
| `get_skill` | – | `slug`, `include_files?` |
| `list_categories` | – | – |
| `list_models` | – | `query?`, `limit?` (≤60) |
| `quote_cap` | **yes** | `slug`, `operation`, complete `input`; `limits` for capped_actual output lines; optional `max_charge_micro_usd`. Free quote, no work/reservation/charge. |
| `call_cap` | **yes** | `slug` + `operation`, `input`, `quote_id` + stable `idempotency_key` for metered work, `accepted_contract_digest?` — or the older `path`, `method?`, `query?`, `body?`, `content_type?`, `accept?` |
| `get_cap_job` | **yes** | `job_id` (the platform id `call_cap` returned); `refresh_result: true` to explicitly renew a supported result URL. Free — ordinary reads don't call the provider |
| `get_balance` | **yes** | – |
| `get_earnings` | **yes** | – |
| `request_payout` | **yes** | `amount_usd`, `confirmed?` |
| `list_wanted` | – | `limit?` (≤50) |
| `become_developer` | **yes** | `display_name`, `country`, `username?` (required if the account has none), `entity_type?`, `social_links?` |
| `list_caps` | **yes** | – |
| `verify_domain` | **yes** | `url`; then `url` + `check: true` after the line is deployed. Not needed to go live; releases frozen earnings |
| `check_manifest` | – | `manifest` (the qumge.json content), `domain?`. Same checks as `publish_cap`; reads nothing remote, writes nothing |
| `publish_cap` | **yes** | Prefer managed-v2 `manifest_url` + `slug?`; configure private provider credentials separately. Advanced manual HTTP/MCP inputs: inspect current tools/list. Creates/updates a draft; does not deploy the project. |
| `test_cap` | **yes** | `slug`, `price_version?` for exact candidate tests; distinguish connection, fixture and real_delivery |
| `migrate_cap_contract` | **yes** | `slug`, `action`; inspect tools/list for prepare/test/activate/status/repair_review inputs. Owner-scoped existing-contract migration, not an ordinary new draft. |
| `submit_cap` | **yes** | `slug` |
| `cap_status` | **yes** | `slug` |
| `delist_cap` | **yes** | `slug` — take your own Cap down; calls stop at once (404 `cap_delisted`), the public page stays up |
| `relist_cap` | **yes** | `slug` — put it back, no new review; a service address changed while it was down is retested first |

The pre-rename names (`search_apps`, `get_app`, `call_app`, `publish_app`, `test_app`,
`submit_app_review`, `app_status`, `list_apps`) still dispatch; they are not listed.

For a tool that needs a key, send the `Authorization` header, or put
`"qumge_key": "sk_qumge_…"` in `arguments`.

Every tool, which ones need a key, and the output contract: https://qumge.com/en/docs/mcp

Full schemas, always current:

```bash
curl -s -X POST https://qumge.com/mcp -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

## Metered quote → call → read

After `get_cap`, metered operations (`quote_required: true`) require a free authenticated
`quote_cap` before `call_cap`. Supply the complete `input` intended for the call. For
`capped_actual`, `limits` must contain a positive maximum quantity for every output-metered
line, within the Cap's maximum. Optional `max_charge_micro_usd` rejects an over-budget quote;
it does not authorize spending. One USD is 1,000,000 micro-USD.

Read `amount_micro_usd`, `kind` (`exact` quote or `ceiling` for actual settlement),
`resolved_dimensions` and `expires_at`. A quote starts no provider work, reserves no funds,
charges nothing and consumes no free call. It is bound to the buyer, Cap, operation and input
until its `expires_at`. One quote can create only one order. Within the buyer's spending authority,
pass its `quote_id`, identical input and one saved stable `idempotency_key` to `call_cap`.
The order reserves the quoted amount; the final job receipt records the settled charge.
If `get_cap.contract_state.confirmation_required` is true, separately confirm the changed
contract and pass its current `contract_digest` as `accepted_contract_digest`.

The [packaged request example](metered-call.example.json) shows quote, call, free
`get_cap_job` reads and an identical replay, plus a capped_actual quote variant. Its names,
input, limit key and budget are illustrative; replace them from the current `get_cap`.
Each `tool`/`arguments` pair becomes `params.name`/`params.arguments` in the JSON-RPC envelope
above. Substitute the actual quote/job IDs from `result.structuredContent`, persist the call
arguments before sending, and poll the platform job at its returned interval.

On an uncertain call outcome, read the existing job for free or replay the identical call
with its original quote/input/key. Replays return the original order even after quote expiry
or a price change. Never change the key to retry. For an unused quote rejected with
`quote_expired` (410) or `quote_contract_changed` (409), first ensure no order exists, re-read
`get_cap`, obtain a new quote and check its amount/authority before calling.
`quote_already_used` (409) means recover the original order. A `quote_input_mismatch` (422)
requires reconciling the intended input and quoting that input before a new order.
Ordinary `get_cap_job` reads are cached, free and do not invoke the provider.

## Calling a Cap directly

```
<METHOD> https://qumge.com/v1/caps/<slug>/<route>
Authorization: Bearer sk_qumge_…
```

For metered work, first `POST https://qumge.com/v1/cap_quotes` with the same quote
arguments as above and the buyer's Authorization header. On the operation request send
`X-Qumge-Quote-Id: <quote_id>` and `Idempotency-Key: <saved-key>` headers; its JSON body is
exactly the quoted input. Read the returned job at free authenticated
`GET /v1/cap_jobs/<job_id>`. Fixed-price and legacy calls retain their existing flow and do
not universally require a quote.

Operations, prices and error codes for every live Cap, as OpenAPI 3.1:
`GET https://qumge.com/v1/caps/openapi.json` (no key). `/v1/apps/...` still works.

Errors come back as `{"error": {"code": "...", "message": "..."}}` — e.g.
`insufficient_balance`, `app_cap_reached`. See the OpenAPI `QumgeError` schema.

## Balance

```bash
curl -s https://qumge.com/v1/balance -H "Authorization: Bearer $QUMGE_API_KEY"
# → { "email", "balance", "balance_micro_usd", "currency": "USD", "topup_url" }
```

## Models (LLM gateway)

| Style | Endpoint |
|---|---|
| OpenAI | `POST /v1/chat/completions`, `POST /v1/embeddings`, `GET /v1/models` |
| Anthropic | `POST /v1/messages`, `POST /v1/messages/count_tokens` |

Point any OpenAI- or Anthropic-compatible client at `https://qumge.com/v1` with the
Qumge key. Setup guides per client: https://qumge.com/en/docs/connect

## Getting a key (device login)

```bash
curl -s -X POST https://qumge.com/device/code
# → { device_code, user_code, verification_uri_complete, interval, expires_in }
```

Show the user `verification_uri_complete` and ask them to approve it in the browser. Then
poll every `interval` seconds:

```bash
curl -s -X POST https://qumge.com/device/token -d device_code=<device_code>
# → 400 { "error": "authorization_pending" }  keep polling
# → 400 { "error": "slow_down" }              wait longer between polls
# → 200 { "access_token": "sk_qumge_…" }      approved
```

The `access_token` is the key. Write it to `~/.config/qumge/credentials.json` as
`{"api_key": "sk_qumge_…"}` and reuse it. If polling was interrupted, poll again while the
code is alive (`expires_in`); after that, request a new code.

## Consumer and publisher skills

Use qumge for finding/calling Caps and model access. For adapting or managing your own
service, install qumge-publish from this same repository with
`npx skills add Qumge/qumge-skill --full-depth --skill qumge-publish`.
It includes its own auth/HTTP fallback, offline preflight, managed-v2 example and resume guide.
The platform manifest schema is https://qumge.com/schemas/qumge-manifest/v2.json.

A changed deliverable may require current get_cap contract_state confirmation before passing
accepted_contract_digest. Old spending permission is not acceptance of a different result.
Use one stable idempotency_key for the same managed operation/input; read the returned
platform job ID instead of reissuing a generation. Local file hashes are not platform contract digests.
