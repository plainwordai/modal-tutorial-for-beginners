# Episode 14: Batch Jobs and Scheduled Jobs

Code for **Modal Tutorial #14: Batch Jobs and Scheduled Jobs**.

Use the same virtual environment as before. Run from the `code/` folder. Both parts run on a CPU, no GPU.

**A scheduled job keeps running until you stop it, and it is billed while it runs.** Each run is a short CPU function, but a schedule never pauses. Check Modal's pricing page and your usage page, and run the cleanup at the end.

| File | Try it |
|---|---|
| `code/batch_check.py` | `modal run batch_check.py` checks 24 saved answers in parallel |
| `code/batch_check.py` | `modal run batch_check.py --bad-row` adds one broken row, to see how errors are handled |
| `code/heartbeat.py` | `modal deploy heartbeat.py` starts a job that runs every minute |
| `code/heartbeat.py` | `modal run heartbeat.py` prints the lines it wrote so far |
| `code/cleanup_ep14.py` | `python cleanup_ep14.py` (run last) |

## Part 1: one function, many inputs

`data/answers.jsonl` holds the 24 answers from the Episode 12 evaluation (6 questions x 4 versions). `batch_check.py` checks the shape of each answer with the same rule as Episode 12 (one line, 20 words or fewer, finished). `check_shape.map(rows)` gives every row to Modal as its own input, so many run at the same time. The results come back in the same order as the inputs.

With `return_exceptions=True`, a bad input shows up as an exception in the results and the other inputs still finish. Without it, the first exception stops the loop and raises.

It should give the same counts as the Episode 12 table: good shape 0/6 for `base`, 6/6 for the other three versions.

## Part 2: a schedule

`heartbeat.py` has a function with `schedule=modal.Cron("* * * * *")`: every minute it adds one line with the time to a file in the Volume `ep14-log`. A schedule only starts when you **deploy**:

```
modal deploy heartbeat.py
```

Wait a few minutes, then read the file:

```
modal run heartbeat.py
```

`modal.Cron` takes a cron string and an optional `timezone` (for example `modal.Cron("0 6 * * *", timezone="America/New_York")` is 6 am New York time every day). `modal.Period` repeats at a fixed interval, but redeploying resets its timer, so Modal recommends `Cron` for a regular schedule. Schedules cannot be paused. To stop one, remove the schedule and deploy again, or stop the app. You can also start a run by hand from the app's page in the Modal dashboard.

## Exercise

Change the schedule to every 5 minutes (`modal.Cron("*/5 * * * *")`), deploy again, and check the file after 15 minutes. How many lines do you expect?

## Cleanup, the last step

```
python cleanup_ep14.py
```

It runs `modal app stop ep14-heartbeat` and deletes the Volume `ep14-log`. Do not run `modal volume list` and paste it in a shared workspace: it shows everyone's Volumes.

Never commit your Modal token, a `.env` file, or screenshots of `modal token info`.
