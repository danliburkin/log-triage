# Root Cause Triage

**Input:** `examples/sample_input.log` — error description: *"EOD risk batch fails, half the accounts time out"* · mode: **+ Context** (risk-engine = Java/Spring service, HikariCP pool of 20 against a Postgres `risk_positions` table, triggered nightly by eod-scheduler)

---

## 1. What failed
The nightly End-of-Day exposure batch (`EOD-20260602`) aborted because the service ran out of database connections — 1,342 of 4,821 accounts failed with connection timeouts.

## 2. Why it happened
The connection pool was exhausted, not the database itself.

- HikariCP is capped at 20 connections (`active=20/20` at 14:22:00).
- Once full, new threads wait up to 30s and then throw `SQLTransientConnectionException: Connection is not available, request timed out after 30000ms`.
- The real trigger is a **slow query**: `SELECT * FROM risk_positions WHERE account_id = ?` took **28,114 ms**. Each worker holds its connection for ~28s, so 20 connections are tied up almost permanently while thousands of accounts queue behind them.
- The `Thread starvation or clock leap detected (housekeeper delta=15s302ms)` warning confirms the pool's own maintenance thread couldn't get CPU time — classic symptom of pool/thread saturation, not a clock problem.

In plain terms: the query per account is far too slow, so 20 connections can't keep up with 4,821 accounts, and everything jams.

## 3. Where
- **Service:** `risk-engine`, HikariCP pool `HikariPool-1`
- **Code path:** `EodWorker.run(EodWorker.java:61)` → `ExposureService.recalc(:154)` → `ExposureDao.loadPositions(ExposureDao.java:88)` (where the connection is acquired)
- **Database:** the `risk_positions` table — the 28s query is the bottleneck

## 4. What to check next
1. **Confirm the slow query.** Run `EXPLAIN ANALYZE` on `SELECT * FROM risk_positions WHERE account_id = ?`. A 28s lookup on a single `account_id` almost certainly means a **missing or unused index** on `risk_positions.account_id` (sequential scan).
2. **Add the index** (e.g. `CREATE INDEX CONCURRENTLY idx_risk_positions_account ON risk_positions(account_id);`) and stop selecting `*` — fetch only the columns `loadPositions` actually needs.
3. **Check pool sizing vs. workers.** If `pool-2` spawns more worker threads than the 20-connection pool, threads will always starve. Align the worker thread count with `maximumPoolSize`, or raise the pool only after the query is fixed.
4. **Re-run a small batch** (e.g. 50 accounts) and watch `active=N/20` and query timings before scheduling the full EOD again.

> The logs are conclusive on *what* jammed (pool exhaustion driven by a 28s query). To prove the index hypothesis, the `EXPLAIN ANALYZE` plan in step 1 is the one missing piece.
