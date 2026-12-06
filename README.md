# Rust.d Live

**Rust.d Live** (`rust.d_live.py`) is a lightweight Python 3 server status collector and live Discord embed updater for `RustDedicated` servers. It queries live telemetry via Steam **A2S_INFO** and **WebRCON**, maintains an atomic JSON cache, and updates an active Discord server/channel Webhook.

It was designed specifically for [Feroxi Forge](https://rust.penthux.net)

*Note: [Rust](https://rust.facepunch.com/) is a hardcore multiplayer survival game by [Facepunch Studios](https://facepunch.com/). **NOT** to be confused with the Rust programming language.*

## Contents

- [Features](#features)
- [Rust.D Live Screenshot](#rustd-live-screenshot)
- [Requirements](#requirements)
- [Directory Layout](#directory-layout)
- [Installation](#installation)
- [Configure dotenv file](#configure-dotenv-file)
- [Running & Automation](#running--automation)
- [JSON Output & Troubleshooting](#json-output--troubleshooting)
- [License](#license)

## Features

- Combines **dual-source telemetry** public Steam `A2S_INFO` stats (players, map, ping, VAC status) with authenticated `WebRCON` data (online/offline status, ping time, uptime, online player/max count, world map size, world seed, server FPS, entity count, RAM usage).
- Writes an **atomic JSON cache** `rust_status_live.json` safely using temporary file replacement (`os.replace`) to prevent read conflicts. This JSON cache can also be used to populate a webpage with live RustDedicated server statistics. A fully functioning and working example of webpage integration can be seen on the [Feroxi Forge](https://rust.penthux.net/index.php?p=servers) website.
- **In-place Discord update** creates (on first run) a single persistent Discord message embed and updates it, rather than spamming channel notifications. It automagically posts a new embed if an existing one is deleted.
- A **centralized dotenv config** manages all credentials and settings inside `.rustserver.env`.
- Uses **standardised status exit codes** which returns `0` for `ONLINE` and `1` for `OFFLINE` to integrate smoothly with shell scripts and cron.

## Files

`rust.d_live.py`
: Queries the Rust server and writes the JSON status cache file.

`.rustserver.env`
: Template for the RCON password. Keep the real copy private.

`rust_status_live.json`
: Automatically created and maintained/updated by the running `rust.d_live.py` script process. The `rust_status_live.json` file will only appear on your system after the `rust.d_live.py` script is initially executed, and is not included in this repository.

`rust.d_live_discord_embed.jpg`
: Screenshot of a live, active, and working Discord channel embed, configured with a Discord Webhook, and populated by `rust.d_live.py` running via a scheduled cron job on the [Feroxi Forge](https://penthux.net) web server. This is just a visual example of working `rust.d_live.py` results, and serves no other practical purpose.

`README.md`
: This file.

`LICENSE`
: The [MIT License](LICENSE) file.

## Rust.D Live Screenshot

![Rust.D Live Screenshot](img/rust.d_live_discord_embed.jpg)

## Requirements

- **OS:** Linux (tested on Slackware, Debian, and Ubuntu)
- **Python:** 3.8+ with `python-a2s`, `websocket-client`, and `python-dotenv`
- **Server requirements:** `RustDedicated` with query port reachable and WebRCON enabled (`+rcon.web 1`)
- **Optional:** Discord Webhook URL for live status notifications. For this purpose, `rust.d_live.py` can be run on a periodic schedule via a cron job. 

**USER NOTE:**
- Throughout this README there will be references to `~/` which is the tilde path for the user's home directory. The old-school convention of expressing an explicit PATH to the home directory is `/home/username/` and the more modern method is a simpler `/home/user/`. They are all the same thing so treat them as such in this document.

## Directory Layout

Because the dotenv file contains secrets that must never be shared publicly, configuration and cache files are stored within the `~/.config/rust.d_live/` directory.

Suggested directory structure:

```text
~/.config/rust.d_live/
├── server_env/
│   └── .rustserver.env          # User configuration and secrets 
└── rustserver_json/
    └── rust_status_live.json    # Auto-generated live JSON cache
```
NOTE:
- The dotenv file and PATH must be created initially by the user. 
- The JSON cache file is created and maintained/updated automatically whenever `rust.d_live.py` is executed. 

## Installation

1. **Clone and install dependencies:**
   ```bash
   git clone https://github.com/FeroxiForge/rust.d_live.git
   cd rust.d_live
   python3 -m pip install --user python-a2s websocket-client python-dotenv
   ```
2. **Installing the rust.d_live.py script and dotenv file:**
   ```bash
   mkdir -p ~/bin ~/.config/rust.d_live/server_env
   install -m 750 rust.d_live.py ~/bin/rust.d_live.py
   install -m 640 .config/rust.d_live/server_env/.rustserver.env ~/.config/rust.d_live/server_env/.rustserver.env
   ```
   
**NOTE:**
Run `mkdir` and `install` while logged in as the same user account that will execute the script via `cron`. Do **NOT** install with `sudo` or as `root` user! Otherwise file ownership and `640`/`750` permissions will block you and the cron job from reading `.rustserver.env` or executing `rust.d_live.py`.

## Configure dotenv file

**IMPORTANT!**
Secure your `.rustserver.env` dotenv file to protect RustDedicated server RCON passwd and Discord Webhook URL secrets:
```bash
chmod 640 ~/.config/rust.d_live/server_env/.rustserver.env
```

| Variable | Default / Example | Description |
| :--- | :--- | :--- |
| `SERVER_HOST` | `127.0.0.1` | Server IPv4 address or hostname |
| `GAME_PORT` / `QUERY_PORT` / `RCON_PORT` | `28015` / `28016` / `28017` | Respective game, A2S query, and WebRCON ports |
| `RCON_PASSWORD` | `your_rcon_passwd` | WebRCON secret (`+rcon.password`) |
| `DISCORD_WEBHOOK_URL` | `https://discord.com` | Discord channel Webhook URL (leave blank to disable) |
| `EMBED_*` | *Customizable* | Embed title, destination URL, thumbnail, banner image, and footer options |

**HOW-TO: create a Discord Webhook:**
1. Right-click the Discord channel you want to display Rust.d Live stats in and select **Edit Channel** from the menu. e.g. `#rust-server` 
2. Navigate to **Integrations -> Webhooks**. 
3. Create a new Webhook, give it a name and assign an (optional) icon. 
4. Click the **Copy Webhook URL** button.
5. Paste it into `DISCORD_WEBHOOK_URL` in the `.rustserver.env` dotenv file.
6. Save the `.rustserver.env` dotenv file.

**EXAMPLE:**
```BASH
# Discord Webhook key-value pair
DISCORD_WEBHOOK_URL="PASTE_WHAT_WAS_COPIED_FROM_DISCORD_WEBHOOK_HERE"
```

## Running & Automation

Run the script manually to verify your configuration:

```bash
# Execute directly (requires chmod 750 permissions)
cd bin
./rust.d_live.py

# Or invoke via the Python 3 interpreter (works with chmod 644 or 750 permissions)
cd bin
/usr/bin/python3 rust.d_live.py
```

### Automating with `cron`

Open your crontab (`crontab -e`) and add a schedule entry (for example, running every minute):

```cron
# Execute directly
* * * * * /home/user/bin/rust.d_live.py >/dev/null 2>&1

# Or invoke via Python 3
* * * * * /usr/bin/python3 /home/user/bin/rust.d_live.py >/dev/null 2>&1
```

**NOTE:** 
Prefix the command with `TZ=Region/Locality` if you want to override the host server's time zone used in the Discord embed footer.
- For instance, if your local time zone differs from that of your `RustDedicated` server (e.g., your server is hosted in `America/New_York` while your physical location is `Europe/Paris`), you may want timestamps to reflect your local time zone rather than the server's.

**Example (1):** to run every 5 minutes, with America/Chicago as your US Central Standard Time locality:
```cron
*/5 * * * * TZ=America/Chicago /home/user/bin/rust.d_live.py >/dev/null 2>&1
```

**Example (2):** to run every minute, with Europe/Amsterdam as your Central European Standard Time locality:
```cron
* * * * * TZ=Europe/Amsterdam /home/user/bin/rust.d_live.py >/dev/null 2>&1
```

**Example (3):** to run at 15 minutes past every hour, with Tokyo as your Japan Standard Time locality:
```cron
15 */1 * * * TZ=Asia/Tokyo /home/user/bin/rust.d_live.py >/dev/null 2>&1
```

**Practical Time Zone Tip:** You can determine time zones on Linux using the `ls /usr/share/zoneinfo/` command: 
```bash
user@linux:~$ ls /usr/share/zoneinfo/
Africa      Arctic    Australia  Factory  Pacific      leap-seconds.list  posixrules  zone1970.tab
America     Asia      Etc        GMT      UTC          leapseconds        tzdata.zi   zonenow.tab
Antarctica  Atlantic  Europe     Indian   iso3166.tab  localtime          zone.tab
```

**Convenient Crontab Tip:** You can use the [Crontab Guru by Cronitor](https://crontab.guru/) website to easily generate and verify cron expressions. [Crontab Guru Examples](https://crontab.guru/examples.html) is a very handy resource to have bookmarked for those who aren't *au fait* with configuring cron schedules.

## JSON Output & Troubleshooting

The script outputs structured telemetry to `~/.config/rust.d_live/rustserver_json/rust_status_live.json`, containing live RustDedicated server metrics such as `rcon_max_players`, `server_fps`, `uptime_seconds`, etc. 

For as long as the `rust.d_live.py` process is running, and your RustDedicated server is active and accessible, and you have configured a Discord channel Webhook, queries will return an `✅ ONLINE` status in your configured Discord channel embed message along with all your current server metrics. 

**Troubleshooting steps**:
- Check for **missing dependencies** by re-running `pip install --user` under the same user that's executing the script and/or cron.
- For **null WebRCON fields** ensure `+rcon.web 1` is active and `RCON_PORT` is open on your firewall.
- If you experience **A2S timeouts**, verify `QUERY_PORT` matches `+server.queryport` (UDP).

**OUTPUT NOTES:**
- If queries cannot retrieve any specific data value, a `N/A` object is displayed. 
- If queries fail, an `error` object is appended and the status flags as `❌ OFFLINE`.

## License

Rust.d Live is released under the [MIT License](LICENSE).

Copyright © 2026 Penthux.NET (rust.penthux.net)

\# F3F0    
\#EOF<*>    
\# 14N4<3:\*

