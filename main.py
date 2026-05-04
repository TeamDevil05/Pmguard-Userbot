from telethon import TelegramClient, events
from telethon.tl.functions.contacts import BlockRequest, UnblockRequest
from telethon.sessions import StringSession
import os
import asyncio
import threading
from flask import Flask

# --- CONFIGURATION (Loading from Environment Variables) ---
API_ID = int(os.getenv("API_ID", 0))
API_HASH = os.getenv("API_HASH", "")
SESSION_STR = os.getenv("SESSION_STR", "")

PM_GUARD_TEXT = "Hᴇʟʟᴏ! Mᴀɪɴ ᴀʙʜɪ ᴀᴠᴀɪʟᴀʙʟᴇ ɴᴀʜɪ ʜᴏᴏɴ. Yᴇ ᴇᴋ Aᴜᴛᴏᴍᴀᴛᴇᴅ PM Gᴜᴀʀᴅ ʜᴀɪ. Bɪɴᴀ ᴘᴇʀᴍɪssɪᴏɴ ᴋᴇ ᴍsɢ ɴᴀ ᴋᴀʀᴇɪɴ, ᴡᴀʀɴᴀ ᴀᴀᴘ ʙʟᴏᴄᴋ ʜᴏ Jᴀʏᴇɴɢᴇ.."
PM_GUARD_PIC = "https://files.catbox.moe/bqe7qh.jpg"
INLINE_NAME = "⎯⎯‌꯭𝆺꯭𝅥 𝐃𝐞𝐯𝐢𝐥 ‌𝆺꯭𝅥🌷"
REDIRECT_URL = "t.me/alpha_Monu"

# Flask setup for Vercel health check
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is Running Successfully!"

# Client Initialization
client = TelegramClient(StringSession(SESSION_STR), API_ID, API_HASH)
approved_users = set()
spam_count = {}

# --- PM GUARD FEATURE ---
@client.on(events.NewMessage(incoming=True, func=lambda e: e.is_private))
async def pm_guard(event):
    sender = await event.get_sender()
    if not sender: return
    sender_id = event.sender_id
    me = await client.get_me()
    if sender_id == me.id or sender.bot: return

    if sender_id not in approved_users:
        count = spam_count.get(sender_id, 0) + 1
        spam_count[sender_id] = count
        if count >= 20:
            await event.reply("Aᴀᴘɴᴇ 𝟸𝟶 ʙᴀᴀʀ ᴍsɢ ᴋᴀʀᴋᴇ ʟɪᴍɪᴛ ᴄʀᴏss ᴋᴀʀ ᴅɪ ʜᴀɪ. Aʙ ᴀᴀᴘ ʙʟᴏᴄᴋ ʜᴏ ʀᴀʜᴇ ʜᴀɪɴ.")
            await client(BlockRequest(sender_id))
            spam_count[sender_id] = 0
        else:
            warn_msg = f"{PM_GUARD_TEXT}\n\n**⚠️ 𝗪𝗮𝗿𝗻𝗶𝗻𝗴:** {count}/20\n\n[{INLINE_NAME}]({REDIRECT_URL})"
            await client.send_file(event.chat_id, PM_GUARD_PIC, caption=warn_msg, link_preview=False)

# --- ADMIN COMMANDS ---
@client.on(events.NewMessage(outgoing=True, pattern=r'^\.(a|approve|da|disapprove|b|block|un|unblock)'))
async def handler(event):
    cmd = event.pattern_match.group(1)
    user_id = (await event.get_reply_message()).sender_id if event.is_reply else event.chat_id
    if cmd in ['a', 'approve']:
        approved_users.add(user_id)
        spam_count[user_id] = 0
        await event.edit("✅ **𝐔𝐬𝐞𝐫 𝐀𝐩𝐩𝐫𝐨𝐯𝐞𝐝.**")
    elif cmd in ['da', 'disapprove']:
        if user_id in approved_users: approved_users.remove(user_id)
        await event.edit("❌ **𝐔𝐬𝐞𝐫 𝐃𝐢𝐬𝐚𝐩𝐩𝐫𝐨𝐯𝐞𝐝.**")
    elif cmd in ['b', 'block']:
        await client(BlockRequest(user_id))
        await event.edit("🚫 **𝐔𝐬𝐞𝐫 𝐁𝐥𝐨𝐜𝐤𝐞𝐝.**")
    elif cmd in ['un', 'unblock']:
        await client(UnblockRequest(user_id))
        await event.edit("🔓 **𝐔𝐬𝐞𝐫 𝐔𝐧𝐛𝐥𝐨𝐜𝐤𝐞𝐝.**")

# --- SELF MEDIA SAVER FEATURE ---
@client.on(events.NewMessage(outgoing=True))
async def self_media(event):
    triggers = [".op", "wow", "super", "😋🥰", "😋😍"]
    if event.text in triggers:
        if not event.is_reply: return
        replied = await event.get_reply_message()
        if not (replied.photo or replied.video or replied.document): return
        await event.edit("`Saving to Cloud...`")
        try:
            location = await client.download_media(replied)
            await client.send_file("me", location, caption=f"**Saved Secret Media**\nFrom Chat: `{event.chat_id}`")
            if os.path.exists(location): os.remove(location)
            await event.delete()
        except Exception as e:
            await event.edit(f"Error: `{e}`")

def run_telethon():
    if not SESSION_STR or not API_ID:
        print("Error: Variables missing!")
        return
    client.start()
    client.run_until_disconnected()

if __name__ == "__main__":
    threading.Thread(target=run_telethon).start()
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)))
  
