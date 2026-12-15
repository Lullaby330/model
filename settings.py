
import pymongo
from pyrogram import filters
from config import DB_URI, DB_NAME, OWNER_ID
from config import ADMINS as ENV_ADMINS
from config import FORCE_SUB_CHANNEL as ENV_FSUB
from config import CHANNEL_ID as ENV_CHANNEL

_col = pymongo.MongoClient(DB_URI)[DB_NAME]["settings"]


class _Settings:
    def __init__(self):
        doc = _col.find_one({"_id": "main"}) or {}
        self.force_sub = doc.get("force_sub", ENV_FSUB)
        self.channel_id = doc.get("channel_id", ENV_CHANNEL)
        self.admins = set(doc.get("admins", ENV_ADMINS)) | {OWNER_ID}

    def _save(self, **fields):
        _col.update_one({"_id": "main"}, {"$set": fields}, upsert=True)

    def set_force_sub(self, cid: int):
        self.force_sub = cid
        self._save(force_sub=cid)

    def set_channel(self, cid: int):
        self.channel_id = cid
        self._save(channel_id=cid)

    def add_admin(self, uid: int):
        self.admins.add(uid)
        self._save(admins=list(self.admins))

    def del_admin(self, uid: int) -> bool:
        if uid == OWNER_ID or uid not in self.admins:
            return False
        self.admins.discard(uid)
        self._save(admins=list(self.admins))
        return True


settings = _Settings()


async def _is_admin(_, __, m):
    return bool(m.from_user) and m.from_user.id in settings.admins

async def _is_db_channel(_, __, m):
    return bool(m.chat) and m.chat.id == settings.channel_id

admin_filter = filters.create(_is_admin)          # replaces filters.user(ADMINS)
db_channel_filter = filters.create(_is_db_channel)  # replaces filters.chat(CHANNEL_ID)

