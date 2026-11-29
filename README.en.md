# Logistics Tracker

A lightweight express logistics tracking system built with the **Python standard library only** — **zero third-party dependencies** (no `pip install` needed). It supports multi-provider tracking, timeline visualization, query history and an admin panel, and can be packaged as a Synology NAS package (`.spk`).

## ✨ Features

- 📦 **Multi-provider tracking**: UAPI, Kuaidi100 and Kdniao, with automatic mock-data fallback when no API key is configured
- 🏷️ **Automatic carrier detection**: recognizes 12 major carriers (SF, YTO, ZTO, STO, Yunda, EMS, JD, J&T and more) from tracking-number prefixes
- 🕒 **Timeline visualization**: full shipment journey from pickup to delivery with status highlighting
- 📋 **Query history**: saved automatically, with re-query, delete and clear
- 🔐 **Admin panel**: visual configuration of provider API keys, default provider and an access password
- 📱 **Receiver phone suffix**: supported for carriers that require it (e.g. SF Express)
- 🌐 **Auto-opens the browser on startup**
- 🗄️ **Synology packaging**: one-command `.spk` build for DSM 7 (x86_64 and armv8)

## 🚀 Getting Started

### Requirements

- Python 3.6+ (standard library only — no third-party packages to install)

### Windows

Double-click `start.bat` (it detects Python and prompts to install if missing).

### Linux / macOS

```bash
chmod +x start.sh
./start.sh
```

### Generic

```bash
python server.py
```

After startup:

| Page | URL |
|---|---|
| Query page | http://localhost:3000 |
| Admin panel | http://localhost:3000/admin.html |

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|---|---|---|
| `PORT` | Server port | `3000` |
| `LOGISTICS_DATA_DIR` | Data storage directory | `data/` under the project |
| `AUTO_OPEN` | Auto-open browser on startup (`0` to disable) | `1` |
| `LOGISTICS_PROVIDER` | Default provider (`uapis` / `kuaidi100` / `kdniao` / `mock`) | `uapis` |
| `ADMIN_PASSWORD` | Admin panel password | empty (no auth) |
| `UAPIS_API_KEY` | UAPI API key (optional) | empty |
| `KUAIDI100_CUSTOMER` | Kuaidi100 customer ID | empty |
| `KUAIDI100_KEY` | Kuaidi100 key | empty |
| `KDNIAO_EBUSINESS_ID` | Kdniao eBusiness ID | empty |
| `KDNIAO_APP_KEY` | Kdniao AppKey | empty |

> Priority: **environment variables > admin-panel config > code defaults**.

### Provider API Keys

Two ways to configure:

1. **Admin panel (visual)**: open `/admin.html` and fill in the UAPI / Kuaidi100 / Kdniao cards, then save (takes effect immediately; keys are never echoed back).
2. **Environment variables**: inject the variables above at deploy time.

> **Note**: UAPI works in guest mode (no key required), but guest quota is limited. Register at [uapis.cn](https://uapis.cn) to get an API key for higher quota and stability.

## 🔌 API Reference

| Method | Path | Description |
|---|---|---|
| GET | `/api/companies` | List of carriers |
| POST | `/api/track` | Track a package (body: `number`, `companyCode`, `phone`) |
| GET | `/api/orders` | Query history |
| DELETE | `/api/orders?id=xxx` | Delete one history entry |
| POST | `/api/orders/clear` | Clear history |
| GET | `/api/status` | System status (public) |
| GET/POST | `/api/admin/config` | Read/save admin config (password required) |
| POST | `/api/admin/config/reset` | Reset admin config (password required) |
| POST | `/api/admin/test` | Test query (password required) |

## 🗄️ Synology Package Build

```bash
# 1. Build the .spk (produces logistics-tracker.spk)
python build_spk.py

# 2. Sign it (run on Linux or the NAS, using Synology's official synosign tool)
chmod +x sign.sh
./sign.sh logistics-tracker.spk
```

The output `logistics-tracker.spk` targets DSM 7 x86_64 and armv8 architectures (controlled by the `arch` field in `spk/INFO`; 22 x86_64 archs by default — split as needed).

> Since DSM 7.2, manually installed third-party packages **must be signed**, otherwise you'll see "Invalid file format". Run `sign.sh` on a Linux host or the NAS to sign.

## 📁 Project Structure

```
.
├── server.py          # Backend entry (http.server: routing/static/CORS/password auth)
├── config.py          # Port, default provider, data directory
├── config_store.py    # Runtime config store (data/config.json, keys masked)
├── store.py           # Query history store (data/orders.json)
├── providers/         # Provider adapters
│   ├── uapis.py       #   UAPI (free, guest mode supported)
│   ├── kuaidi100.py   #   Kuaidi100
│   ├── kdniao.py      #   Kdniao
│   ├── mock.py        #   Mock-data fallback
│   ├── companies.py   #   Carrier codes + tracking-number detection
│   └── errors.py      #   Business errors
├── public/            # Frontend (plain HTML/CSS/JS, no framework)
│   ├── index.html     #   Query page
│   └── admin.html     #   Admin panel
├── data/              # Runtime data (orders.json / config.json, auto-created)
├── start.bat          # Windows one-click launcher
├── start.sh           # Linux/macOS launcher
├── build_spk.py       # Synology .spk build script
├── sign.sh            # Synology package signing script (synosign)
└── spk/               # Synology package build dir (INFO / scripts / conf / icons ...)
```

## 📄 License

[MIT License](LICENSE)
