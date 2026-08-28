
# CyberSSH

A desktop SSH client for Windows built with a dark cyberpunk aesthetic, multi-tab session management, automated key deployment, and local JSON configuration.

## Overview

CyberSSH is a standalone Windows application designed for fast server management. It removes visual clutter and standard OS window frames in favor of a compact, tabbed workspace with built-in ED25519 SSH key handling and multi-language support.

## Key Features

- **Tabbed Terminal Workspace**: Open and switch between active SSH connections inside a unified window.
- **Key Manager**: Generate ED25519 key pairs with optional passphrase protection and push public keys to remote servers in one step.
- **Local JSON Storage**: Save server profiles, port mappings, and credentials in a plain `config.json` without proprietary databases.
- **Frameless Window UI**: Custom dark title bar, collapsible server sidebar, and adaptive terminal layouts.
- **Multi-language Interface**: Built-in localization support for English (`en`), Russian (`ru`), and Kazakh (`kk`).

---

## Tech Stack

- **Platform**: Windows 10 / 11
- **UI Framework**: Python 3.10+ / PySide6 (Qt)
- **SSH Backend**: Paramiko / AsyncSSH
- **Crypto**: Cryptography (OpenSSL bindings)

---

## Quick Start

### Option 1: Running from Source

1. Clone the repository:
   ```bash
   git clone https://github.com/your-username/CyberSSH.git
   cd CyberSSH
   ```

2. Set up a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Launch the application:
   ```bash
   python main.py
   ```

### Option 2: Pre-compiled Binary

1. Download `CyberSSH_v1.0.0_x64.zip` from the Releases section.
2. Extract the archive to any directory.
3. Run `CyberSSH.exe`.

---

## Configuration

Application preferences and saved host profiles are stored in `config.json` at the application root:

```json
{
  "settings": {
    "language": "ru",
    "theme": "cyberpunk_dark",
    "terminal_font_family": "Consolas",
    "terminal_font_size": 11,
    "keepalive_interval": 30
  },
  "servers": [
    {
      "id": "srv-01",
      "name": "Edge Gateway",
      "host": "192.168.1.1",
      "port": 22,
      "user": "root",
      "key_path": "keys/id_ed25519_gateway",
      "group": "Infrastructure"
    }
  ]
}
```

---

## Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Ctrl + N` | Open new connection dialog |
| `Ctrl + T` | Open quick terminal tab |
| `Ctrl + W` | Close current session tab |
| `Ctrl + Tab` | Switch to next tab |
| `F11` | Toggle fullscreen mode |

---

## Directory Structure

```text
CyberSSH/
├── assets/            # App icons, themes, stylesheet resources
├── locales/           # Translation files (en.json, ru.json, kk.json)
├── src/
│   ├── gui/           # Custom window chrome, tabs, sidebar
│   ├── ssh/           # Connection worker and ED25519 generator
│   └── utils/         # Config parser, encryption, and logger
├── config.json        # User profiles & app settings
├── main.py            # Main entry point
└── requirements.txt   # Python dependencies
```

---

## License

Distributed under the MIT License. See `LICENSE` for more information.