# Telegram to WhatsApp Stickers Transfer


Welcome to the official page for the **Telegram to WhatsApp Stickers Transfer** bot! This simple yet powerful tool helps you bring your favorite Telegram stickers and emojis over to WhatsApp.

**Find the bot on Telegram: [@TGtoWAstickerConverterBot](https://t.me/TGtoWAstickerConverterBot)**

<p align="left">
  <img src="./assets/icons/bot_icon.png" alt="icon" width="300">
</p>


## Features

* **Simple & Powerful:** A user-friendly interface that gets the job done quickly.

* **Universal Conversion:** Converts any Telegram sticker pack or emoji pack into a WhatsApp-compatible format.

* **Supports All Types:** Whether it's animated or static, stickers or custom emojis, this bot handles them all!

* **Free to Use:** The bot is free to use for converting your stickers.

* **Easy Start:** Two simple ways to begin: send a link to a sticker/emoji pack, or just send a single sticker/emoji from the pack you want.

* **Active Support:** Got a question or ran into an issue? We're here to help!

* **Discover New Packs:** Get suggestions for popular and trending sticker packs to convert.

## Getting Started

Getting your stickers converted is a breeze. You have two options to start:

1. **Send a Link:** Find the Telegram sticker or emoji pack you want and send its link directly to the bot.

2. **Send a Sticker/Emoji:** Simply send any sticker or custom emoji from the desired pack to the bot.


## Main Commands

Here are some useful commands to get you started. For a full list of all commands, use `/commands` in the bot.

* `/start` - Shows the welcome message.

* `/help` - Provides detailed instructions on how to transfer stickers to WhatsApp.

* `/commands` - Shows a list of all available commands.

* `/suggest` - Recommends popular sticker packs for you to convert.

* `/contact` - Use this command to get in touch with our support team for any help or feedback.

## Deploying on Koyeb (Web Service)

This repository includes a `Dockerfile`, `.dockerignore`, and a built-in HTTP health check server listening on `$PORT` (default `8000`, responding on `/` and `/health`) so it can run directly as a **Koyeb Web Service**.

1. **Create a PostgreSQL Database** (e.g. Koyeb Postgres, Neon, or Supabase) and copy its connection string (`DATABASE_URL`).
2. **Create a Web Service on Koyeb:**
   - **Source:** Connect this GitHub repository (`main` branch).
   - **Builder:** Choose **Dockerfile** (uses `./Dockerfile`).
   - **Instance:** Web Service (note: animated/video sticker conversion is CPU/RAM-intensive; free tier works for light use, larger instances handle concurrent packs better).
   - **Port & Health Check:** HTTP on port `8000` (path `/health`).
3. **Set Environment Variables** (see [`.env.example`](./.env.example)):
   - Required: `API_ID`, `API_HASH`, `BOT_TOKEN`, `OWNER_ID`, `SUPPORT_GROUP`, `NOTIFICATION_GROUP_ID`, and `DATABASE_URL` (or `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`).
   - Recommended on small/free Postgres plans: `DB_POOL_MIN_SIZE=2`, `DB_POOL_MAX_SIZE=10`.
   - Optional: `CACHE_CHANNEL_IDS`, `REQUIRED_CHANNELS_JSON` (defaults to `[]`), `ADMINS_TO_MENTION`.
4. **Deploy:** Koyeb builds the container, verifies `/health`, and starts the bot. On redeploy, `SIGTERM` cleanly releases the PostgreSQL advisory lock so the standby instance takes over without duplicate sessions.

**Notes:**
- Koyeb's filesystem is ephemeral; user data, stats, queue, and cache metadata are stored in PostgreSQL, and the Telethon bot session is recreated automatically from `BOT_TOKEN` on restart.
- On Koyeb's Free Tier, Web Services may scale to zero when idle without incoming HTTP traffic. Keep the service awake (e.g. via an uptime monitor pinging `/health` or using a non-sleeping instance plan) so the Telegram bot stays responsive.

## Support & Feedback

Your feedback is valuable! If you encounter any bugs or have suggestions for new features, please use the `/contact` command within the bot.

**Enjoy :)**
