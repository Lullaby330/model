from pyrogram import Client, filters
from config import OWNER_ID
from settings import settings

owner_only = filters.private & filters.user(OWNER_ID)


def _parse_id(message):
    """ID from the argument, or from a replied-to user."""
    if message.reply_to_message and message.reply_to_message.from_user:
        return message.reply_to_message.from_user.id
    if len(message.command) == 2 and message.command[1].lstrip("-").isdigit():
        return int(message.command[1])
    return None


@Client.on_message(owner_only & filters.command("settings"))
async def show_settings(client, message):
    await message.reply(
        f"<b>Force sub:</b> <code>{settings.force_sub or 'disabled'}</code>\n"
        f"<b>DB channel:</b> <code>{settings.channel_id}</code>\n"
        f"<b>Admins:</b> {len(settings.admins)}\n\n"
        "/admins, /addadmin, /deladmin\n"
        "/setforcesub &lt;id|0&gt;, /setdbchannel &lt;id&gt;"
    )


@Client.on_message(owner_only & filters.command("admins"))
async def list_admins(client, message):
    await message.reply("<b>Admins:</b>\n" + "\n".join(f"<code>{a}</code>" for a in sorted(settings.admins)))


@Client.on_message(owner_only & filters.command("addadmin"))
async def add_admin(client, message):
    uid = _parse_id(message)
    if uid is None:
        return await message.reply("Usage: /addadmin &lt;user_id&gt; (or reply to a user)")
    settings.add_admin(uid)
    await message.reply(f"Added admin <code>{uid}</code>")


@Client.on_message(owner_only & filters.command("deladmin"))
async def del_admin(client, message):
    uid = _parse_id(message)
    if uid is None:
        return await message.reply("Usage: /deladmin &lt;user_id&gt; (or reply to a user)")
    ok = settings.del_admin(uid)
    await message.reply(f"Removed <code>{uid}</code>" if ok else "Not an admin, or that's the owner (can't be removed).")


@Client.on_message(owner_only & filters.command("setforcesub"))
async def set_forcesub(client, message):
    if len(message.command) != 2 or not message.command[1].lstrip("-").isdigit():
        return await message.reply("Usage: /setforcesub &lt;channel_id&gt; (0 = disable)")
    cid = int(message.command[1])
    if cid == 0:
        settings.set_force_sub(0)
        client.invitelink = None
        return await message.reply("Force sub disabled.")
    try:
        chat = await client.get_chat(cid)
        link = chat.invite_link or await client.export_chat_invite_link(cid)
    except Exception as e:
        return await message.reply(
            f"Can't use that channel: <code>{e}</code>\n"
            "Make sure the bot is admin there with the <b>Invite Users via Link</b> permission."
        )
    client.invitelink = link
    settings.set_force_sub(cid)
    await message.reply(f"Force sub set to <code>{cid}</code>")


@Client.on_message(owner_only & filters.command("setdbchannel"))
async def set_dbchannel(client, message):
    if len(message.command) != 2 or not message.command[1].lstrip("-").isdigit():
        return await message.reply("Usage: /setdbchannel &lt;channel_id&gt;")
    cid = int(message.command[1])
    try:
        chat = await client.get_chat(cid)
        test = await client.send_message(chat.id, "Test Message")
        await test.delete()
    except Exception as e:
        return await message.reply(f"Bot can't post in that channel: <code>{e}</code>")
    client.db_channel = chat
    settings.set_channel(cid)
    await message.reply(
        f"DB channel set to <code>{cid}</code>.\n\n"
        "⚠️ Links created before this change will stop working."
    )
