# Monster Energy Shift Tracker WhatsApp Bot

A WhatsApp bot to track your Monster Energy shift records with detailed information including Monster/Predator type, date, location, time, expenses, and comments.

## Features

- 📝 **Interactive Shift Recording**: Step-by-step conversation to record shift details
- 📊 **Monthly Statistics**: Track total hours worked per month
- 📋 **Shift History**: View previous shift records with details
- 💾 **Data Persistence**: All records saved in JSON format
- 🤖 **WhatsApp Integration**: Works directly through WhatsApp

## Shift Details Tracked

1. **Monster or Predator** - Type of shift
2. **Date** - Shift date (YYYY-MM-DD format)
3. **Location/Event** - Where the shift took place
4. **Time** - Start and end time (HH:MM - HH:MM format)
5. **Extra Expenditure** - Any additional expenses
6. **Comments** - Additional notes

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Twilio Setup

1. Create a Twilio account at https://www.twilio.com
2. Get your Account SID and Auth Token from the Twilio Console
3. Set up a WhatsApp Sandbox:
   - Go to Console > Develop > Messaging > Try it out > Send a WhatsApp message
   - Follow the instructions to connect your WhatsApp number
4. Copy `.env.example` to `.env` and fill in your Twilio credentials:

```bash
cp .env.example .env
```

Edit `.env` with your actual credentials:
```
TWILIO_ACCOUNT_SID=your_actual_account_sid
TWILIO_AUTH_TOKEN=your_actual_auth_token
TWILIO_PHONE_NUMBER=whatsapp:+14155238886
```

### 3. Deploy the Bot

#### Option A: Local Development
```bash
python shift_tracker_bot.py
```

#### Option B: Cloud Deployment (Recommended)
Deploy to platforms like:
- **Heroku**: Easy deployment with git
- **Railway**: Simple cloud hosting
- **DigitalOcean App Platform**: Reliable hosting
- **AWS/GCP**: Enterprise solutions

### 4. Configure Webhook

1. Get your deployed URL (e.g., `https://your-app.herokuapp.com`)
2. In Twilio Console, set webhook URL to: `https://your-app.herokuapp.com/webhook`
3. Set HTTP method to POST

## Usage

### Starting a New Shift Record

Send any of these messages to start recording:
- `hi`
- `hello`
- `start`
- `new shift`
- `add shift`

The bot will guide you through 6 questions:
1. Monster or Predator?
2. Date of shift?
3. Location/Event?
4. Time (from - to)?
5. Any Extra Expenditure?
6. Any Comments?

### Viewing Shift History

Send any of these messages to see your records:
- `details`
- `history`
- `record`
- `previous`
- `shifts`

## Bot Responses

### New Shift Entry
```
Let's record your shift! 📝

1️⃣ Monster or Predator?
Please type: Monster or Predator
```

### Successful Recording
```
✅ Shift Recorded Successfully!

📊 Summary:
• Type: Monster
• Date: 2024-01-15
• Location: Downtown Event
• Hours: 8.0
• Expenses: $25

📈 Monthly Stats for January 2024:
• Total Hours: 24.0

Send 'details' to see your shift history! 📋
```

### Shift History
```
📋 Your Recent Shifts:

1. Monster - 2024-01-15
   📍 Downtown Event
   ⏰ 8.0 hours

2. Predator - 2024-01-12
   📍 Sports Arena
   ⏰ 6.5 hours

📊 Total hours this month (January 2024): 14.5
```

## Data Storage

All shift records are stored in `shift_records.json` with the following structure:

```json
{
  "records": [
    {
      "shift_type": "Monster",
      "date": "2024-01-15",
      "location": "Downtown Event",
      "time_from": "09:00",
      "time_to": "17:00",
      "extra_expenditure": "$25",
      "comments": "Great event, lots of energy!",
      "total_hours": 8.0,
      "timestamp": "2024-01-15T10:30:00"
    }
  ]
}
```

## Troubleshooting

### Common Issues

1. **Bot not responding**: Check webhook URL configuration
2. **Date format errors**: Use YYYY-MM-DD format (e.g., 2024-01-15)
3. **Time format errors**: Use HH:MM - HH:MM format (e.g., 09:00 - 17:00)
4. **Data not saving**: Check file permissions and disk space

### Health Check

Visit `https://your-app.herokuapp.com/health` to check if the bot is running and see record count.

## Customization

You can modify the bot behavior by editing `shift_tracker_bot.py`:

- Change question prompts in `start_shift_entry()` and `handle_conversation_flow()`
- Modify data structure in `ShiftRecord` class
- Add new features like shift analytics or export functionality
- Customize response messages and emojis

## Security Notes

- Keep your Twilio credentials secure
- Use environment variables for sensitive data
- Consider adding authentication for production use
- Regularly backup your `shift_records.json` file

## Support

For issues or questions:
1. Check the troubleshooting section
2. Verify Twilio webhook configuration
3. Check server logs for error messages
4. Ensure all dependencies are installed correctly

---

**Happy shift tracking! 🎯⚡**
