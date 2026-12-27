# Episode 5: Build a Web API with Web Endpoints

Code for **Modal Tutorial #5: Build a Web API with Web Endpoints**.

Use the same virtual environment as before (activate it, `modal` installed, `modal setup` done). Run these from the `code/` folder. Every request to an endpoint is billed compute. Check Modal's pricing page and your usage page.

**The endpoints use a proxy token.** Modal checks a key and a secret before a request reaches your code, and a call without them gets `401`. Create a token once, and set it in each terminal where you call an endpoint (the secret is shown only once: keep it out of files, chats and screenshots):

```
modal workspace proxy-tokens create --name ep05-test
export PROXY_KEY=wk-...
export PROXY_SECRET=ws-...
```

Then add `-H "Modal-Key: $PROXY_KEY" -H "Modal-Secret: $PROXY_SECRET"` to each `curl`. `ex2_client.py` reads the two variables. Do not share the URL or the token. `modal serve` stops when you press Ctrl-C, but **a deployed app keeps running until you stop it.**

| File | Try it |
|---|---|
| `code/hello_api.py` | `modal serve hello_api.py`, then in a second terminal `curl "<url>?name=Michael" -H "Modal-Key: $PROXY_KEY" -H "Modal-Secret: $PROXY_SECRET"` |
| `code/greeting_api.py` | `modal serve greeting_api.py`, then call it with `curl -X POST` with the token headers (see the file's docstring). Deploy with `modal deploy greeting_api.py` |
| `code/ex1_text_stats.py` | `modal serve ex1_text_stats.py` |
| `code/ex2_client.py` | `python ex2_client.py "<url>" "some text"` (needs `pip install requests` and the two token variables) |
| `code/cleanup_apps.py` | `python cleanup_apps.py` (run last; runs the three stop commands below) |

Put the URL in double quotes when it contains `?`.

**Cleanup, the last step.** When you have finished the whole episode, stop anything you deployed. Run these three commands yourself, one at a time, or run `python cleanup_apps.py`, which does the same thing in order:

```
modal app stop ep05-greeting-api
modal app stop ep05-hello-api
modal app stop ep05-text-stats
```

Modal asks you to confirm each one. A name that was never deployed will give an error, which you can ignore.

Stopping apps does not delete your proxy token. Keep it for later episodes, or delete it with `modal workspace proxy-tokens delete <id>`.

Never commit your Modal token, a proxy token secret, a `.env` file, or screenshots of `modal token info`. Do not post your endpoint URLs.
