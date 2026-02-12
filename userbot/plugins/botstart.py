import asyncio
import random

from pyrogram import Client, filters
from pyrogram.types import Message
from logger import LOGGER


@Client.on_message(filters.command("start", prefixes="/"))
async def start_command_handler(client: Client, message: Message):
    try:
        accha = await message.reply_text("**Starting Bot...**")
        animation_steps = ["⚡ᴅιиg", "⚡ᴅιиg ᴅσиg", "⚡ᴅιиg ᴅσиg ꨄ︎", "⚡sᴛαятɪɴɢ..."]

        for step in animation_steps:
            await accha.edit(f"**__{step}__**")
            await asyncio.sleep(0.01)

        await accha.delete()
        await message.reply_text("**Bot Started Successfully!**")
    except Exception as e:
        LOGGER.error(f"Error in start:- {e}")
