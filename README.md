# Discord Message Forwarder

A Python script that automatically forwards Discord messages from one channel to another with customizable filtering options.

## Features

- 🔄 **Auto-forward messages** between Discord channels
- ⏰ **Time-based filtering** - Only forward messages containing specific time ranges (14:00-17:00)
- 🎮 **Pokemon name filtering** - Optionally filter by specific Pokemon names
- 🔗 **Smart link extraction** - Extracts and formats links from message embeds
- ⚙️ **YAML configuration** - Easy configuration through config file
- 🔍 **Real-time monitoring** - Polls for new messages every 2 seconds

## Prerequisites

- Python 3.7 or higher
- Discord user token (see [Getting Your Discord Token](#getting-your-discord-token))

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/discord-message-forwarder.git
cd discord-message-forwarder
```

2. Install required packages:
```bash
pip install -r requirements.txt
```

3. Copy the example config and edit it with your settings:
```bash
cp config.example.yml config.yml
```

4. Edit `config.yml` with your Discord credentials and preferences.

## Configuration

Edit `config.yml` to set up your Discord channels and filters:

```yaml
discord:
  user_token: "YOUR_USER_TOKEN_HERE"
  source_channel_id: "SOURCE_CHANNEL_ID"
  target_channel_id: "TARGET_CHANNEL_ID"
  user_agent: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
  pokemon_filter:  # Optional - leave empty or remove to forward all messages
    - "Bagon"
    - "Pawmi"
```

### Configuration Options

- **user_token**: Your Discord user token (required)
- **source_channel_id**: Channel ID to monitor for new messages (required)
- **target_channel_id**: Channel ID where messages will be forwarded (required)
- **user_agent**: Browser user agent string for Discord API requests (required)
- **pokemon_filter**: List of Pokemon names to filter by (optional - leave empty to disable)

## Getting Your Discord Token

⚠️ **Warning**: Using user tokens violates Discord's Terms of Service. Use at your own risk. This is for educational purposes only.

1. Open Discord in your web browser
2. Press `F12` to open Developer Tools
3. Go to the `Network` tab
4. Perform any action in Discord (send a message, switch channels)
5. Look for requests to `discord.com/api`
6. Check the request headers for `Authorization` - that's your token

## Getting Channel IDs

1. Enable Developer Mode in Discord:
   - User Settings → Advanced → Developer Mode (toggle on)
2. Right-click any channel and select "Copy ID"

## Usage

Run the script:

```bash
python3 autofowardDiscord.py
```

The script will:
1. Connect to the source channel
2. Monitor for new messages
3. Filter messages based on time range (14:00-17:00)
4. Filter by Pokemon names (if configured)
5. Extract and format links
6. Forward matching messages to the target channel

Press `Ctrl+C` to stop the script.

## How It Works

1. **Message Monitoring**: Polls the source channel every 2 seconds for new messages
2. **Time Filtering**: Checks if message contains times between 14:00-17:00
3. **Pokemon Filtering**: Optionally filters by specific Pokemon names from config
4. **Link Extraction**: Extracts URLs from message embeds and formats them
5. **Message Forwarding**: Sends formatted messages to target channel

## Example Output

```
Starting Discord message tail...
Loaded configuration from /path/to/config.yml
  Source Channel: 259536527221063683
  Target Channel: 1447703715393048740
  Pokemon Filter: Bagon, Pawmi

✓ Connected to channel: #pokemon-alerts (ID: 259536527221063683)

Tailing messages... (Press Ctrl+C to stop)

[2025-12-10T15:30:00.000Z] Monitoring started
```

## Troubleshooting

### SSL Certificate Errors
If you encounter SSL certificate errors, run:
```bash
/Applications/Python\ 3.11/Install\ Certificates.command
```
Or:
```bash
python3 -m pip install --upgrade certifi
```

### Permission Errors (403)
- Verify your user token is correct
- Ensure you have access to both source and target channels

### Empty Messages
- Check that the source channel has recent messages
- Verify the time filter isn't too restrictive

## License

MIT License - See LICENSE file for details

## Disclaimer

This tool is for educational purposes only. Using Discord user tokens may violate Discord's Terms of Service. Use at your own risk.
