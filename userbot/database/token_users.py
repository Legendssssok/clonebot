from .all_db import legend_db


def get_clonebot_owner():
    return legend_db.get_key("CLONEBOT_OWNER") or {}


def save_clonebot_owner(bot_id, user_id):
    ok = get_clonebot_owner()
    try:
        ok[bot_id] = [user_id]
        legend_db.set_key("CLONEBOT_OWNER", ok)
    except Exception:
        legend_db.set_key("CLONEBOT_OWNER", {bot_id: [user_id]})


def get_clone_owner(bot_id):
    ok = get_clonebot_owner()
    return ok.get(bot_id, [None])[0]


def get_bot_information():
    return legend_db.get_key("BOT_INFORMATION") or {}


def check_cloned(bot_token):
    ok = get_bot_information()
    for key, bot in ok.items():
        if bot.get("token") == bot_token:
            return True
    return False


def save_bot_information(bot_id, user_id, name, token, username):
    ok = get_bot_information()
    if bot_id in ok:
        return False
    try:
        ok[bot_id] = {
            "bot_id": bot_id,
            "is_bot": True,
            "user_id": user_id,
            "name": name,
            "token": token,
            "username": username,
        }
        legend_db.set_key("BOT_INFORMATION", ok)

    except ValueError:
        ok


def del_bot_information(bot_id):
    ok = get_bot_information()
    if bot_id in ok:
        del ok[bot_id]
        legend_db.set_key("BOT_INFORMATION", ok)
        return True
    return False


def del_all_bot_information():
    legend_db.set_key("BOT_INFORMATION", {})

