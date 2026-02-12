from pyrogram import Client

from config import API_HASH, API_ID, BOT_TOKEN, OWNER_ID
from ..database.token_users import save_clonebot_owner

class Bot(Client):
    def __init__(self):
        super().__init__(
            name="nexi",
            api_id=API_ID,
            api_hash=API_HASH,
            bot_token=BOT_TOKEN,
            in_memory=True,
            plugins=dict(root="userbot.plugins"),
        )

    async def start(self):
        await super().start()
        self.id = self.me.id
        self.name = self.me.first_name + " " + (self.me.last_name or "")
        self.username = self.me.username
        self.mention = self.me.mention
        save_clonebot_owner(self.id, OWNER_ID)

    async def stop(self):
        await super().stop()


bot = Bot()
