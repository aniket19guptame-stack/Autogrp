import requests, sys

# 🔒 Remote Kill Switch using Pastebin
def check_license():
    try:
        url = "https://pastebin.com/raw/YksSfLHU"  # your Pastebin link
        r = requests.get(url, timeout=5)
        status = r.text.strip().upper()
        if status != "ACTIVE":
            print("❌ This script has been disabled by the creator.")
            sys.exit(0)
    except Exception as e:
        print("⚠️ Could not verify license. Exiting.")
        sys.exit(0)

check_license()

# ────────────────────────────────────────────────
# Rest of your script
from telethon import TelegramClient
from telethon.tl.functions.channels import CreateChannelRequest, TogglePreHistoryHiddenRequest
from telethon.tl.functions.messages import ExportChatInviteRequest
from telethon.errors import FloodWaitError, SessionPasswordNeededError
import asyncio
import random

# Your fixed API credentials
API_ID = 25111234
API_HASH = '19e82b91d17687d4d36f6ad793837db5'

async def main():
    print("=" * 50)
    print("CUSTOMIZABLE PRIVATE GROUP CREATOR")
    print("=" * 50)
    
    # Ask for phone number
    phone = input("Phone number (with country code, e.g., +1234567890): ").strip()
    
    # Ask for custom settings
    base_name = input("Enter base name for groups (e.g., '2025'): ").strip()
    if not base_name:
        base_name = "Group"
    
    start_number = int(input("Enter starting number (e.g., 1): ").strip() or "1")
    
    num_groups = int(input("How many groups do you want to create? (1-50): ").strip() or "1")
    num_groups = max(1, min(50, num_groups))  # Limit to 1-50

    # Ask for delays
    msg_delay = float(input("Enter time gap between messages (in seconds, e.g., 1): ").strip() or "1")
    group_delay = float(input("Enter time gap between creating groups (in seconds, e.g., 5): ").strip() or "5")
    
    # Create client with random session name
    session_name = f"session_{random.randint(1000, 9999)}"
    client = TelegramClient(session_name, API_ID, API_HASH)
    
    await client.start()
    
    # Manual authentication process
    if not await client.is_user_authorized():
        print(f"\nSending verification code to {phone}...")
        await client.send_code_request(phone)
        
        try:
            code = input("Enter the verification code you received: ").strip()
            await client.sign_in(phone, code)
        except SessionPasswordNeededError:
            print("\nTwo-factor authentication required")
            password = input("Enter your 2FA password: ").strip()
            await client.sign_in(password=password)
    
    # Confirm login
    me = await client.get_me()
    print(f"\n✓ Successfully logged in as: {me.first_name}")
    print("=" * 50)
    
    # Messages for the groups
    messages = [
        "🌟 Welcome to our private community!",
        "This is a private group for trusted members.",
        "Feel free to share and discuss here!",
        "We'll keep this space positive and respectful.",
        "Stay tuned for exclusive updates!",
        "Thank you for being part of our community!",
    ]
    
    successful_groups = 0
    group_links = []
    
    for i in range(num_groups):
        group_number = start_number + i
        group_name = f"{base_name} {group_number}"
        
        try:
            print(f"\n--- Creating Group {i+1} of {num_groups}: {group_name} ---")
            
            # Create private supergroup
            result = await client(CreateChannelRequest(
                title=group_name,
                about=f"Private group {group_name} for discussions",
                megagroup=True,
                broadcast=False
            ))
            
            channel = result.chats[0]
            print(f"✓ Private supergroup '{group_name}' created")
            
            # Try to make history visible
            try:
                await client(TogglePreHistoryHiddenRequest(
                    channel=channel,
                    hidden=False  # False means history is VISIBLE
                ))
                print("✓ Group history set to visible")
            except:
                print("Note: History settings unchanged (normal for new groups)")
            
            # Get invite link
            try:
                invite = await client(ExportChatInviteRequest(peer=channel))
                invite_link = invite.link
                print(f"✓ Group invite link: {invite_link}")
            except Exception as e:
                print(f"Could not create invite link: {e}")
                invite_link = "No invite link generated"
            
            # Send messages with user-defined delay
            print("Sending messages to group...")
            for msg_num, message in enumerate(messages, 1):
                try:
                    await client.send_message(entity=channel, message=message)
                    print(f"Message {msg_num}/{len(messages)} sent")
                    await asyncio.sleep(msg_delay)  # user-defined delay
                except Exception as e:
                    print(f"Failed to send message {msg_num}: {e}")
            
            successful_groups += 1
            group_links.append(f"{group_name}: {invite_link}")
            
            print(f"✓ Successfully created {group_name}")
            
        except FloodWaitError as e:
            wait_time = e.seconds
            print(f"Telegram limit reached. Wait {wait_time} seconds")
            break
        except Exception as e:
            print(f"Failed to create group {group_name}: {e}")
        
        # Delay between groups
        if i < num_groups - 1:
            print(f"Waiting {group_delay} seconds before next group...")
            await asyncio.sleep(group_delay)
    
    # Print summary
    print(f"\n{'='*50}")
    print("CREATION SUMMARY")
    print(f"{'='*50}")
    print(f"Base name: {base_name}")
    print(f"Starting number: {start_number}")
    print(f"Attempted: {num_groups} groups")
    print(f"Successful: {successful_groups} groups")
    
    if successful_groups > 0:
        print("\nSuccessfully created these groups:")
        for link in group_links:
            print(f"  • {link}")
    else:
        print("\nNo groups were created successfully.")
    
    # Clean up
    await client.disconnect()
    print(f"\nLogged out of {me.first_name}'s account")
    print("=" * 50)

if __name__ == '__main__':
    print("Starting Custom Group Creator...")
    asyncio.run(main())



