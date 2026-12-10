# Rust.d Live

Rust.d Live (`rust.d_live.py`) is a lightweight Python 3 server status collector and live Discord embed updater for `RustDedicated` servers. It queries live telemetry via Steam A2S_INFO and WebRCON, maintains an atomic JSON cache, and updates an active Discord server/channel Webhook.

Designed specifically for [Feroxi Forge](https://rust.penthux.net), it proved so reliable that it's now shared with the wider Rust server owners and Linux community.

*Note: [Rust](https://rust.facepunch.com/) is a hardcore multiplayer survival game by [Facepunch Studios](https://facepunch.com/). **NOT** to be confused with the Rust programming language.*

## Contents

- [Features](#features)
- [Files](#files)
- [Rust.D Live Screenshot](#rustd-live-screenshot)
- [Requirements](#requirements)
- [Directory Layout](#directory-layout)
- [Installation](#installation)
- [Configure dotenv file](#configure-dotenv-file)
- [Running & Automation](#running--automation)
- [JSON Output](#json-output)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## Features

- `rust.d_live.py` uses Python's built-in urllib.request module to send raw HTTP POST/PATCH JSON requests directly to a Discord Webhook URL, authenticating with a key-value pair. There's no bot framework, no async event loop, and no persistent Discord connection. 
- Runs efficiently, consistently and predictably as a scheduled cron job with virtually zero overhead or resources.
- Combines dual-source telemetry public Steam `A2S_INFO` stats (players, map, ping, VAC status) with authenticated `WebRCON` data (online/offline status, ping time, uptime, online player/max count, world map size, world seed, server FPS, entity count, RAM usage).
- Writes an *atomic JSON cache* `rust_status_live.json` file safely using temporary file replacement (`os.replace`) to prevent read conflicts. This JSON cache can also be used to populate a webpage with live RustDedicated server statistics. A fully functioning and working example of webpage integration can be seen on [Feroxi Forge](https://rust.penthux.net/index.php?p=servers) website.
- In-place Discord update creates (on first run) a single persistent Discord message embed and updates it, rather than spamming channel notifications. It automagically posts a new embed if an existing one is deleted.
- A centralised dotenv config manages all credentials, secrets and settings inside `.rustserver.env`.
- Uses standardised exit status codes, returning `0` for `ONLINE` and `1` for `OFFLINE` to integrate smoothly with shell scripts and cron.

### Customisation Options

- `Rust.d Live` offers extensive customisation options via the `rust.d_live.py` script code and `.rustserver.env` dotenv file.
- [Rust](https://facepunch.com) server owners have full control over aesthetics, output content, update intervals and webhook embeds.
- You're welcome to fork it, modify it, make it your own and adapt it to fit your setup.
- Released under the [MIT License](LICENSE), so do whatever you like with it as long as the original copyright notice is kept intact.

## Files

`rust.d_live.py`
: Queries the Rust server and writes the JSON status cache file.

`.rustserver.env`
: Template for the RCON password. Keep the real copy private.

`rust_status_live.json`
: Automatically created and maintained/updated by the running `rust.d_live.py` script process. The `rust_status_live.json` file will only appear on your system after the `rust.d_live.py` script is initially executed, and is not included in this repository.

`ff_rust.d_alive.png`
: Rust.d Live Alive icon. Brushed metal CLI prompt with neon green ECG pulse. Created in [GIMP](https://www.gimp.org/) for a Discord Webhook icon.     
`ff_rust.d_pulse.png`
: Rust.d Live Pulse icon. Brushed metal CLI prompt with neon red ECG pulse. Created in [GIMP](https://www.gimp.org/) for a Discord Webhook icon.     
`ff_rust.d_spirit.png`
: Rust.d Live Spirit icon. Brushed metal CLI prompt with neon cyan ECG pulse. Created in [GIMP](https://www.gimp.org/) for a Discord Webhook icon.     

`rust.d_live_discord_embed.jpg`
: Screenshot of a live, active, and working Discord channel embed, configured with a Discord Webhook, and populated by `rust.d_live.py` running via a scheduled cron job on the [Feroxi Forge](https://rust.penthux.net) web server. This is just a visual example of working `rust.d_live.py` results, and serves no other practical purpose.

`README.md`
: This file.

`LICENSE`
: [MIT License](LICENSE).

## Rust.D Live Screenshot

![Rust.D Live Screenshot](img/rust.d_live_discord_embed.jpg)

This screenshot was taken directly from [Feroxi Forge Discord server](https://discord.gg/K4QZTJr6Et) as an example of what Rust.D Live embed looks like in operation.

## Requirements

- **OS:** Linux (tested on Slackware, Debian, and Ubuntu)
- **Python:** 3.8+ with `python-a2s`, `websocket-client`, and `python-dotenv`
- **Server requirements:** `RustDedicated` with query port reachable and WebRCON enabled (`+rcon.web 1`)
- **Optional:** Discord Webhook URL for live status notifications. For the purpose of continuous current updates, `rust.d_live.py` can be run on a periodic schedule via a cron job. 

**USER NOTE:**
- Throughout this README document there will be references to `~/` which is the tilde path for the user's home directory. The old-school convention of expressing an explicit PATH to the home directory is `/home/username/` and the more modern method is a simpler `/home/user/`. They all mean the same thing, and treat them as such in this document.

## Directory Layout

**ADVISORY:**     
The dotenv file contains secrets that must never be disclosed publicly. Therefore, configuration and cache files should be stored within the user `~/.config` directory with the correct permissions. This is prudent, if not expected.

Suggested directory structure:

```text
~/
├── bin/
│   └── rust.d_live.py               # Executable Python 3 collector script
└── .config/
    └── rust.d_live/
        ├── server_env/
        │   └── .rustserver.env      # User configuration and secrets
        └── rustserver_json/
            └── rust_status_live.json # Auto-generated live JSON cache

```

**NOTE:**
- The dotenv file and PATH must be created initially by the user. 
- The JSON cache file is created and maintained/updated automatically whenever `rust.d_live.py` is executed. 

## Installation

1. **Clone and install dependencies:**
   ```bash
   git clone https://github.com/FeroxiForge/rust.d_live.git
   cd rust.d_live
   python3 -m pip install --user python-a2s websocket-client python-dotenv
   ```
2. **Create the required directories:** (you can safely skip `~/bin` if it already exists in your home directory)
   ```bash
   mkdir -p ~/bin ~/.config/rust.d_live/server_env
   ```
3. **Install the rust.d_live.py script and dotenv file:**
   ```bash
   install -m 750 rust.d_live.py ~/bin/rust.d_live.py
   install -m 640 .config/rust.d_live/server_env/.rustserver.env ~/.config/rust.d_live/server_env/.rustserver.env
   ```
   
**NOTE:**
Run `mkdir` and `install` while logged in as the same user account that will execute the script via `cron`. Do **NOT** install with `sudo` or as `root` user! Otherwise file ownership and `640`/`750` permissions will block you and any cron job from reading `.rustserver.env` or executing `rust.d_live.py`.

## Configure dotenv file

**IMPORTANT!**
If you didn't use the `install -m 640` command above to create the `.rustserver.env` dotenv file, secure it to protect your  RustDedicated server RCON passwd and Discord Webhook URL secrets:
```bash
chmod 640 ~/.config/rust.d_live/server_env/.rustserver.env
```

| Variable | Default / Example | Description |
| :--- | :--- | :--- |
| `SERVER_HOST` | `127.0.0.1` | Server IPv4 address or hostname |
| `GAME_PORT` / `QUERY_PORT` / `RCON_PORT` | `28015` / `28016` / `28017` | Respective game, A2S query, and WebRCON ports |
| `RCON_PASSWORD` | `your_rcon_passwd` | WebRCON secret (`+rcon.password`) |
| `DISCORD_WEBHOOK_URL` | `https://discord.com/api/webhooks/` | Discord channel Webhook URL (leave blank to disable) |
| `EMBED_*` | *Customisable* | Embed title, destination URL, thumbnail, banner image, and footer options |

**HOW-TO: create a Discord Webhook:**
1. Right-click the Discord channel you want to display Rust.d Live stats in and select **Edit Channel** from the menu. e.g. `#rust-server` 
2. Navigate to **Integrations -> Webhooks**. 
3. Create a new Webhook, give it a name and assign an (optional) icon. 
4. Click the **Copy Webhook URL** button. This will copy the Discord Webhook key-value pair to your clipboard.
5. Paste the Discord Webhook key-value pair into `DISCORD_WEBHOOK_URL` in the `.rustserver.env` dotenv file.
6. Save the `.rustserver.env` dotenv file.

**EXAMPLE:**
```BASH
# Discord Webhook key-value pair
DISCORD_WEBHOOK_URL="PASTE_THE_DISCORD_WEBHOOK_KEY-VALUE_PAIR_HERE"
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
- For instance, if your local time zone differs from that of your `RustDedicated` server (e.g. your server is hosted in `America/New_York` while your physical location is `Europe/Paris`), you may want timestamps to reflect your local time zone rather than the server's.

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

**Convenient Crontab Tip:** You can use the [Crontab Guru by Cronitor](https://crontab.guru/) to easily generate and verify cron expressions. [Crontab Guru Examples](https://crontab.guru/examples.html) is a very handy resource to have bookmarked for those who aren't *au fait* with configuring cron schedules.

## JSON Output

The script outputs structured telemetry to `~/.config/rust.d_live/rustserver_json/rust_status_live.json`, containing live RustDedicated server metrics such as `rcon_max_players`, `server_fps`, `uptime_seconds`, etc. 

**OUTPUT NOTES:**
- For as long as the `rust.d_live.py` process is running, and your RustDedicated server is active and accessible, and you have configured a Discord channel Webhook, queries will return an `✅ ONLINE` status in your configured Discord channel embed message along with the current server metrics. 
- If queries cannot retrieve any specific data value, a `N/A` object is displayed. 
- If queries fail, an `error` object is appended and the status flags as `❌ OFFLINE`.

## Troubleshooting

`Rust.d Live` works, and has been working, on Feroxi Forge live and test `RustDedicated` servers very well without any issues since it was first implemented. It's useful to bear in mind that many problems arise from network issues. That being said, if the `RustDedicated` server is stopped, or becomes inaccessible for reasons outside of your control, `rust.d_live.py` operations will continue to function normally, but will just not be updating any metrics stored in `rust_status_live.json` until it can communicate with the server once again.

Furthermore, when communication is interrupted to the `RustDedicated` server, the same applies to any Discord Webhooks that are in place. `Rust.d Live` only updates when new metrics have been stored. So if/when the `RustDedicated` server is inaccessible `rust.d_live.py` will just carry on running as usual, while the last updated Discord embed will remain in place in the designated output channel, and it'll resume updating once communications have been restored with the Rust server.

**Troubleshooting steps:**
- Check for **missing dependencies** by re-running `pip install --user` under the same user that's executing the script and/or cron.
- For **null WebRCON fields** ensure `+rcon.web 1` is active and `RCON_PORT` is open on your firewall.
- If you experience **A2S timeouts**, verify `QUERY_PORT` matches `+server.queryport` (UDP).
- You may consider adjusting the `A2S_TIMEOUT` and/or `RCON_TIMEOUT` values in the `.rustserver.env` dotenv file. It won't harm anything to increase these settings slightly, but don't go overboard. Unless you have a really poor network with monumental latency, the default timeout settings should be more than adequate.

**End-User Support:**
- If you're in desperate need of help, or struggling with getting Rust.d Live to work with your RustDedicated server setup, join [Feroxi Forge Discord server](https://discord.gg/K4QZTJr6Et) and speak to one of the Admins, who will be more than happy to offer  advice.
- You can submit a [New Issue](https://github.com/FeroxiForge/rust.d_live/issues) on GitHub. Offer as much detail and background as possible about the issue(s) you're experiencing.
- You can also [Contact Feroxi Forge](https://rust.penthux.net/index.php?p=contact) via email. 

## License

Rust.d Live is released under the [MIT License](LICENSE).

Copyright © 2026 Penthux.NET (rust.penthux.net)

\# F3F0    
\#EOF<*>    
\# 14N4<3:\*

