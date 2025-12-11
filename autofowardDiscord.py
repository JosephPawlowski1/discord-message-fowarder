import requests
import time
import json
import re
import yaml
import os

# Load configuration from config.yml
config_path = os.path.join(os.path.dirname(__file__), 'config.yml')

if not os.path.exists(config_path):
    print(f'Error: config.yml not found at {config_path}')
    print('Please create a config.yml file with the following structure:')
    print('''
discord:
  user_token: "YOUR_USER_TOKEN"
  source_channel_id: "SOURCE_CHANNEL_ID"
  target_channel_id: "TARGET_CHANNEL_ID"
  user_agent: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
  pokemon_filter:  # Optional - leave empty or remove to forward all pokemon
    - "Bagon"
    - "Pawmi"
''')
    exit(1)

with open(config_path, 'r') as f:
    config = yaml.safe_load(f)

USER_TOKEN = config['discord']['user_token']
SOURCE_CHANNEL_ID = config['discord']['source_channel_id']
TARGET_CHANNEL_ID = config['discord']['target_channel_id']
USER_AGENT = config['discord']['user_agent']
POKEMON_FILTER = config['discord'].get('pokemon_filter', [])  # Optional filter

print(f'Loaded configuration from {config_path}')
print(f'  Source Channel: {SOURCE_CHANNEL_ID}')
print(f'  Target Channel: {TARGET_CHANNEL_ID}')
if POKEMON_FILTER:
    print(f'  Pokemon Filter: {", ".join(POKEMON_FILTER)}')
else:
    print(f'  Pokemon Filter: None (all pokemon)')
print()

BASE_URL = 'https://discord.com/api/v10'
HEADERS = {
    'Authorization': USER_TOKEN,  # User tokens don't need 'Bot' prefix
    'Content-Type': 'application/json',
    'User-Agent': USER_AGENT
}

def get_channel_info(channel_id):
    """Get channel information to verify access"""
    response = requests.get(f'{BASE_URL}/channels/{channel_id}', headers=HEADERS)
    if response.status_code == 200:
        return response.json()
    else:
        print(f'Error getting channel {channel_id}: {response.status_code} - {response.text}')
        return None

def get_messages(channel_id, limit=1):
    """Get recent messages from a channel"""
    response = requests.get(
        f'{BASE_URL}/channels/{channel_id}/messages',
        headers=HEADERS,
        params={'limit': limit}
    )
    if response.status_code == 200:
        return response.json()
    else:
        print(f'Error getting messages: {response.status_code} - {response.text}')
        return []

def send_message(channel_id, extracted_data=None):
    """Send a message to a channel"""
    payload = extracted_data
    
    response = requests.post(
        f'{BASE_URL}/channels/{channel_id}/messages',
        headers=HEADERS,
        json=payload
    )
    if response.status_code == 200:
        return response.json()
    else:
        print(f'Error sending message: {response.status_code} - {response.text}')
        return None

def extract_link_after_coords(text):
    """Extract the link that appears after 'click for Coords'"""
    # Pattern to find "click for Coords" followed by a link
    pattern = r'[Cc]lick for [Cc]oords[^\n]*?(https?://[^\s<>"{}|\\^`\[\]]+)'
    match = re.search(pattern, text)
    if match:
        return match.group(1)
    return None

def extract_content_and_link(text):
    """Extract content before 'Click' and the link after it"""
    # Pattern to find everything up to "Click..." and the link
    pattern = r'(.*?)(?:[Cc]lick (?:here )?for (?:[Cc]oords|link).*?)(https?://[^\s<>"{}|\\^`\[\]]+)'
    match = re.search(pattern, text, re.DOTALL)
    
    if match:
        # Get the content before "Click"
        before_text = match.group(1).strip()
        # Get the link
        link = match.group(2)
        
        # Remove trailing ) from the link if present
        link = link.rstrip(')')
        
        # Remove all newlines from before_text
        before_text = before_text.replace('\n', ' ').strip()
        before_text = before_text.replace('[',' ').strip()
        
        # Return formatted content with link in angle brackets
        if before_text:
            return f'{before_text} <{link}>'
        else:
            return f'<{link}>'
    
    return text

