#!/usr/bin/env python3
#
# Feroxi Forge RustDedicated server status collector [Rust.d Live]
#
# Project URL: https://github.com/FeroxiForge/rust.d_live
#
# [LIVE] server - rust.penthux.net
#
# 2026-10-17 - v0.01 - Exaga/Iana : rust.penthux.net [initial script code]
# 2026-10-17 - v0.02 - Exaga/Iana : cleaned A2S cache fields; fixed query port
# 2026-10-17 - v0.03 - Exaga/Iana : merged A2S and WebRCON server data
# 2026-10-17 - v0.04 - Exaga/Iana : load RCON password from private dotenv
# 2026-10-17 - v1.05 - Exaga/Iana : LIVE deployment paths
# 2026-10-19 - v1.06 - Exaga/Iana : system-agnostic configurable paths
# 2026-10-19 - v1.07 - Exaga/Iana : portable configuration block and import fix
# 2026-11-05 - v1.08 - Exaga/Iana : added seed and world size network queries
# 2026-12-04 - v2.10 - Exaga      : added Discord Webhook embed live updates
# 2026-12-05 - v2.12 - Iana       : added Used RAM to Discord embed output
# 2026-12-06 - v3.15 - Exaga      : user config set/loads via dotenv variables
# 2026-12-18 - v3.16 - Exaga      : Reset WebRCON and A2S priorities 
#
# Queries the LIVE Rust server via Steam A2S_INFO and WebRCON and writes a 
# local JSON cache. These values can then be used to populate a webpage or 
# for any other needful purpose.
#
# Using a Discord Webhook, live updates are posted to a Discord server channel
# while this script is triggered on a periodic schedule set by a cron job.
#
###
#
# MIT License
#
# Copyright (c) 2026 Penthux.NET (rust.penthux.net)
# 
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
# 
# The above copyright notice and this permission notice shall be included in 
# all copies or substantial portions of the Software.
# 
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
#
###


# Library imports
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
import urllib.request


# Required 3rd party modules
try:
    import a2s
except ImportError:
    print("ERROR: python-a2s is not installed.", file=sys.stderr)
    print("Install it with: python3 -m pip install --user python-a2s", file=sys.stderr)
    sys.exit(1)

try:
    import websocket
except ImportError:
    print("ERROR: websocket-client is not installed.", file=sys.stderr)
    print("Install it with: python3 -m pip install --user websocket-client", file=sys.stderr)
    sys.exit(1)

try:
    from dotenv import load_dotenv
except ImportError:
    print("ERROR: python-dotenv is not installed.", file=sys.stderr)
    print("Install it with: python3 -m pip install --user python-dotenv", file=sys.stderr)
    sys.exit(1)

# Rust.d Live version
RUSTD_VERSION = "3.15"

# Secret RCON passwd and JSON schema
ENV_PATH = Path.home() / ".config/rust.d_live/server_env/.rustserver.env"
JSON_PATH = Path.home() / ".config/rust.d_live/rustserver_json/rust_status_live.json"

# Load the RCON passwd dotenv
load_dotenv(ENV_PATH)

# Rust server settings
SERVER_HOST = os.environ.get("SERVER_HOST", "127.0.0.1")
GAME_PORT = int(os.environ.get("GAME_PORT", 28015))
QUERY_PORT = int(os.environ.get("QUERY_PORT", 28016))
RCON_PORT = int(os.environ.get("RCON_PORT", 28017))

# A2S / RCON query timeouts [seconds]
A2S_TIMEOUT = float(os.environ.get("A2S_TIMEOUT", 3.0))
RCON_TIMEOUT = float(os.environ.get("RCON_TIMEOUT", 6.0))

# Discord embed settings
EMBED_TITLE = os.environ.get("EMBED_TITLE", "Rust.d Live by Feroxi Forge")
EMBED_URL = os.environ.get("EMBED_URL", "https://rust.penthux.net")
EMBED_THUMBNAIL = os.environ.get("EMBED_THUMBNAIL", "https://rust.penthux.net/img/marks/ff_mark_128.png")
EMBED_IMAGE = os.environ.get("EMBED_IMAGE", "https://rust.penthux.net/img/feroxi_forge_header_og_image.jpg")
EMBED_FOOTER_TEXT = os.environ.get("EMBED_FOOTER_TEXT", "Feroxi Forge • Updated ")
EMBED_FOOTER_ICON = os.environ.get("EMBED_FOOTER_ICON", "https://rust.penthux.net/img/marks/ff_seal_128.png")

# Timestamp / datetime (uses host server local timezone)
TS_LOCAL = datetime.now().astimezone()
TIMESTAMP = TS_LOCAL.strftime("%Y-%m-%d %H:%M:%S %Z")
YEARNOW = TS_LOCAL.strftime("%Y")


# Set UTC timestamp for data cache records
def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# Write cache atomically via a temporary file.
def write_json(data):
    JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    temp_path = JSON_PATH.with_suffix(JSON_PATH.suffix + ".tmp")

    with temp_path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, sort_keys=True)
        handle.write("\n")

    os.replace(temp_path, JSON_PATH)


