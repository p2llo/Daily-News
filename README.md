# APPSC Daily Current Affairs Bot (100% free)

## Setup (10 minutes)
1. **Create the bot**: In Telegram, open @BotFather → /newbot → copy the **token**.
2. **Get your chat id**: Send any message to your new bot, then open
   https://api.telegram.org/bot<TOKEN>/getUpdates and copy `"chat":{"id": ...}`.
3. **(Optional but recommended) Gemini key**: https://aistudio.google.com/apikey (free). 
   It turns headlines into exam-style notes + MCQs. Without it you get headlines + links.
4. **GitHub**: create a free account → new repository → upload all files in this folder
   (keep the `.github/workflows/daily.yml` path).
5. Repo → Settings → Secrets and variables → Actions → add:
   - TELEGRAM_BOT_TOKEN
   - TELEGRAM_CHAT_ID
   - GEMINI_API_KEY (optional)
6. Repo → Actions tab → "Daily Current Affairs" → **Run workflow** to test.
   After that it runs automatically every day at 6 AM IST.

## Customise
- Add/remove news sources in `FEEDS` in `bot.py`.
- To send to a channel/group, add the bot as admin and use the channel's chat id.
- If Gemini errors, change `GEMINI_MODEL` (env var) to a current free model name.
