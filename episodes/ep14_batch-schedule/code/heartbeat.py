"""Episode 14, part 2: a scheduled job.

Every minute Modal runs tick(), which adds one line with the time to a file in a Volume.
A schedule only runs after you deploy:

  modal deploy heartbeat.py     starts the schedule (it keeps running until you stop it)
  modal run heartbeat.py        prints the lines written so far
  python cleanup_ep14.py        stops the app and deletes the Volume

Schedules cannot be paused. To stop one, remove the schedule and deploy again, or stop the app.
"""
from datetime import datetime, timezone

import modal

app = modal.App("ep14-heartbeat")
log = modal.Volume.from_name("ep14-log", create_if_missing=True)

# "* * * * *" is cron for every minute. It is for a short test: pick a slower schedule
# for real work, for example modal.Cron("0 6 * * *") for 6 am UTC every day.
SCHEDULE = modal.Cron("* * * * *")


@app.function(schedule=SCHEDULE, volumes={"/log": log})
def tick():
    line = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with open("/log/heartbeat.txt", "a") as f:
        f.write(line + "\n")
    log.commit()
    print("wrote", line)


@app.function(volumes={"/log": log})
def show() -> str:
    log.reload()
    try:
        return open("/log/heartbeat.txt").read()
    except FileNotFoundError:
        return "(no lines yet)"


@app.local_entrypoint()
def main():
    print(show.remote())