# Query public Steam A2S server info
def query_a2s():
    try:
        info = a2s.info((SERVER_HOST, QUERY_PORT), timeout=A2S_TIMEOUT)

        return {
            "server_name": info.server_name,
            "players": info.player_count,
            "max_players": info.max_players,
            "map": info.map_name,
            "ping_ms": round(info.ping * 1000, 1),
            "version": info.version,
            "vac_enabled": info.vac_enabled,
        }, None
    except Exception as exc:
        return {}, f"{type(exc).__name__}: {exc}"


# Query auth Rust WebRCON serverinfo data
def query_rcon():
    rcon_password = os.environ.get("RCON_PASSWORD")

    if not rcon_password:
        return {}, "RCON_PASSWORD environment variable is not set"

    connection = None

    try:
        connection = websocket.create_connection(
            f"ws://{SERVER_HOST}:{RCON_PORT}/{rcon_password}",
            timeout=RCON_TIMEOUT,
        )

        # --- GET SERVERINFO ---
        connection.send(json.dumps({
            "Identifier": 1,
            "Message": "serverinfo",
            "Name": "WebRcon",
        }))

        server_info = {}
        while True:
            response = json.loads(connection.recv())
            if response.get("Identifier") == 1:
                server_info = json.loads(response["Message"])
                break

        # --- GET SEED ---
        connection.send(json.dumps({
            "Identifier": 1001,
            "Message": "server.seed",
            "Name": "WebRcon",
        }))

        world_seed = None
        while True:
            response = json.loads(connection.recv())
            # Match our ID or catch it if it hits the broadcast channel
            if response.get("Identifier") == 1001 or response.get("Identifier") in (-1, 0):
                msg = response.get("Message", "")
                cleaned = "".join(filter(str.isdigit, msg))
                if cleaned:
                    world_seed = int(cleaned)
                    break

        # --- GET WORLDSIZE ---
        connection.send(json.dumps({
            "Identifier": 1002,
            "Message": "server.worldsize",
            "Name": "WebRcon",
        }))

        world_size = None
        while True:
            response = json.loads(connection.recv())
            if response.get("Identifier") == 1002 or response.get("Identifier") in (-1, 0):
                msg = response.get("Message", "")
                cleaned = "".join(filter(str.isdigit, msg))
                if cleaned:
                    world_size = int(cleaned)
                    break

        return {
            "queued": server_info.get("Queued"),
            "joining": server_info.get("Joining"),
            "reserved_slots": server_info.get("ReservedSlots"),
            "uptime_seconds": server_info.get("Uptime"),
            "entity_count": server_info.get("EntityCount"),
            "server_fps": server_info.get("Framerate"),
            "memory_mb": server_info.get("Memory"),
            "restarting": server_info.get("Restarting"),
            "save_created_time": server_info.get("SaveCreatedTime"),
            "protocol": server_info.get("Protocol"),
            "rcon_server_name": server_info.get("Hostname"),
            "rcon_players": server_info.get("Players"),
            "rcon_max_players": server_info.get("MaxPlayers"),
            "rcon_map": server_info.get("Map"),
            "rcon_version": server_info.get("Version"),
            "world_seed": world_seed,
            "world_size": world_size,
        }, None
    except Exception as exc:
        return {}, f"{type(exc).__name__}: {exc}"
    finally:
        if connection is not None:
            connection.close()


# Read previous Discord message ID from existing JSON cache
def read_prev_discord_msg_id():
    if not JSON_PATH.exists():
        return None
    try:
        previous = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        return previous.get("discord_msg_id")
    except Exception:
        return None


