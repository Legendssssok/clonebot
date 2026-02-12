from pyrogram import Client, filters

from pyrogram.types import ChatJoinRequest, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.enums import ChatMemberStatus

@Client.on_message(filters.command("approve", prefixes="/"))
async def approve_command_handler(client: Client, message):
    chat_id = message.chat.id
    user_id = message.command[1] if len(message.command) > 1 else None
    if not user_id:
        await message.reply_text("Please provide a user ID/username to approve.")
        return
    if user_id.isdigit():
        user_id = int(user_id)
    elif user_id.startswith("@"):
        user_id = user_id[1:]  # Remove the '@' from the username
    else:
        await message.reply_text("Invalid user ID/username. Please provide a valid user ID or username.")
        return
    user_id = await client.resolve_peer(user_id)
    try:
        await client.get_users(user_id)
        await client.approve_chat_join_request(chat_id, user_id)
        await message.reply_to_message.reply_text(f"Approved ✅ by {user_id}")
    except ValueError:
        await message.reply_text("Invalid user ID. Please provide a numeric user ID.")
        return
    except Exception as e:
        await message.reply_text(f"An error occurred: {e}")


@Client.on_message(filters.command("decline", prefixes="/"))
async def decline_command_handler(client: Client, message):
    chat_id = message.chat.id
    user_id = message.command[1] if len(message.command) > 1 else None
    if not user_id:
        await message.reply_text("Please provide a user ID/username to decline.")
        return
    if user_id.isdigit():
        user_id = int(user_id)
    elif user_id.startswith("@"):
        user_id = user_id[1:]  # Remove the '@' from the username
    else:
        await message.reply_text("Invalid user ID/username. Please provide a valid user ID or username.")
        return
    user_id = await client.resolve_peer(user_id)
    try:
        await client.get_users(user_id)
        await client.decline_chat_join_request(chat_id, user_id)
        await message.reply_to_message.reply_text(f"Declined ❌ by {user_id}")
    except ValueError:
        await message.reply_text("Invalid user ID. Please provide a numeric user ID.")
        return
    except Exception as e:
        await message.reply_text(f"An error occurred: {e}")


# वेलकम मैसेज (कस्टमाइज कर लेना)
WELCOME_TEXT = (
    "🎉 वेलकम {first_name}! 🎉\n\n"
    "तुम हमारे कम्युनिटी में शामिल हो गए हो! ❤️\n"
    "यहाँ ढेर सारी मस्ती और जानकारी मिलेगी।\n\n"
    "जरूर चेक करो:\n"
    "• हमारा मुख्य चैनल: @YourMainChannel\n"
    "• सपोर्ट ग्रुप: @YourSupportGroup"
)

# फोटो का URL (Telegram पर अपलोड करके file_id भी यूज कर सकते हो, या डायरेक्ट URL)
WELCOME_PHOTO = "https://graph.org/file/2c3c57d8e472504f73ff8.jpg"   # ← अपना फोटो URL डालो

# बटन में लिंक (optional)
BUTTONS = InlineKeyboardMarkup([
    [
        InlineKeyboardButton("हमारा चैनल 🔥", url="https://t.me/YourMainChannel"),
        InlineKeyboardButton("सपोर्ट ग्रुप 💬", url="https://t.me/YourSupportGroup")
    ],
    [
        InlineKeyboardButton("रूल्स पढ़ो 📜", url="https://telegra.ph/Rules-01-01")
    ]
])

@Client.on_chat_join_request()
async def handle_join_request(client: Client, request: ChatJoinRequest):
    user_id = request.from_user.id
    chat_id = request.chat.id
    try:
        await client.approve_chat_join_request(chat_id, user_id)
        print(f"Approved: {request.from_user.first_name} ({request.from_user.id})")
        welcome_msg = WELCOME_TEXT.format(
            first_name=request.from_user.first_name or request.from_user.username or "User"
            )
        await client.send_photo(
            chat_id=request.from_user.id,
            photo=WELCOME_PHOTO,
            caption=welcome_msg,
            reply_markup=BUTTONS,
            disable_notification=False
            )
    except Exception as e:
        print(f"Error approving join request: {e}")
