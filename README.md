# TGWeeklyDigest

> 🇷🇺 Russian version: [README_ru.md](README_ru.md)


[![Made by Alexander BotForge](https://img.shields.io/badge/Made%20by-Alexander%20BotForge-blue.svg)](https://github.com/alexanderbotforge)

A simple Telegram bot that generates a **weekly activity report** for one group.  
Made for manual launch — run the script, get the report, done.  
Ideal for administrators who want to track chat activity without databases or schedulers.

---

## 🎯 Goal

TGWeeklyDigest connects to Telegram, fetches messages from the **last 7 days**,  
and calculates:

- total number of messages  
- number of active users (who wrote at least once)  
- top 5 most active users  

After that, it sends a neatly formatted report **back to the same chat** and prints it in the console.

---

## ⚙️ How it works

When you run `main.py`, the bot:

1. Loads configuration from the `.env` file  
2. Connects to Telegram via **Telethon**  
3. Collects all **regular user messages** (text, stickers, photos, etc.)  
   — ignores forwarded messages, replies, and service events (joins, pins, renames, etc.)  
   — ignores messages from bots (including itself)  
4. Counts totals for the last 7 days (local time)  
5. Builds a report in English, like this:

```text
📊 Weekly Chat Report (03–10 Nov)
💬 Total messages: 1243
👥 Active users: 58
🏆 Top 5 Most Active Users:
  1. @alex — 245 msgs
  2. @maria — 190 msgs
  3. @viktor — 160 msgs
  4. @lena — 122 msgs
  5. @neo — 97 msgs
```

6. Sends the report to the same chat  
7. Writes logs to the `logs/` folder and shows progress in the console

---

## 🧱 Project structure

```text
TGWeeklyDigest/
├── main.py
├── .env.example
├── requirements.txt
├── README.md
├── README_ru.md
└── logs/
```

---

## ⚡ Quick start

1. **Clone the repo**
   ```bash
   git clone https://github.com/alexanderbotforge/TGWeeklyDigest.git
   cd TGWeeklyDigest
   ```

2. **Create a virtual environment and install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate     # Linux / macOS
   venv\Scripts\activate      # Windows
   pip install -r requirements.txt
   ```

3. **Configure environment variables**

   Copy `.env.example` to `.env` and fill in your values:

   ```env
   API_ID=123456
   API_HASH=abcdef1234567890abcdef1234567890
   BOT_TOKEN=1234567890:ABCDEF-your-bot-token
   TARGET_CHAT_ID=-1001234567890
   ```

   **Do not publish `.env`** — it’s ignored by Git for safety.

4. **Run the script**
   ```bash
   python main.py
   ```

   The bot will connect, process the last 7 days of messages, and send the report.

---

## 🧠 Requirements

- Python 3.9+  
- [Telethon](https://docs.telethon.dev/)  
- [python-dotenv](https://pypi.org/project/python-dotenv/)

Dependencies are already listed in `requirements.txt`.

---

## 🪵 Logging

All activity is logged inside the `logs/` folder.  
If the folder does not exist, it will be created automatically.  
Each run generates a new log file containing:

- start and finish timestamps  
- time range of the report  
- total messages and active users  
- any connection or data errors  

Sensitive data (like API keys) is never written to logs.

---

## 🧩 Limitations

- Works with **one chat only** (defined by `TARGET_CHAT_ID`)  
- Always analyzes **the last 7 days**  
- No database, no scheduling, no historical storage  
- Sends text-only reports (no graphs or attachments)  
- Requires manual run — “launch → get report”  

---

## 🛡️ GitHub safety

The repository is ready for public use:

- `.env` and logs are excluded via `.gitignore`
- `.env.example` provides a safe template
- README includes setup and usage guide

Never commit your real `.env` file or tokens.

---

## 📦 Example output

After successful run, you’ll see both console output and the same message in the chat:

```text
📊 Weekly Chat Report (03–10 Nov)
💬 Total messages: 1243
👥 Active users: 58
🏆 Top 5 Most Active Users:
  1. @alex — 245 msgs
  2. @maria — 190 msgs
  3. @viktor — 160 msgs
  4. @lena — 122 msgs
  5. @neo — 97 msgs
```

---

## 👤 Author

**Alexander BotForge**  
Telegram automation & analytics tools  
🔗 GitHub: [@alexanderbotforge](https://github.com/alexanderbotforge)  
💬 Telegram: [@alexanderbotforge](https://t.me/alexanderbotforge)

## 👥 Who is it for?

- Telegram group admins
- Community / chat moderators
- SMM managers who want a quick weekly snapshot without complex dashboards

## 🗺️ Possible future features

- Support for multiple chats
- Reactions statistics
- Automatic weekly scheduling
