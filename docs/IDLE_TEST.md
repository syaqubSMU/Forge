# Idle-reconnect test (after Render redeploys the fix)
Purpose: prove that `GET /api/admin/environment` works on the FIRST try after the database has been idle, which failed on the first deploy ("500", Render log: `psycopg.OperationalError: the connection is lost`). You type the admin token yourself; nothing here contains a secret. Do this only after Render shows the fix as deployed. About 12 minutes.
**A. Confirm the fix is live.** Render dashboard, your service, Events or Deploys: the latest deploy is status Live and its commit is `6662320` or a later commit on `latest/main-2026-11-29`. FAIL: an older commit or "Build failed": stop, tell the project manager.
**B. Set up PowerShell** (replace the address; the token is typed hidden):
`$base = "https://forge-signal.onrender.com"; $sec = Read-Host "Admin token" -AsSecureString; $hdr = @{ "X-Admin-Token" = [System.Net.NetworkCredential]::new("", $sec).Password }`
Define the check once (it prints PASS or FAIL, the status code and the seconds):
`function Check-Env { $sw = [Diagnostics.Stopwatch]::StartNew(); try { $r = Invoke-RestMethod "$base/api/admin/environment" -Headers $hdr -TimeoutSec 90; "PASS 200 in {0:N1} s: database={1} schema_version={2}" -f $sw.Elapsed.TotalSeconds, $r.database, $r.schema_version } catch { "FAIL after {0:N1} s: status {1}: {2}" -f $sw.Elapsed.TotalSeconds, $_.Exception.Response.StatusCode.value__, $_.Exception.Message } }`
**C. Baseline.** `Check-Env` PASS: `PASS 200 ... database=postgres schema_version=3`. FAIL here is not the idle problem: 401 = token mistyped; 503 = the admin API is disabled (token under 32 characters or not set); 500 = the fix is not live or something else is wrong: stop and send the Render log.
**D. Leave it idle for 8 minutes.** Make NO requests to the service in that time: no pages, no admin calls, no runs (Render's own health check keeps running and does not touch the database; that is exactly the situation that broke it). Neon suspends an idle database after about 5 minutes on the free plan (not verified). Do not wait longer than about 12 minutes: a free Render service sleeps after about 15 minutes idle, and a restarted service opens a fresh connection, which would not test the fix.
**E. The test.** `Check-Env` as the FIRST call after the wait. Then `Check-Env` again at once.
**PASS:** the first call prints `PASS 200` with `database=postgres schema_version=3`, in a few seconds (a slower first call, up to about 10 seconds, is the database waking and is normal); the second call prints `PASS 200` in about a second or less; and the Render log shows no `connection is lost` traceback after the test started.
**FAIL, and what each looks like:**
- `FAIL ... status 500` on the first call, then PASS on the second: the old behaviour only partly changed; send the Render log lines around the time of the call.
- `FAIL ... status 500` on both: the fix is not deployed or another error; send the log.
- `FAIL ... status 503` with a message about the admin API: token too short or missing, not the idle problem.
- `FAIL after 90 s` (timeout): the database or the service took too long to wake. Wait a minute, run `Check-Env` once more; if it passes, report the long first call (a wake-up delay, not a bug); if it fails again, send the log.
- `FAIL ... status 401`: wrong token.
Do not retry more than twice. Before pasting any Render log, read it and remove any line that contains a password, a full database address or a key; the connection-lost lines themselves are safe.
**F. Report back** (to the project manager): the commit shown in step A, the two result lines from step E, the seconds of each, and PASS or FAIL.
If you pass, repeat step E once more tomorrow morning after a night idle (the service itself may have slept, so the first call may take about a minute: that is the cold start, expected on the free plan).