# Update live Discord server status embed via Webhook
def update_discord(data):
    webhook_url = os.environ.get("DISCORD_WEBHOOK_URL")
    if not webhook_url:
        return

    # Get status ONLINE
    online = data.get("status") == "ONLINE"

    # Live player count & max slots straight from server query
    players = data.get("players")
    max_players = data.get("max_players")
    if online and players is not None and max_players is not None:
        player_str = f"{players} / {max_players}"
        queued = data.get("queued") or 0
        joining = data.get("joining") or 0
        if queued or joining:
            player_str += f" (+{joining} joining, {queued} queued)"
    else:
        player_str = "N/A"

    # Live FPS, Map Size, Seed, Ping & Entities straight from server query
    fps = data.get("server_fps")
    fps_str = str(round(fps, 1)) if (online and fps is not None) else "N/A"
    size_str = str(data.get("world_size")) if (online and data.get("world_size") is not None) else "N/A"
    seed_str = str(data.get("world_seed")) if (online and data.get("world_seed") is not None) else "N/A"
    ping_str = f"{data.get('ping_ms')} ms" if (online and data.get("ping_ms") is not None) else "N/A"
    entities = data.get("entity_count")
    ent_str = f"{entities:,}" if (online and entities is not None) else "N/A"
    ram = data.get("memory_mb")
    ram_str = f"{ram / 1024:.2f} GB" if (online and ram is not None) else "N/A"

    # Format live uptime
    uptime_sec = data.get("uptime_seconds")
    if online and uptime_sec is not None:
        d, rem = divmod(int(uptime_sec), 86400)
        h, rem = divmod(rem, 3600)
        m, _ = divmod(rem, 60)
        uptime_str = f"{d}d {h}h {m}m" if d > 0 else f"{h}h {m}m"
    else:
        uptime_str = "N/A"

    embed = {
        "title": EMBED_TITLE,
        "url": EMBED_URL,
        "description": f"Rust.d Live v{RUSTD_VERSION} \u00a9 2019-{YEARNOW} Feroxi Forge",
        "color": 0x00FF00 if online else 0xFF0000,
        "thumbnail": {
            "url": EMBED_THUMBNAIL
        },
        "fields": [
            {"name": "Status", "value": "✅ **ONLINE**" if online else "❌ **OFFLINE**", "inline": True},
            {"name": "Ping", "value": ping_str, "inline": True},
            {"name": "Uptime", "value": uptime_str, "inline": True},
            {"name": "Players", "value": player_str, "inline": True},
            {"name": "Map Size", "value": size_str, "inline": True},
            {"name": "Seed", "value": seed_str, "inline": True},
            {"name": "Server FPS", "value": fps_str, "inline": True},
            {"name": "Entities", "value": ent_str, "inline": True},
            {"name": "Used RAM", "value": ram_str, "inline": True}, 
            {"name": "Connect (F1)", "value": f"`client.connect {data['game_host']}:{data['game_port']}`", "inline": False},
        ],
        "image": {
            "url": EMBED_IMAGE
        },
        "footer": {
            "text": f"{EMBED_FOOTER_TEXT}  {TIMESTAMP}",
            "icon_url": EMBED_FOOTER_ICON
        }
    }

    payload = json.dumps({"embeds": [embed]}).encode("utf-8")
    headers = {"Content-Type": "application/json", "User-Agent": f"Rustd_Live/{RUSTD_VERSION}"}

    # Edit existing message if we already have its ID stored in JSON
    msg_id = data.get("discord_msg_id")
    if msg_id:
        req = urllib.request.Request(f"{webhook_url}/messages/{msg_id}", data=payload, headers=headers, method="PATCH")
        try:
            urllib.request.urlopen(req, timeout=5)
            return
        except Exception:
            pass  # If message was deleted, fall through and post a new one

    # Otherwise post a brand-new message and store its ID into the JSON dict
    req = urllib.request.Request(f"{webhook_url}?wait=true", data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            new_id = json.loads(resp.read().decode("utf-8")).get("id")
            if new_id:
                data["discord_msg_id"] = str(new_id)
    except Exception as exc:
        print(f"Discord update failed: {exc}", file=sys.stderr)


# Query both sources and merge results into one cache record
def main():
    prev_msg_id = read_prev_discord_msg_id()
    a2s_data, a2s_error = query_a2s()
    rcon_data, rcon_error = query_rcon()

    # Prefer A2S public fields, with RCON fallback [where available]
    result = {
        "environment": "LIVE",
        "collected_at": utc_now(),
        "status": "ONLINE" if a2s_data or rcon_data else "OFFLINE",
        "discord_msg_id": prev_msg_id,
        "server_name": rcon_data.get("rcon_server_name", a2s_data.get("server_name")),
        "players": rcon_data.get("rcon_players", a2s_data.get("players")),
        "max_players": a2s_data.get("max_players", rcon_data.get("rcon_max_players")),
        "world_seed": rcon_data.get("world_seed"),
        "world_size": rcon_data.get("world_size"),
        "queued": rcon_data.get("queued"),
        "joining": rcon_data.get("joining"),
        "reserved_slots": rcon_data.get("reserved_slots"),
        "map": a2s_data.get("map", rcon_data.get("rcon_map")),
        "ping_ms": a2s_data.get("ping_ms"),
        "version": a2s_data.get("version", rcon_data.get("rcon_version")),
        "protocol": rcon_data.get("protocol"),
        "vac_enabled": a2s_data.get("vac_enabled"),
        "uptime_seconds": rcon_data.get("uptime_seconds"),
        "entity_count": rcon_data.get("entity_count"),
        "server_fps": rcon_data.get("server_fps"),
        "memory_mb": rcon_data.get("memory_mb"),
        "restarting": rcon_data.get("restarting"),
        "save_created_time": rcon_data.get("save_created_time"),
        "game_host": SERVER_HOST,
        "game_port": GAME_PORT,
        "query_port": QUERY_PORT,
        "rcon_port": RCON_PORT,
    }

    # Include query-specific errors only when source fails
    errors = {}

    if a2s_error:
        errors["a2s"] = a2s_error

    if rcon_error:
        errors["rcon"] = rcon_error

    if errors:
        result["errors"] = errors

    # Update Discord embed first (so any new discord_msg_id is captured), then save JSON cache
    update_discord(result)
    write_json(result)
    print(json.dumps(result, indent=2, sort_keys=True))

    return 0 if result["status"] == "ONLINE" else 1


# Script entry point
if __name__ == "__main__":
    sys.exit(main())


#EOF<*>
# 14N4<3:*
