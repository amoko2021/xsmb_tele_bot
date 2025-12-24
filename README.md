# XSMB Telegram Bot

A Telegram bot for XSMB (Vietnamese lottery) related services, built with aiogram and aiohttp. The bot provides features like user registration, invitation system, balance management, lottery results, and administrative controls.

## Features

- **User Management**: Registration, verification, and profile management
- **Invitation System**: Earn bonuses by inviting friends
- **Balance & Wallet**: Manage user balances and cryptocurrency wallets
- **Lottery Results**: View XSMB lottery results and statistics
- **Admin Panel**: Administrative commands for managing users and content
- **Webhook Support**: Deployed with webhooks for efficient message handling
- **Database Integration**: PostgreSQL database for data persistence
- **Multi-language Support**: Localized text support for different languages

## Prerequisites

- Python 3.8+
- PostgreSQL database
- Telegram Bot Token (from @BotFather)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/amoko2021/xsmb_tele_bot.git
   cd xsmb_tele_bot
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Create a `.env` file in the root directory and configure the environment variables (see below).

4. Run the bot locally:
   ```bash
   python main.py
   ```

## Environment Variables

Create a `.env` file in the root directory with the following variables:

| Variable | Description | Example |
|----------|-------------|---------|
| `TOKEN` | Telegram Bot Token from @BotFather | `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz` |
| `WEB_SERVER_HOST` | Web server host (usually `0.0.0.0`) | `0.0.0.0` |
| `WEB_SERVER_PORT` | Web server port | `8080` |
| `WEBHOOK_PATH` | Webhook path for Telegram | `/webhook` |
| `RAILWAY_PUBLIC_DOMAIN` | Railway public domain URL | `https://your-app.railway.app` |
| `WEBHOOK_SECRET` | Secret token for webhook security | `your_secret_token` |
| `BOT_LINK` | Link to the bot | `https://t.me/your_bot` |
| `CHANNEL_ID` | Telegram channel ID for broadcasts | `-1001234567890` |
| `WELCOME_BONUS` | Bonus amount for new users | `100` |
| `INVITE_BONUS` | Bonus amount for inviting users | `50` |
| `ADMIN_ID` | Telegram user ID of the admin | `123456789` |
| `CAPCHA_VERIFY_URL` | URL for captcha verification | `https://your-captcha-service.com/verify` |
| `DATABASE_URL` | PostgreSQL database URL | `postgresql://user:password@host:port/database` |

## Deployment on Railway

Railway is a cloud platform that simplifies deployment. Follow these steps to deploy your bot:

### 1. Create a Railway Account

- Go to [Railway.app](https://railway.app) and sign up/sign in.

### 2. Create a New Project

- Click "New Project" and select "Deploy from GitHub repo".
- Connect your GitHub account and select the `xsmb_tele_bot` repository.

### 3. Add PostgreSQL Database

- In your Railway project, go to the "Variables" tab or add a database service.
- Railway automatically provides a `DATABASE_URL` environment variable for PostgreSQL.

### 4. Configure Environment Variables

In the Railway dashboard:

- Go to your project settings.
- Navigate to the "Variables" tab.
- Add all the required environment variables listed above.
- For `RAILWAY_PUBLIC_DOMAIN`, Railway provides this automatically as an environment variable (it will be something like `https://your-project-name.railway.app`).

### 5. Deploy

- Railway will automatically detect your Python app and deploy it using the `requirements.txt`.
- The bot will start running with webhooks configured.

### 6. Set Webhook URL in Telegram

After deployment, your bot's webhook URL will be `https://your-project-name.railway.app/webhook`. Make sure Telegram can reach this URL.

### Additional Notes for Railway

- Railway provides a public domain automatically.
- Ensure your `WEBHOOK_PATH` is set to `/webhook` or similar.
- The `PORT` environment variable is set by Railway (default 8000, but your code uses `os.getenv("PORT", 8000)`).
- Monitor logs in the Railway dashboard for any issues.

## Usage

- Start the bot by sending `/start` in Telegram.
- Use various commands and buttons as per the bot's interface.
- Admins can use special commands for management.

## Project Structure

```
xsmb_tele_bot/
├── main.py                 # Main application entry point
├── requirements.txt        # Python dependencies
├── locales.json            # Multi-language localization file
├── bot/
│   ├── config.py           # Configuration and environment variables
│   ├── database.py         # Database operations
│   ├── keyboards.py        # Telegram keyboard layouts
│   ├── logger.py           # Logging configuration
│   ├── localization.py     # Localization utility functions
│   ├── utils.py            # Utility functions
│   ├── handlers/           # Message handlers
│   │   ├── handle_command.py
│   │   ├── handle_callback.py
│   │   └── ...
│   └── states/             # Conversation states
│       └── ...
└── README.md               # This file
```

## Localization (Multi-language Support)

The bot supports multiple languages through a localization system. Text strings are stored in `locales.json` and can be accessed through the `localization.py` utility.

### Adding a New Language

1. Add a new language entry to `locales.json`:
```json
{
  "vi": { ... },
  "en": { ... },
  "es": {
    "messages": {
      "welcome": "¡Bienvenido al bot!"
    },
    "buttons": {
      "confirm": "Confirmar"
    }
  }
}
```

### Using Localization in Code

```python
from bot.localization import _, locales

# Get localized text
welcome_msg = _("messages.welcome", "en")  # English
welcome_msg_vi = _("messages.welcome")     # Default language (Vietnamese)

# With formatting
balance_msg = _("messages.account_info", user_id=123, balance=5000)

# Set default language
locales.set_default_language("en")
```

### Available Text Keys

- `messages.*`: Bot messages and responses
- `buttons.*`: Button labels and text

The system supports string formatting with `{variable}` placeholders.

## Contributing

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Test thoroughly.
5. Submit a pull request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues or questions, please open an issue on GitHub or contact the maintainers.