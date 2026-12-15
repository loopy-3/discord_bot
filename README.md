# Kita

Kita is a Python Discord bot for game playtesting. It collects bug reports with screenshots, organizes them with forum tags, and shares build and playtest announcements.

## Commands

| Command | What it does |
| --- | --- |
| `/bug` | Opens a bug report form. Reports go to a Discord forum and can include up to five screenshots. |
| `/bug-status` | Updates the status tag from inside a bug report thread. Requires the configured role. |
| `/build` | Posts build information from `build.json` to the build channel. Requires the configured role. |
| `/playtest` | Posts the playtest schedule from `playtest.json` and creates a feedback thread. Requires the configured role. |
| `/ping`, `/hello` | Check whether Kita responds or get a quick greeting. |
| `/hutao` | Fetches a meme from an external API. |

## Run locally

The published `bot.py` is the original implementation with the Discord token and channel and role IDs redacted. It will not run as-is. Keep your configured copy in a **separate folder outside the Git repository**.

1. Install Python 3.11 or newer. In your Python environment, install the dependencies:

   ```bash
   python -m pip install "discord.py>=2.7,<3" requests tzdata
   ```

   The [file upload form](https://discordpy.readthedocs.io/en/stable/interactions/api.html#discord.ui.FileUpload) requires discord.py 2.7 or newer. `tzdata` provides timezone data on systems such as Windows.

2. In Discord Developer Portal, enable **Message Content Intent** because this version of the code requests it. Install the bot in your test server with the `bot` and `applications.commands` scopes. Give it access to the relevant channels and permissions to post, attach files, create threads and manage bug threads.
3. In your private copy of `bot.py`, replace `REDACTED_DISCORD_TOKEN` with your bot token. Enable **Developer Mode** in Discord to copy IDs. Replace the `0` placeholders used by `get_channel(0)`, `has_role(0)`, and the forum ID check `parent_thread.id != 0`. Use the same forum ID for the bug form and the forum ID check. The build, playtest, and feedback destinations are text channels.
4. In the bug forum, create these tags with the exact names: **New**, **In Progress**, **Ready to Retest**, **Verified**, **Closed**, and **Reopen**.
5. Open a terminal in the folder containing your private copy and run `python bot.py`. In your test server, try `/ping` first, then submit a sample `/bug` and use `/bug-status` in the resulting thread.

## Local data (not committed)

If you use the announcement commands, put these files next to your private copy of `bot.py`. The examples below are fictional.

**`build.json`**

```json
{"Build": "0.1.0", "Notes": "Test build"}
```

**`playtest.json`**

```json
{"**Date**": "2027-01-15 19:30", "**Notes**": "Test the first encounter"}
```

Enter dates as `YYYY-MM-DD HH:MM` in Mexico City time. Discord displays the timestamp in each reader's local time.
