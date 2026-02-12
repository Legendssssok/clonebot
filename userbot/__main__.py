import asyncio
import os

from pyrogram.errors import FloodWait
from pyrogram import idle, Client
from pyrogram.errors.exceptions.bad_request_400 import (
    AccessTokenExpired,
    AccessTokenInvalid,
)
from config import OWNER_ID, API_ID, API_HASH
from logger import LOGGER, LOGS

from userbot.core.botclient import bot
from userbot.database.token_users import del_bot_information, get_bot_information   

async def restart_bots():
    cloned_bots_list = []
    try:
        mi = await bot.send_message(
            int(OWNER_ID), text="**Fetching all cloned bots from the database...**"
        )
        total_clones = get_bot_information()
        if not total_clones:
            LOGS.info("No cloned bots found in the database.")
            await mi.edit_text("No cloned bots found in the database.")

        bot_status = {}
        bot_list_message = "**Cloned Bots List:**\n\n"
        for key, bot_data in total_clones.items():
            bot_status[bot_data["username"]] = "Dead❌"
            bot_list_message += f"@{bot_data['username']} - Dead❌\n"
            cloned_bots_list.append(
                {"token": bot_data["token"], "username": bot_data["username"]}
            )

        total_clones_count = len(cloned_bots_list)
        await mi.edit_text(
            f"{bot_list_message}\n\n**Total Cloned Bots Found:** {total_clones_count}\n\n🔄Starting all cloned bots one by one. Please wait..."
        )

        for bot_data in cloned_bots_list:
            bot_token = bot_data["token"]
            bot_username = bot_data["username"]

            # Update status to Starting
            bot_status[bot_username] = "💡Starting.."
            bot_list_message = "**Cloned Bots List:**\n\n" + "\n".join(
                [f"@{u} - {s}" for u, s in bot_status.items()]
            )
            try:
                await mi.edit_text(
                    f"{bot_list_message}\n\n**Total Cloned Bots Found:** {total_clones_count}\n\n🔄Starting all cloned bots one by one. Please wait..."
                )
            except Exception:
                pass  # Ignore "message not modified" error

            try:
                ai = Client(
                    bot_token.split(":")[0],
                    API_ID,
                    API_HASH,
                    bot_token=bot_token,
                    plugins=dict(root="userbot/plugins"),
                )
                await ai.start()
                bot_status[bot_username] = "✅Started"
            except FloodWait as e:
                LOGS.warning(
                    f"Flood wait for {e.x} seconds while starting bot @{bot_username}. Retrying..."
                )
                bot_status[bot_username] = f"Dead🚧 (FloodWait: {e.x}s)"
            except (AccessTokenExpired, AccessTokenInvalid):
                del_bot_information(int(bot_token.strip().split(":")[0]))
                session_file = f"gateway/{bot_token.strip().split(':')[0]}.session"
                try:
                    if os.path.exists(session_file):
                        os.remove(session_file)
                except Exception as file_err:
                    LOGS.error(
                        f"Failed to remove session file {session_file}: {file_err}"
                    )
                bot_status[bot_username] = "Dead💔 (Invalid/Expired Token)"
            except Exception as e:
                del_bot_information(int(bot_token.strip().split(":")[0]))
                session_file = f"gateway/{bot_token.strip().split(':')[0]}.session"
                try:
                    if os.path.exists(session_file):
                        os.remove(session_file)
                except Exception as file_err:
                    LOGS.error(
                        f"Failed to remove session file {session_file}: {file_err}"
                    )
                bot_status[bot_username] = f"Dead🚧 (Error: {str(e)})"

            # Update message after each bot
            bot_list_message = "**Cloned Bots List:**\n\n" + "\n".join(
                [f"@{u} - {s}" for u, s in bot_status.items()]
            )
            try:
                await mi.edit_text(
                    f"{bot_list_message}\n\n**Total Cloned Bots Found:** {total_clones_count}\n\n🔄Starting all cloned bots one by one. Please wait..."
                )
            except Exception:
                pass  # Ignore "message not modified" error

        await mi.edit_text(
            f"{bot_list_message}\n\n**Total Cloned Bots Found:** {total_clones_count}\n\n**Started all cloned bots ✅**"
        )

    except Exception as e:
        LOGS.exception("Error while restarting all clones.")
        await mi.edit_text(
            f"⚠️ <b>Error:</b>\n\n<code>{e}</code>\n\n**Forward this message to @LegendDevs for assistance**"
        )
    finally:
        if cloned_bots_list:
            cloned_bots_list.clear()


async def restart_bots_with_reconnect():
    try:
        await restart_bots()
    except Exception as ex:
        LOGS.error(f"Error in restarting cloned bots: {ex}, Retrying in 5 seconds...")
        await asyncio.sleep(5)



async def anony_boot():
    try:
        await bot.start()
        LOGGER.info("Bot started successfully!")
    except FloodWait as e:
        wait_time = e.value
        LOGGER.error(f"FloodWait: Waiting for {wait_time} seconds...")
        await asyncio.sleep(wait_time)
        LOGGER.error("Retrying to start the bot...")
        await anony_boot()
    except Exception as ex:
        LOGGER.error(f"Error in Main bot:- {ex}")
        return
    try:
        await bot.send_message(OWNER_ID, f"**{bot.mention} Is started✅**")
    except Exception:
        LOGGER.error(f"@{bot.username} Started, please start the bot from owner id.")


    LOGS.info(f"@{bot.username} Started.")
    await restart_bots_with_reconnect()
    await idle()


if __name__ == "__main__":
    bot.loop.run_until_complete(anony_boot())
    LOGS.info("Stopping userBot...")
