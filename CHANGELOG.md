# Changelog

## 0.9.0 — 2026-12-22

- Keep only the order of steps and authority limits in the consumer skill. Quote lifetimes,
  limits, free-call rules and rejection handling now come from Qumge's tool results.
- Accept metered `pricing` as a billed operation in the publisher preflight, follow the
  server's execution defaults, and report missing examples as non-blocking advice.
- Add the server's metered manifest examples to CI and point publishers at `check_manifest`.
- Drop the "older server without confirm_digest" branch; mention `npx -y qumge-mcp` and
  `npx skills update`.

## 0.8.1 — 2026-11-17

- Teach free authenticated metered quotes, exact/ceiling budgets, quote-bound calls and safe recovery.
- Add a packaged quote/call/job example and metadata/schema checks while preserving fixed-price and legacy calls.

## 0.8.0 — 2026-11-01

- Preserve the root qumge consumer skill and add self-contained qumge-publish in the same repo.
- Add offline local-readiness checks, versioned JSON reports, managed-v2 example and resume guidance.
- Keep legacy reference paths as a publisher pointer/current v2 example; no new MCP or runtime.
- Document root-skill discovery and explicit full-depth publisher installation.
- Align tool docs with current migration/confirmation/idempotency interfaces; separate local checks,
  deployment, platform fixtures, live publication and real delivery.

## 0.7.2 — 2026-10-27

- Developers can take their own Cap down and put it back: `delist_cap` stops calls at once
  (404 `cap_delisted`, so a caller can tell "the developer closed" from "qumge stopped it"),
  the public page stays up marked as delisted, and `relist_cap` needs no new review. A service
  address changed while it was down is retested before it goes back live.

## 0.7.1 — 2026-10-26

- Choose the complete buyer outcome before selecting MCP, API or internal functions; compose partial steps privately.
- Use managed manifest v2, distinguish connection/fixture/real delivery, and reuse existing owner approvals.
- Require a public HTTPS Cap icon before publication; preserve account-data isolation guidance.

## 0.7.0 — 2026-10-09

- Naming: a capability is now called a **Cap** everywhere in prose — "one finished job: one call in,
  one complete result out, paid per result". Tool names (`search_caps`, `call_cap`, …) are unchanged.

- Publishing: check whose data a project's tools touch before publishing them. Tools that act on
  the caller's own account (their notes, settings, balance) are never published as they are —
  every buyer's call goes out with the same developer token. Sell an account-free input → result
  job instead, or use the signed variant and key per-buyer data on `Qumge-User`.
- An MCP tool error (`isError: true`) is no longer charged; "fail loudly" is now a publishing rule.
- MCP servers: one fixed bearer token (`upstream_token`), no OAuth sign-in; session-handshake
  servers work.

## 0.6.0 — 2026-10-07

- qumge.json: describe a capability in a file at `/.well-known/qumge.json`; `publish_cap` takes `manifest_url`.
  Per-operation `free_calls` gives topped-up users a free trial. Tool names are unchanged.
- Corrected: a capability's price is set by its developer — no claim that it matches the direct price.

## 0.5.0 — 2026-10-01

- Going live no longer waits for `verify_domain`. A cap on an unverified domain is live and
  charges callers, but its earnings stay frozen until the domain is verified; verifying
  releases them (30 days after each call). A domain another developer verified can't be used.
- `get_earnings` shows the frozen amount. DNS TXT verification only counts on the host itself.
- The Publish page takes a pasted service URL and goes live in one click; the GitHub project
  scan is gone (GitHub is only for importing skills).

## 0.4.1 — 2026-10-01

- Publishing rule: every billed operation delivers one complete result for one clear input.
  Helper steps are free; a result that needs several calls is wrapped into one endpoint.

## 0.4.0 — 2026-10-01

- Publishing is one flow the agent runs inside the user's project: it works out what the
  project has (MCP first, then an API with a key, else build an endpoint), proposes a price,
  and asks the user only three things — the price, "it's deployed", "go live".
- New tool `verify_domain`: get the verification line, ship it with the next deploy, then
  `verify_domain(check: true)`.
- `build-a-capability.md`: the default endpoint now checks an API key the agent generates
  (`auth_mode: "api_key"`); the signed variant is for usage-based billing, per-caller records
  or slow jobs.

## 0.3.0 — 2026-09-30

- Publishing starts from what the project already has: a remote MCP server (`mcp_url`), a
  public API with an API key (`auth_mode: "api_key"` — no code to write), or neither.
- New `references/build-a-capability.md`: a step-by-step guide for the agent to add one
  signed endpoint to the user's project and take it live.

## 0.2.1 — 2026-09-28

- Publishing: an existing remote MCP server can be published with `mcp_url` + `mcp_tools`
  (one tool = one operation, billed per successful call).

## 0.2.0 — 2026-09-28

- Renamed apps to capabilities throughout (Qumge is the capability layer for agents).
- Tool names are now `search_caps` / `get_cap` / `call_cap` / `publish_cap` / `test_cap` /
  `submit_cap` / `cap_status` / `list_caps`; the old names still dispatch.
- Publishing now says to write the integration (`GET /qumge/ping`, signature check,
  usage reporting) into the project and deploy it before `test_cap`.
- Added `get_earnings` and `request_payout`; only capability income is withdrawable.
- HTTP paths moved to `/v1/caps/...` (`/v1/apps/...` still works).

## 0.1.0 — 2026-09-27

- First release: apps (search, price book, call, balance), skills (search, install),
  models, publishing an app, device login, and an HTTP fallback for agents without MCP.
