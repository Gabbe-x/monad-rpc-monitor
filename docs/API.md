# JSON feed and metrics reference

## `GET /api/v1/status.json`

```jsonc
{
  "generated_at": 1788803079.9,      // time the feed was rendered, in Unix seconds
  "last_probe_at": 1788803079.2,     // last completed health check, null at startup
  "stale_after_s": 90,               // freshness deadline relative to last_probe_at
  "version": "0.2.0",
  "interval_s": 30,
  "window_h": 24,
  "thresholds": { "lag_blocks": 20, "slow_ms": 1500, "consistency_depth": 30 },
  "networks": {
    "mainnet": {
      "network": "mainnet", "chain_id": 143, "display": "Monad Mainnet", "explorer": "https://monadvision.com",
      "ts": 1788803079.1,
      "best_block": 102816187,          // highest head seen this cycle
      "endpoints_total": 10, "endpoints_healthy": 6,
      "consistency_block": 102816157,   // block compared across endpoints
      "consistency_status": "agreed",   // agreed | mismatch | insufficient | no_majority | not_checked
      "hash_responses": 6,              // valid hashes at the requested height
      "hash_sources": 4,                // distinct sources returning those hashes
      "canonical_hash": "0x…",          // majority hash at that block
      "mismatching": []                 // endpoint names that returned a different hash
    }
  },
  "endpoints": [
    {
      "endpoint": "monad-foundation", "network": "mainnet", "provider": "Monad Foundation",
      "url": "https://rpc.monad.xyz",
      "ts": 1788803079.0,
      "status": "healthy",              // healthy | slow | lagging | rate_limited | degraded | wrong_chain | down
      "latency_ms": 23.6,               // eth_blockNumber round trip
      "block": 102816187, "lag": 0,
      "chain_id": 143, "client": "Monad/0.16.1",
      "error": null,                    // human readable failure detail
      "consistency": "ok",              // ok | mismatch | inconclusive | unavailable | null
      "consistency_block": 102816157, "consistency_hash": "0x…",
      "uptime_pct": 100.0, "p50_ms": 24.1, "p95_ms": 61.0, "avg_lag": 0.1, "samples": 2880,
      "methods": {                      // null until the first method probe ran
        "eth_getLogs": { "supported": true, "latency_ms": 41.2, "error": null },
        "trace_block": { "supported": false, "latency_ms": null, "error": "Method not found" },
        "debug_traceBlockByNumber": { "supported": null, "latency_ms": null, "error": "rate_limited: HTTP 429" }
      },
      "methods_ts": 1788802800.0,
      "timeline": [                     // 48 buckets across the window, oldest first
        { "t": 1788716679.0, "status": "healthy", "latency_ms": 25.0, "n": 60 }
      ]
    }
  ],
  "incidents": [
    { "endpoint": "blockpi", "network": "mainnet", "started": 1788790000.0, "ended": null,
      "status": "down", "detail": "http_error: HTTP 503" }
  ],
  "method_probes": [ { "key": "eth_getLogs", "description": "logs (6 blocks)" } ]
}
```

Check freshness using `last_probe_at` and `stale_after_s`. The live server uses the largest of 90 seconds, three intervals and four request timeouts. Its `/healthz` returns 503 when the snapshot is missing or stale, even if the API can still render it. `/metrics` reports the last check time or 0 at startup.

Static exports set `static_export: true`, use a 1,800-second deadline, and mark bundled public URLs with `browser_probe: true`. The export includes only the HTML, JSON feed and metrics. The live server also exposes the compact endpoint list and health check.

`canonical_hash` is null unless at least two sources agree and those votes form a strict majority of responding sources. Endpoints with the same provider label share one vote. If they disagree, the source abstains but remains in the denominator. Without a provider label the URL identifies the source. A tied vote has no `mismatching` endpoints.

`p50_ms` is the median, averaging the middle two latencies for an even sample count. `p95_ms` uses the nearest-rank method.

`supported` in `methods` is `true` for successful non-null results, `false` for unsupported methods or denied access, and `null` for inconclusive results such as timeouts, rate limits and ambiguous RPC errors.

Probe keys with a suffix (`eth_getBlockByNumber:finalized`) are the same method called with a specific argument, here the `finalized` block tag.

## `GET /api/v1/endpoints`

The compact feed includes `generated_at`, `last_probe_at`, `stale_after_s` and an `endpoints` array with the fields `endpoint, network, provider, url, status, latency_ms, block, lag, uptime_pct, consistency`.

## `GET /metrics`

| Metric | Labels | Meaning |
| --- | --- | --- |
| `monad_rpc_up` | network, endpoint, provider | 1 if `eth_blockNumber` answered on the last probe |
| `monad_rpc_status` | + status | 1 for the current status label, 0 for the others |
| `monad_rpc_latency_ms` | | last `eth_blockNumber` latency |
| `monad_rpc_block_number` | | head reported by the endpoint |
| `monad_rpc_lag_blocks` | | blocks behind the network's best head |
| `monad_rpc_uptime_ratio` | | share of good probes in the window (0..1) |
| `monad_rpc_latency_p95_ms` | | p95 latency in the window |
| `monad_rpc_consistent` | | 1 if the endpoint agrees with the majority hash, 0 on mismatch; absent if not checked |
| `monad_rpc_method_supported` | + method | 1 / 0 per probed method; absent when unknown |
| `monad_network_best_block` | network | best head observed |
| `monad_network_healthy_endpoints` | network | endpoints currently `healthy` |
| `monad_network_endpoints` | network | endpoints configured |
| `monad_rpc_monitor_last_run_timestamp` | | unix time of the last completed cycle |
