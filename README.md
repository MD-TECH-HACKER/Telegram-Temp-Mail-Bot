<p align="center">
  <img src="assets/banner.png" alt="Temp Mail Bot Banner" width="700"/>
</p>

<h1 align="center">📬 Telegram Temp Mail Bot</h1>

<p align="center">
  <b>Generate disposable temporary email addresses directly from Telegram</b>
</p>

<p align="center">
  <a href="#features">Features</a> •
  <a href="#deploy-to-heroku">Heroku</a> •
  <a href="#deploy-on-vps--rdp">VPS/RDP</a> •
  <a href="#docker">Docker</a> •
  <a href="#how-it-works">How It Works</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.11+-blue?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/python--telegram--bot-21.3-orange?style=for-the-badge&logo=telegram&logoColor=white"/>
  <img src="https://img.shields.io/badge/Deploy-Heroku-purple?style=for-the-badge&logo=heroku&logoColor=white"/>
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge"/>
</p>

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📧 **Instant Temp Email** | Generate a disposable email address in one tap |
| 📥 **Live Inbox** | Check received emails directly in Telegram |
| 🔄 **Auto-Polling** | Bot automatically checks for new emails every 5 seconds |
| 🗑 **Delete Anytime** | Delete your temp email when you're done |
| 📢 **Force Join** | Optional channel subscription requirement |
| 🛡️ **Privacy Consent** | Users must accept privacy policy before using |
| 📊 **Stats Panel** | Owner can view total emails generated/deleted |
| 🌐 **Web View** | Direct links to view emails in browser |

---

## 🔧 Prerequisites

| Item | Where to Get |
|------|-------------|
| `BOT_TOKEN` | [@BotFather](https://t.me/BotFather) on Telegram |
| `OWNER_IDS` | Your Telegram user ID ([@userinfobot](https://t.me/userinfobot)) |
| `REQUIRED_CHANNEL` | Your channel with `@` (optional) |

> **Note:** This bot uses the free [temp-mail.io](https://temp-mail.io) API. No API key needed.

---

## 🚀 Deploy to Heroku

[![Deploy to Heroku](https://www.herokucdn.com/deploy/button.svg)](https://heroku.com/deploy?template=https://github.com/MD-TECH-HACKER/Telegram-Temp-Mail-Bot)

> **After deploy:** Resources tab → disable `web` → enable `worker`.

### Manual Heroku

```bash
git clone https://github.com/MD-TECH-HACKER/Telegram-Temp-Mail-Bot.git
cd Telegram-Temp-Mail-Bot
heroku login
heroku create your-app-name
heroku config:set BOT_TOKEN=your_token
heroku config:set OWNER_IDS=123456789
heroku config:set REQUIRED_CHANNEL=@YourChannel
git push heroku main
heroku ps:scale worker=1
```

---

## 🖥️ Deploy on VPS / RDP

```bash
git clone https://github.com/MD-TECH-HACKER/Telegram-Temp-Mail-Bot.git
cd Telegram-Temp-Mail-Bot
pip install -r requirements.txt
cp .env.example .env
nano .env   # Fill in your values
python bot.py
```

### Run in Background

```bash
screen -S tempmail
python bot.py
# Ctrl+A then D to detach
```

Or with **systemd** (`/etc/systemd/system/tempmail.service`):

```ini
[Unit]
Description=Telegram Temp Mail Bot
After=network.target

[Service]
Type=simple
WorkingDirectory=/root/Telegram-Temp-Mail-Bot
EnvironmentFile=/root/Telegram-Temp-Mail-Bot/.env
ExecStart=/usr/bin/python3 bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload && sudo systemctl enable tempmail && sudo systemctl start tempmail
```

---

## 🐳 Docker

```bash
git clone https://github.com/MD-TECH-HACKER/Telegram-Temp-Mail-Bot.git
cd Telegram-Temp-Mail-Bot
docker build -t temp-mail-bot .
docker run -d --name temp-mail-bot \
  -e BOT_TOKEN=your_token \
  -e OWNER_IDS=123456789 \
  -e REQUIRED_CHANNEL=@YourChannel \
  temp-mail-bot
```

---

## 📋 How It Works

1. User sends `/start` → joins channel (if required) → accepts privacy policy
2. Tap **📧 New Temp Mail** → bot generates a disposable email via temp-mail.io API
3. User copies the email and uses it on any website
4. Tap **📥 Inbox** to check for received emails
5. Bot also **auto-polls** every 5 seconds and sends new emails automatically
6. Tap **🗑 Delete** when done

---

## ⚙️ Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `BOT_TOKEN` | ✅ | Bot token from BotFather |
| `OWNER_IDS` | ✅ | Owner user IDs (comma-separated for multiple) |
| `REQUIRED_CHANNEL` | ❌ | Channel with `@` for force join |
| `WELCOME_VIDEO_URL` | ❌ | Welcome animation/video URL |

---

## 📁 Project Structure

```
Telegram-Temp-Mail-Bot/
├── bot.py              # Main bot code
├── requirements.txt    # Dependencies
├── Procfile            # Heroku worker
├── runtime.txt         # Python version
├── Dockerfile          # Docker config
├── app.json            # Heroku deploy config
├── .env.example        # Env template
├── .gitignore          # Git ignore
├── LICENSE             # MIT License
└── assets/
    └── banner.png      # Repo banner
```

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center"><b>⭐ Star this repo if you found it useful!</b></p>
