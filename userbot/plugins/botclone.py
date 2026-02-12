import logging
import os

import aiohttp
from pyrogram import Client, filters
from pyrogram.errors import PeerIdInvalid
from pyrogram.errors.exceptions.bad_request_400 import (
    AccessTokenExpired,
    AccessTokenInvalid,
)
from pyrogram.types import BotCommand

from config import API_HASH, API_ID, OWNER_ID
from logger import LOGS

from ..core import bot
from ..database.token_users import (
    check_cloned,
    del_all_bot_information,
    del_bot_information,
    get_bot_information,
    save_bot_information,
    save_clonebot_owner,
)

BASE = "https://batbin.me/"


async def post(url: str, *args, **kwargs):
    async with aiohttp.ClientSession() as session:
        async with session.post(url, *args, **kwargs) as resp:
            try:
                data = await resp.json()
            except Exception:
                data = await resp.text()
        return data


async def VIPbin(text):
    resp = await post(f"{BASE}api/v2/paste", data=text)
    if not resp["success"]:
        return
    link = BASE + resp["message"]
    return link


@Client.on_message(filters.command(["clone"]))
async def clone_txt(client, message):
    ok = get_bot_information()
    if len(ok) > 4:
        await message.reply_text(
            "Already 5 bot cloned, contact @LegendDevs to own your bot"
        )
    if len(message.command) > 1:
        bot_token = message.text.split(" ")[1].strip()
        LOGS.info(f"Cloning bot with token: {bot_token}")
        if not bot_token:
            await message.reply_text("Please provide a bot token.")
            return
        mi = await message.reply_text("Please wait while I check the bot token.")
        try:
            ai = Client(
                bot_token.split(":")[0],
                API_ID,
                API_HASH,
                bot_token=bot_token,
                plugins=dict(root="userbot/plugins/"),
            )
            await ai.start()
            my_bot = await ai.get_me()
            my_bot_id = my_bot.id
            user_id = message.from_user.id
            save_clonebot_owner(my_bot_id, user_id)
            await ai.set_bot_commands(
                [
                    BotCommand("start", "Start the bot"),
                    BotCommand("clone", "Clone a bot using its token"),
                    BotCommand("delclone", "Delete a cloned bot using its token"),
                    BotCommand("cloned", "List all cloned bots"),
                ]
            )
        except (AccessTokenExpired, AccessTokenInvalid):
            await mi.edit_text("**Invalid bot token. Please provide a valid one.**")
            return

        except Exception as e:
            if "database is locked" in str(e).lower():
                await mi.edit_text("**🤖 Your bot is already cloned ✅**")
                return
            LOGS.error(f"Error while starting bot: {e}")
            await mi.edit_text(
                f"**⚠️ Error:**\n\n<code>{e}</code>\n\n**Forward this message to @LegendDevs for assistance**"
            )
            cloned_bot = check_cloned(bot_token)
            if cloned_bot:
                await mi.edit_text("**🤖 Your bot is already cloned ✅**")
                return

        await mi.edit_text(
            "**Cloning process started. Please wait for the bot to start.**"
        )

        save_bot_information(
            bot_id=my_bot.id,
            user_id=user_id,
            name=my_bot.first_name,
            token=bot_token,
            username=my_bot.username,
        )
        details = f"**Bot ID:** `{my_bot.id}`\n**Bot Name:** {my_bot.first_name}\n**Bot Username:** @{my_bot.username}\n**Bot Token:** `{bot_token}`"
        try:
            await client.send_message(
                int(OWNER_ID),
                f"**#New_Clone**\n\n**Bot:- @{my_bot.username}**\n\n**Details:-**\n{details}",
            )

            await mi.edit_text(
                f"**Bot @{my_bot.username} has been successfully cloned and started ✅.**\n**Remove clone by :- /delclone**"
            )
        except PeerIdInvalid:
            await mi.edit_text(
                f"**Your bot successfully cloned👍**\n**You can check by /cloned**\n\n**But please start me (@{client.username}) From owner id**"
            )

        except BaseException as e:
            logging.exception("Error while cloning bot.")
            await mi.edit_text(
                f"⚠️ <b>Error:</b>\n\n<code>{e}</code>\n\n**Forward this message to @LegendDevs for assistance**"
            )
    else:
        await message.reply_text(
            "**Provide Bot token after /clone Command from @Botfather.**\n\n**Example:** `/clone Bot token paste here`"
        )


