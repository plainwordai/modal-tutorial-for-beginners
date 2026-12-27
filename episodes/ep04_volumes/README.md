# Episode 4: Volumes and Persistent Storage

Code for **Modal Tutorial #4: Volumes and Persistent Storage**.

Use the same virtual environment as before (activate it, `modal` installed, `modal setup` done). Run these from the `code/` folder. These runs are billed compute, and a Volume that holds data may add storage charges. Check Modal's pricing page and your usage page.

**Volumes stay in your account until you delete them.** When you have finished the whole episode, delete them. Either run these three commands yourself, one at a time:

```
modal volume delete ep04-notes
modal volume delete ep04-cache
modal volume delete ep04-shared
```

or run the script, which does exactly the same thing in order (plain Python, on your own computer):

```
python cleanup_volumes.py
```

Modal asks you to confirm each delete. Deleting a Volume removes its data. The script passes `--allow-missing`, which should skip a Volume that does not exist (not tested by the author).

| File | Run |
|---|---|
| `code/ephemeral_files.py` | `modal run ephemeral_files.py` (run it twice) |
| `code/volume_notes.py` | `modal run volume_notes.py` (run it three times) |
| `code/ex1_cache_download.py` | `modal run ex1_cache_download.py` (run it twice) |
| `code/ex2_reload.py` | `modal run ex2_reload.py` |
| `code/cleanup_volumes.py` | `python cleanup_volumes.py` (run last; runs the three delete commands above) |

Look at a Volume from the terminal:

```
modal volume list
modal volume ls ep04-notes
modal volume get ep04-notes runs.txt
```

Never commit your Modal token, a `.env` file, or screenshots of `modal token info`.