def has_time_in_range(text):
    """Check if text contains a time between 14:00 and 17:00"""
    # Pattern to match times in format HH:MM or H:MM
    time_pattern = r'\b(\d{1,2}):(\d{2})\b'
    matches = re.findall(time_pattern, text)
    
    for hour_str, minute_str in matches:
        hour = int(hour_str)
        minute = int(minute_str)
        
        # Check if time is between 14:00 (2:00 PM) and 17:00 (5:00 PM)
        if 14 <= hour <= 17:
            # If it's 17:00 exactly, that's still in range
            if hour == 17 and minute == 0:
                return True
            # For 14:xx, 15:xx, 16:xx, all are valid
            if hour < 17:
                return True
    
    return False


def main():
    print('Starting Discord message tail...')
    
    # Check access to source channel
    source_channel = get_channel_info(SOURCE_CHANNEL_ID)
    
    if source_channel:
        print(f'✓ Connected to channel: #{source_channel["name"]} (ID: {source_channel["id"]})')
    else:
        print(f'✗ Could not access channel with ID: {SOURCE_CHANNEL_ID}')
        return
    
    print('\nTailing messages... (Press Ctrl+C to stop)\n')
    
    last_message_id = None
    
    try:
        while True:
            # Get the most recent message
            messages = get_messages(SOURCE_CHANNEL_ID, limit=1)
            
            if messages and len(messages) > 0:
                latest_message = messages[0]
                
                # Check if this is a new message
                if last_message_id is None:
                    last_message_id = latest_message['id']
                    print(f'[{latest_message["timestamp"]}] Monitoring started')
                elif latest_message['id'] != last_message_id:
                    last_message_id = latest_message['id']
                    
                    # Print the entire JSON object
                    print(f'\n{"="*80}')
                    print(f'RAW MESSAGE JSON:')
                    print(json.dumps(latest_message, indent=2))
                    print(f'{"="*80}\n')
                    
                    # Extract content and embed descriptions
                    message_content = latest_message.get('content', '')
                    embed_descriptions = []
                    
                    # Extract all embed descriptions if embeds exist
                    if 'embeds' in latest_message and latest_message['embeds']:
                        for embed in latest_message['embeds']:
                            description = embed.get('description', '')
                            if description:
                                embed_descriptions.append(description)
                    
                    # Combine content with embed descriptions
                    combined_content = message_content
                    if embed_descriptions:
                        if combined_content:
                            combined_content += '\n\n' + '\n\n'.join(embed_descriptions)
                        else:
                            combined_content = '\n\n'.join(embed_descriptions)
                    
                    # Extract content before "Click" and format the link
                    formatted_content = extract_content_and_link(combined_content)
                    
                    # Check if message contains time in range 14:00 to 17:00
                    if not has_time_in_range(combined_content):
                        print('⏰ Message does not contain time between 14:00-17:00, skipping...')
                        print(f'{"="*80}\n')
                        continue
                    
                    # Check if message contains any of the filtered pokemon names (if filter is enabled)
                    if POKEMON_FILTER:
                        pokemon_found = any(pokemon in combined_content for pokemon in POKEMON_FILTER)
                        if not pokemon_found:
                            print(f'🔍 Message does not contain any of: {", ".join(POKEMON_FILTER)}, skipping...')
                            print(f'{"="*80}\n')
                            continue
                    
                    # Create the data to send
                    extracted_data = {
                        'content': formatted_content if formatted_content else '*[Empty message]*'
                    }
                    
                    # Print the extracted data
                    print(f'EXTRACTED DATA:')
                    print(json.dumps(extracted_data, indent=2))
                    print(f'{"="*80}\n')
                    send_message(TARGET_CHANNEL_ID, extracted_data=extracted_data)
                    
                    # Get message details
                    author = latest_message["author"]["username"]
                    timestamp = latest_message["timestamp"]
                    message_content = latest_message.get('content', '').strip()
                    has_attachments = len(latest_message.get('attachments', [])) > 0
                    
                    # Print the message in tail format
                    print(f'[{timestamp}] {author}:')
                    if message_content:
                        print(f'  {message_content}')
                    
                    # Print attachments if any
                    if has_attachments:
                        print(f'  📎 Attachments:')
                        for attachment in latest_message['attachments']:
                            print(f'    - {attachment["filename"]}: {attachment["url"]}')

          
            
            # Wait before checking again (Discord rate limit: ~1 request per second)
            time.sleep(2)
            
    except KeyboardInterrupt:
        print('\n\nStopped tailing messages.')

if __name__ == "__main__":
    main()