@bot.on_message(filters.command("cloned"))
async def list_cloned_bots(client, message):
    try:
        cloned_bots = get_bot_information()
        if len(cloned_bots) == 0:
            await message.reply_text("No bots have been cloned yet.")
            return
        total_clones = len(cloned_bots)
        text = f"**Total Cloned Bots:** {total_clones}\n\n"
        for key, bot_data in cloned_bots.items():
            text += f"**Bot ID:** `{key}`\n"
            text += f"**Bot Name:** {bot_data['name']}\n"
            text += f"**Bot Username:** @{bot_data['username']}\n\n"

        if len(text) > 4096:
            paste_url = await VIPbin(text)
            await message.reply(f"**Check Out All Cloned Bot List👇👇**\n\n{paste_url}")
            return
        await message.reply_text(text)
    except Exception:

        await message.reply_text("**An error occurred while listing cloned bots.**")


@bot.on_message(filters.command(["delclone"]))
async def delete_cloned_bot(client, message):
    try:
        if len(message.command) < 2:
            await message.reply_text(
                "**Provide Bot Token after /delclone Command from @Botfather.**\n\n**Example:** `/delclone bot token paste here`"
            )
            return

        bot_token = message.text.split(" ", 1)[1].strip()
        ok = await message.reply_text("**Checking the bot token...**")
        cloned_bots = get_bot_information()
        for key, bot in cloned_bots.items():
            if bot.get("token").strip() == bot_token:
                my_bot_id = key
                break
            else:
                await ok.edit_text(
                    "**⚠️ The provided bot token is not in the cloned list.**"
                )
                return
        await ok.edit_text("**Deleting the cloned bot...**")
        del_bot_information(my_bot_id)
        session_file = f"gateway/{bot_token.strip().split(':')[0]}.session"
        session_file2 = f"gateway/{bot_token.strip().split(':')[0]}.session-journal"
        try:
            if os.path.exists(session_file):
                os.remove(session_file)
        except Exception as file_err:
            LOGS.error(f"Failed to remove session file {session_file}: {file_err}")
        try:
            if os.path.exists(session_file2):
                os.remove(session_file2)
        except Exception as file_err:
            LOGS.error(f"Failed to remove session file {session_file2}: {file_err}")
        await ok.edit_text(
            f"**🤖 your cloned bot has been removed from my database ✅**\n**🔄 Kindly revoke your bot token from @botfather otherwise your bot will stop when @{client.username} will restart ☠️**"
        )
    except Exception as e:
        await message.reply_text(
            f"**An error occurred while deleting the cloned bot:** {e}"
        )
        logging.exception(e)


@bot.on_message(filters.command("delallclone") & filters.user(OWNER_ID))
async def delete_all_cloned_bots(client, message):
    try:
        a = await message.reply_text("**Deleting all cloned bots...**")
        del_all_bot_information()
        await a.edit_text("**All cloned bots have been deleted successfully ✅**")
    except Exception as e:
        await a.edit_text(f"**An error occurred while deleting all cloned bots.** {e}")
        logging.exception(e)


@bot.on_message(filters.command(["token"]) & filters.user(OWNER_ID))
async def get_bot_token(client, message):
    if len(message.command) > 1:
        bot_username = message.text.split()[1].strip("@")
        ok = get_bot_information()
        if not ok:
            await message.reply_text("**No bots have been cloned yet.**")
            return
        # Find the bot with the given username

        for bot_data in ok.values():
            if bot_data.get("username") == bot_username:
                cloned_bot = bot_data
                break
        else:
            cloned_bot = None

        if cloned_bot:
            bot_token = cloned_bot.get("token")
            await message.reply_text(
                f"**Bot Username:** @{bot_username}\n**Bot Token:** `{bot_token}`"
            )
        else:
            await message.reply_text(f"**No bot found with username @{bot_username}.**")
    else:
        await message.reply_text(
            "**Please provide a bot username after /token command.**\n\n**Example:** `/token @bot_username`"
        )
