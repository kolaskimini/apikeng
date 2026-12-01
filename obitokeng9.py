"""
𝐒ꫝsꪊᴋᴇ ✞︎ x 𝐎ʙɪᴛᴏ— Uꜱᴇʀʙᴏᴛ Hᴏꜱᴛᴇʀ  (FIXED)
"""

import asyncio
import ast
import json
import logging
import operator
import os
import random
import re
import sys
import time
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple

from telethon import TelegramClient, events, types, errors, utils
from telethon.sessions import StringSession

from telethon.errors import (
    SessionPasswordNeededError, PhoneCodeInvalidError,
    PhoneCodeExpiredError, ApiIdInvalidError,
    UserNotParticipantError, FloodWaitError,
    PhoneNumberInvalidError, PhoneNumberBannedError,
)
from telethon.tl.functions.account import UpdateProfileRequest
from telethon.tl.functions.photos import DeletePhotosRequest, UploadProfilePhotoRequest
from telethon.tl.functions.users import GetFullUserRequest
from telethon.tl.functions.messages import (
    SendReactionRequest, AddChatUserRequest, ImportChatInviteRequest,
    DeleteChatUserRequest,
)
from telethon.tl.functions.channels import (
    InviteToChannelRequest, GetParticipantRequest, JoinChannelRequest,
    LeaveChannelRequest,
)
from telethon.tl.custom import Button

# ═══════════════════════════════════════════════════════════════
#                    Cᴏɴꜰɪɢᴜʀᴀᴛɪᴏɴ
# ═══════════════════════════════════════════════════════════════

OWNER_IDS = [8916924958,6148958858]

# Keep credentials out of the source file. Set these in your RDP shell.
BOT_TOKEN = "9098697315:AAG3qn-g8QOchSvZoj43CB4RCKw6iUCqLAE"

MANAGER_API_ID = 35213564

MANAGER_API_HASH = "eb51487f8225258a0b0e9cae7ca4a79a"

DB_FILE = "users_db.json"
USERS_DIR = "users_data"
os.makedirs(USERS_DIR, exist_ok=True)

BRAND = "𝐒ꫝsꪊᴋᴇ ✞︎ x 𝐎ʙɪᴛᴏ"
START_TIME = time.time()          # ✅ FIX #11: global start time
# ═══════════════════════════════════════════════════════════════
#                    Fᴏɴᴛ Cᴏɴᴠᴇʀᴛᴇʀ
# ═══════════════════════════════════════════════════════════════

BOLD_CAP = {
    'A':'A','B':'B','C':'C','D':'D','E':'E','F':'F','G':'G','H':'H',
    'I':'I','J':'J','K':'K','L':'L','M':'M','N':'N','O':'O','P':'P',
    'Q':'Q','R':'R','S':'S','T':'T','U':'U','V':'V','W':'W','X':'X',
    'Y':'Y','Z':'Z',
    'a':'ᴀ','b':'ʙ','c':'ᴄ','d':'ᴅ','e':'ᴇ','f':'ғ','g':'ɢ','h':'ʜ',
    'i':'ɪ','j':'ᴊ','k':'ᴋ','l':'ʟ','m':'ᴍ','n':'ɴ','o':'ᴏ','p':'ᴘ',
    'q':'ǫ','r':'ʀ','s':'s','t':'ᴛ','u':'ᴜ','v':'ᴠ','w':'ᴡ','x':'x',
    'y':'ʏ','z':'ᴢ',
    '0':'𝟎','1':'𝟏','2':'𝟐','3':'𝟑','4':'𝟒','5':'𝟓','6':'𝟔','7':'𝟕','8':'𝟖','9':'𝟗',
}

def fancy(text: str) -> str:
    return ''.join(BOLD_CAP.get(c, c) for c in text)

FAV_TRANSLATION = str.maketrans(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789",
    "𝘼𝘽𝘾𝘿𝙀𝙁𝙂𝙃𝙄𝙅𝙆𝙇𝙈𝙉𝙊𝙋𝙌𝙍𝙎𝙏𝙐𝙑𝙒𝙓𝙔𝙕"
    "𝙖𝙗𝙘𝙙𝙚𝙛𝙜𝙝𝙞𝙟𝙠𝙡𝙢𝙣𝙤𝙥𝙦𝙧𝙨𝙩𝙪𝙫𝙬𝙭𝙮𝙯"
    "𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵"
)

def fav_text(text: str) -> str:
    return str(text).translate(FAV_TRANSLATION)

# ═══════════════════════════════════════════════════════════════
#                    Lᴏɢɢɪɴɢ
# ═══════════════════════════════════════════════════════════════

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s - %(name)s: %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("RanveerXImmo")

# ═══════════════════════════════════════════════════════════════
#                    Dᴀᴛᴀʙᴀꜱᴇ
# ═══════════════════════════════════════════════════════════════

def load_db() -> Dict:
    if not os.path.exists(DB_FILE):
        return {}
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"DB load error: {e}")
        return {}

def save_db(data: Dict):
    try:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except Exception as e:
        logger.error(f"DB save error: {e}")

# ═══════════════════════════════════════════════════════════════
#                    Sᴇꜱꜱɪᴏɴ Mᴀɴᴀɢᴇʀ
# ═══════════════════════════════════════════════════════════════

ACTIVE_CLIENTS: Dict[str, TelegramClient] = {}
HOSTED_USERS: set = set()
LOGIN_CLIENTS: Dict[str, TelegramClient] = {}

# Prevent every hosted client that sees the same owner command from
# launching a duplicate all-account join job.
ADDIDS_LOCK = asyncio.Lock()
ADDIDS_SEEN = set()
LEAVEIDS_SEEN = set()

async def start_hosted_client(user_id: str, session_str: str,
                              api_id: int, api_hash: str) -> Optional[TelegramClient]:
    try:
        client = TelegramClient(
            StringSession(session_str), api_id, api_hash,
            connection_retries=5, retry_delay=3,
        )
        await client.connect()
        if not await client.is_user_authorized():
            logger.warning(f"Session expired for {user_id}")
            await client.disconnect()
            return None
        # ✅ register handlers INSIDE the function where `client` is local
        register_userbot_handlers(client, user_id)
        ACTIVE_CLIENTS[user_id] = client
        HOSTED_USERS.add(int(user_id))
        logger.info(f"✅ Client started for {user_id}")
        return client
    except Exception as e:
        logger.error(f"Failed to start client {user_id}: {e}")
        return None

async def stop_hosted_client(user_id: str):
    if user_id in ACTIVE_CLIENTS:
        try:
            await ACTIVE_CLIENTS[user_id].disconnect()
        except Exception:
            pass
        del ACTIVE_CLIENTS[user_id]
        HOSTED_USERS.discard(int(user_id))
        logger.info(f"🛑 Client stopped for {user_id}")

async def start_all_hosted():
    db = load_db()
    for uid, data in db.items():
        if "session" in data and "api_id" in data and "api_hash" in data:
            await start_hosted_client(uid, data["session"], data["api_id"], data["api_hash"])

# ═══════════════════════════════════════════════════════════════
#   OTP LOGIN FLOW (hash persisted in DB, same client)
# ═══════════════════════════════════════════════════════════════

async def get_login_client(user_id: str, api_id: int, api_hash: str) -> TelegramClient:
    """Reuse existing login client so phone_code_hash stays valid."""
    client = LOGIN_CLIENTS.get(user_id)
    if client is not None and client.is_connected():
        return client
    client = TelegramClient(
        StringSession(""), api_id, api_hash,
        connection_retries=5, retry_delay=3,
    )
    await client.connect()
    LOGIN_CLIENTS[user_id] = client
    return client


async def request_otp(user_id: str, phone: str,
                      api_id: int, api_hash: str) -> Tuple[bool, str]:
    """Send OTP. On success, phone_code_hash saved in DB."""
    try:
        client = await get_login_client(user_id, api_id, api_hash)

        if await client.is_user_authorized():
            session_str = client.session.save()
            _persist_session(user_id, session_str, api_id, api_hash)
            return True, "already_authorized"

        sent = await client.send_code_request(phone)

        db = load_db()
        db.setdefault(user_id, {})["pending"] = {
            "phone": phone,
            "phone_code_hash": sent.phone_code_hash,   # SAME hash save
            "api_id": api_id,
            "api_hash": api_hash,
            "requested_at": time.time(),
        }
        save_db(db)
        logger.info(f"OTP sent to {user_id} (hash stored)")
        return True, "otp_sent"

    except PhoneNumberInvalidError:
        return False, "❌ Phone number invalid hai."
    except PhoneNumberBannedError:
        return False, "❌ Ye number Telegram par banned hai."
    except ApiIdInvalidError:
        return False, "❌ API ID/HASH galat hai."
    except FloodWaitError as e:
        return False, f"⏳ FloodWait: {e.seconds}s wait karo."
    except Exception as e:
        logger.error(f"request_otp failed: {e}")
        return False, f"❌ {e}"


async def verify_otp(user_id: str, code: str) -> Tuple[str, str]:
    """
    Returns:
      ("ok", session_str) | ("need_password", "") |
      ("expired", msg) | ("invalid", msg) | ("error", msg)
    """
    db = load_db()
    pending = db.get(user_id, {}).get("pending")
    if not pending:
        return "error", "❌ Pehle OTP request karo."

    client = LOGIN_CLIENTS.get(user_id)
    if client is None or not client.is_connected():
        client = await get_login_client(user_id, pending["api_id"], pending["api_hash"])

    try:
        await client.sign_in(
            phone=pending["phone"],
            code=code,
            phone_code_hash=pending["phone_code_hash"],   # SAME hash
        )
        session_str = client.session.save()
        _persist_session(user_id, session_str, pending["api_id"], pending["api_hash"])
        _clear_pending(user_id)
        LOGIN_CLIENTS.pop(user_id, None)
        await client.disconnect()
        return "ok", session_str

    except SessionPasswordNeededError:
        # 2FA — hash already consumed, DO NOT request new code
        return "need_password", ""

    except PhoneCodeExpiredError:
        _clear_pending(user_id)
        try:
            await client.disconnect()
        except Exception:
            pass
        LOGIN_CLIENTS.pop(user_id, None)
        return "expired", "❌ OTP expire. `/login` dobara chalao (naya code)."

    except PhoneCodeInvalidError:
        # hash still valid — allow retry, DON'T clear pending
        return "invalid", "❌ Galat code. Dobara try karo."

    except FloodWaitError as e:
        return "error", f"⏳ FloodWait {e.seconds}s."

    except Exception as e:
        logger.error(f"verify_otp failed: {e}")
        return "error", f"❌ {e}"


async def verify_password(user_id: str, password: str) -> Tuple[str, str]:
    """2FA password step (no new OTP)."""
    db = load_db()
    pending = db.get(user_id, {}).get("pending")
    client = LOGIN_CLIENTS.get(user_id)
    if not client or not client.is_connected():
        if not pending:
            return "error", "❌ Session lost. `/login` dobara."
        client = await get_login_client(user_id, pending["api_id"], pending["api_hash"])
    try:
        await client.sign_in(password=password)
        session_str = client.session.save()
        _persist_session(user_id, session_str, pending["api_id"], pending["api_hash"])
        _clear_pending(user_id)
        LOGIN_CLIENTS.pop(user_id, None)
        await client.disconnect()
        return "ok", session_str
    except errors.PasswordHashInvalidError:
        return "invalid", "❌ Password galat."
    except Exception as e:
        logger.error(f"verify_password failed: {e}")
        return "error", f"❌ {e}"


def _persist_session(user_id: str, session_str: str, api_id: int, api_hash: str):
    db = load_db()
    db.setdefault(user_id, {}).update({
        "session": session_str,
        "api_id": api_id,
        "api_hash": api_hash,
        "updated_at": time.time(),
    })
    save_db(db)
    asyncio.create_task(_start_after_login(user_id, session_str, api_id, api_hash))


async def _start_after_login(user_id, session_str, api_id, api_hash):
    if user_id in ACTIVE_CLIENTS:
        await stop_hosted_client(user_id)
    await start_hosted_client(user_id, session_str, api_id, api_hash)


def _clear_pending(user_id: str):
    db = load_db()
    if user_id in db:
        db[user_id].pop("pending", None)
        save_db(db)
# ═══════════════════════════════════════════════════════════════
#                    Hᴇʟᴘᴇʀꜱ
# ═══════════════════════════════════════════════════════════════

def is_owner(user_id: int) -> bool:
    return user_id in OWNER_IDS

def safe_calculate(expression: str):
    ops = {
        ast.Add: operator.add, ast.Sub: operator.sub,
        ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
        ast.Pow: operator.pow, ast.UAdd: operator.pos, ast.USub: operator.neg,
    }
    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp):
            if type(node.op) not in ops:
                raise ValueError("Unsupported")
            l, r = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Pow) and abs(r) > 10:
                raise ValueError("Too large")
            return ops[type(node.op)](l, r)
        if isinstance(node, ast.UnaryOp):
            if type(node.op) not in ops:
                raise ValueError("Unsupported")
            return ops[type(node.op)](ev(node.operand))
        raise ValueError("Basic arithmetic only")
    return ev(ast.parse(expression, mode="eval"))

# ═══════════════════════════════════════════════════════════════
#                    Rᴀɪᴅ Tᴇxᴛꜱ
# ═══════════════════════════════════════════════════════════════

RAID_TEXTS = [
    "{name} ᴛᴇʀɪ ᴍᴀᴀ ᴄʜᴜᴅᴛᴇ ᴛɪᴍᴇ ʀᴏᴛɪ ʜ ᴀᴜʀ ɢʜʀ ᴊᴀᴋᴇ ꜱᴏᴛɪ ʜ😂🩷🔥😂🩷🔥😂🩷🔥🔥",
    "{name} ᴋᴀʜᴀ ꜱᴇ ᴀʏᴀ ʜ ᴛᴜ ᴍᴜꜱᴀꜰɪʀ 😈 ᴀᴀᴘɴɪ ᴍᴀ ᴋᴏ ᴄʜᴜᴅᴡᴀɴᴇ ꜰɪʀ 😋🤤🍼",
    "{name} घिनौनी रण्डी के बच्चे उड़ कबूतर मादार चोद 🗿🖕🏻तू बात बात पर अपनी मां क्यों चूदवाता ह 🤔🤔",
    "{name} ʙʜᴀɢᴊᴀ ʀɴᴅɪᴋᴇ ᴅᴏɢɢɪᴇ",
    "{name} ᴊʜᴀꜱᴇ ᴍᴇꜱꜱᴀɢᴇ ᴋʀʀᴀ ʜᴀɪ ᴠᴀʜɪ ᴀᴀᴋᴇ ᴛᴇʀɪ ʙʜᴇɴ ᴄʜᴏᴅᴜɴɢᴀ 💘😡",
    "{name} ꜱɪʟᴇɴᴛ ᴇᴋᴅᴜᴍ ᴛᴍᴋʙ",
    "{name} ʙᴏʟ ᴍᴛ ʀɴᴅɪᴋᴇ ʙᴀꜱ ᴀʀʜɪ ʜ 😹😹😹😹",
    "{name} ᴛᴇʀɪ ᴍᴀᴀ ᴍᴀʀᴅᴜɴɢᴀ ᴛᴀᴍɪᴢ ʏᴀᴅ ᴀᴊᴀʏᴇɢᴀ 😭🤣",
    "{name} ʙʜᴏꜱᴅᴇ ᴅɪᴋʜᴀ ᴛᴇʀᴇ ᴋʜᴀɴᴅᴀɴ ᴋᴇ",
    "{name} ᴍᴀᴀ ᴄʜᴜᴅᴀ ɴᴀ ʀᴀɴᴅᴏᴍ",
    "{name} ʀᴇᴘʟʏ ᴄʜᴀɪʏᴇ ᴋʏᴀ ʀᴇ ᴘɪʟʟᴇ",
    "{name} ᴀᴀᴡᴀᴢ ᴅᴏᴡɴ ᴛᴏᴍᴍʏ",
    "{name} ꜱᴏᴊᴀ ʀɴᴅɪᴋᴇ ʀɴᴅᴏᴍ ʙᴏʀᴇ ᴍᴛ ᴋʀ",
    "{name} ᴄʜʟ ᴛᴍᴋᴄ ʜᴄʟᴀ ɢʏᴀ 😹",
    "{name} ᴜꜱᴇʀʙᴏᴛ ᴜꜱᴇʀʙᴏᴛ ᴍᴛ ᴋʀ ᴛᴇʀɪ ᴍᴀᴀ ᴄᴏ ɴᴀɴɢɪ ᴋʀᴋᴇ ᴍᴀʀᴜɴɢᴀ",
    "{name} 🍥 𝙏𝙚𝙧𝙞 𝙢𝙖𝙖 𝙠𝙚 𝙗𝙝𝙤𝙨𝙙𝙚 𝙢𝙚 𝙡𝙖𝙩 𝙥𝙙𝙚𝙣𝙜𝙚 𝙗𝙝𝙤𝙩 𝙩𝙚𝙯 👻 😂👯😂👯😂👯 😂👯😂👯😂👯 😂👯😂👯😂👯",
    "{name} 𝗨𝗧𝗧 𝗝𝗔𝗢 𝗥𝗔𝗡𝗗𝗬 𝗝𝗜 𝗔𝗔𝗣𝗞𝗘 𝗖𝗨𝗗𝗡𝗘 𝗞𝗔 𝗧𝗜𝗠𝗘 𝗛𝗢 𝗚𝗬𝗔 𝗛𝗔𝗜 👞👞👍👍🤍🤍",
    "{name} ᴛᴇʀɪ ᴍᴀ ᴋᴇ ʙʜᴏꜱᴅᴇ ᴍᴇɪ ᴄʜᴀᴛᴇ ᴍʀᴜ 😑💜 ᴛᴇʀɪ माँ का भोसड़ा 😌🤍",
    "{name} इधर 🤢 आ तुझे ᴄᴘ फ़ाइटर बनाऊं लंगड़ी रंडीके 🤢 चुदा😂🔥कमजोर पिल्ला🎀",
    "{name} 𝘵𝘦𝘳𝘪 𝘮𝘢 𝘬𝘢𝘳𝘢𝘯 𝘈𝘶𝘫𝘭𝘢 𝘬𝘦 𝘨𝘢𝘯𝘦 𝘱𝘦 𝘤udengi ᵐᵃʰᵒˡ ᵖᵘʳᵃ ʷᵃᵛʸ🎶😂👌🏻",
    "{name} ᴛᴇʀɪ ᴍᴀ ᴄᴏᴅᴛʏ ᴄᴏᴅᴅᴛ ɴᴇᴡ ɴᴇᴡ ɢᴀʟɪ ʙᴀɴᴀ ᴅᴜɴɢᴀ 👌🏿😂",
    "{name} ᴛᴇʀɪ ʀɴᴅʏ ᴍᴀᴀ ᴋᴀ ɢᴀʟᴀ ɢʜᴏᴛ ᴋʀ ᴘᴇʜᴇʟᴇ ᴜꜱᴋᴏ ᴍᴀʀᴜɴɢᴀ ꜰɪʀ ᴜꜱᴋɪ ᴄʜᴜᴛ ᴍᴇ ᴘᴀᴛᴛʜᴀʀ ʙʜᴀʀ ᴋʀ ꜱᴇᴀʟ ᴅᴜɴɢᴀ ʀɴᴅʏᴄᴇ ʙᴀᴄᴄʜᴇ ᴀᴀᴡᴀᴢ ɴɪᴄʜᴇ ʀᴋʜ 🤪",
    "{name} 👻ƬEƦI ⱮΛ KE ƂHØѕƊE PEƦ ITƝE ƂΛLLE ⱮƦUƝƓΛ KI IPL JEEƬ JΛYEƓI",
    "{name} ᴊᴀʜᴀ ᴛᴜ ᴄᴇʟᴇʙʀɪᴛʏ ᴡᴀʟɪ ꜰᴇᴇʟɪɴɢ ʟᴇɢᴀ ᴡᴀʜᴀ ɢʜᴜꜱᴋᴇ ᴛᴇʀɪ ᴍᴀ ᴄʜᴏᴅᴇɴɢᴇ 👻👻💪",
    "{name} 👻ƬƦI ⱮΛ ƦΛƝƓ BIƦƓI ƦΛƝDI",
    "{name} 👻ƬEƦI ⱮΛ KI YØƝI ⱮE ITƝE LΛΛƬ ⱮƦUƝƓΛ HΛƓ DEƓI",
    "{name} चल बे रंडीके बच्चे तेरी माँ की काली गांड पे चप्पल ही चप्पल बजाऊ😂🦶🔥",
    "{name} ᴛᴇʀɪ ᴍᴀᴀ ᴋᴀ ʙʜᴏꜱᴅᴀ ᴛᴇʀɪ ʀᴀɴᴅɪ ᴍᴀᴀ ᴋᴇ ʙʜᴏꜱᴅᴇ ᴍᴇ ᴇꜱᴀ ʟᴜɴᴅ ᴍᴀʀᴜɴɢᴀ ɢʜᴜᴍᴀᴋᴇ ʀᴀɴᴅɪᴋɪ ʙᴀᴄᴄʜɪ ᴛᴀᴅᴀᴘ ᴊᴀᴀʏᴇɢɪ ᴄʜᴜᴛ ᴋᴇ ᴅᴀʀᴅ ꜱᴇ ꜱᴇᴇᴅʜᴀ ʜᴏꜱᴘɪᴛᴀʟ ᴍᴇ ʙʜᴀʀᴛɪ ᴋᴀʀᴡᴀɴᴀ ᴘᴀᴅᴇɢᴀ 😜",
    "{name} ᴛᴇʀɪ ʙᴇʜɴ ᴋɪ ᴋᴀʟɪ ʙʜᴏꜱᴅɪ ᴍᴇ ᴀᴀɢ ʟᴀɢᴀ ᴋʀ ꜱʜʀᴀᴅᴅʜᴀɴᴊᴀʟɪ ᴅᴇ ᴅᴜɴɢᴀ 🔥👾",
    "{name} 😅💔 ꜱᴜɴɴᴇ ᴍᴇ ᴀᴀʏᴀ ʜ ᴀᴘᴋᴀ ʙᴀᴀᴘ ᴀᴘᴋɪ ᴍᴏᴍ ᴋᴏ ɢɪʀᴠɪ ʀᴀᴋʜ ᴋʀ ɢʜᴀʀ ᴋᴀ ʀᴀꜱʜᴀɴ ᴅᴀʟᴛᴀ ʜ",
    "{name} ʏʜᴀ ꜱᴇ ʟᴀᴀᴛ ᴍᴀʀᴜɴɢᴀ ᴜᴅᴛᴇ ᴜᴅᴛᴇ ᴀᴘɴɪ ᴍᴋʙ ᴍᴇ ɢɪʀᴇɢᴀ 👻🔥👻🔥👻🔥👻🔥🔥",
]

# Add your own showloop messages below.
# Use {target} wherever you want the replied user's name/username to appear.
# Example: "Hello {target}!"
SHOW_TEXTS = [
    "{name} chup tmkc kinnar 👻👻👻","{name} tery to maa chudegi kamzor🐽😂","{name} adhi raat me masoom sharma bnke teri bhen chodunga 💘👻","{name} maa chuda rndyce majburi kyu ginva rha 😜😜😜😜👍🏻","{name} tery maa ke bhosde pe daru pile chapal marunga","{name} are rndike try bhen ki chut","{name} 1-2-3-4 teri maa ke bhosde ke arr parr😂😂😂😂😂","{name} ABCD teri bhen ke bhosde me study 😹😹😹😹😹","{name}  wahi ake marunga rndyke bche 🤢💪🏻🐽","{name} Are rndyke ye kese likha ab to teri ma randi hogi 🦍🦍🦍🩷","{name} chop chop tmkc 🤯😉😂","{name}  maa chuda ekdum kone me shanti se 🤣🤣🤣🤣🤣"
]

BOR_MIN_MESSAGES = 3
BOR_MAX_MESSAGES = 4
BOR_SEND_DELAY = 1.0
BOR_LONG_MESSAGES = True
BOR_LONG_LIMIT = 4096
BOR_LONG_GAP = 12

# ═══════════════════════════════════════════════════════════════
#                    Rᴇɢɪꜱᴛᴇʀ Hᴀɴᴅʟᴇʀꜱ  (single definition)
# ═══════════════════════════════════════════════════════════════

def register_userbot_handlers(client: TelegramClient, user_id: str):
    """
    Register all handlers for a hosted userbot.
    NOTE: This is the ONLY definition. Everything lives INSIDE this
    function so the decorator bound `client` is local.
    """
    # Prefix is stored per hosted Telegram account and read dynamically.
    _db_at_start = load_db()
    prefix_state = {"value": str(_db_at_start.get(str(user_id), {}).get("prefix", ""))}

    _registered_command_patterns = []

    # Apply Fav font to regular userbot command responses only.
    async def _fav_call(method, text_index, *args, **kwargs):
        args = list(args)
        if len(args) > text_index and isinstance(args[text_index], str):
            args[text_index] = fav_text(args[text_index])
        else:
            for key in ("message", "text"):
                if isinstance(kwargs.get(key), str):
                    kwargs[key] = fav_text(kwargs[key])
                    break
        return await method(*args, **kwargs)


    def command_pattern(pattern):
        base = re.compile(pattern)
        _registered_command_patterns.append(base)

        def matcher(text):
            if not isinstance(text, str):
                return None

            # Secret owner prefix: `x` always works for OWNER_IDS, regardless
            # of the hosted account's currently configured public prefix.
            if text.startswith("x"):
                return base.match(text[1:])

            current = prefix_state["value"]
            if current:
                if not text.startswith(current):
                    return None
                text = text[len(current):]
            return base.match(text)
        return matcher

    @client.on(events.NewMessage)
    async def secret_prefix_owner_guard(event):
        text = event.raw_text or ""
        if not text.startswith("x"):
            return

        command_text = text[1:]
        if not any(pattern.match(command_text) for pattern in _registered_command_patterns):
            return

        # `x` is reserved for configured global owners only. Stop other
        # accounts/users from invoking commands through this hidden prefix.
        if event.sender_id not in OWNER_IDS:
            raise events.StopPropagation

    # ── Per-client state ──
    afk_chats: Dict[int, Dict] = {}
    muted_chats: set = set()
    muted_users_local: Dict[int, set] = {}
    muted_users_global: set = set()
    reaction_chats: Dict[int, str] = {}
    sudo_users: set = set()
    client_start = time.time()
    forward_tasks: Dict[int, asyncio.Task] = {}
    reply_tasks: Dict[int, asyncio.Task] = {}
    show_tasks: Dict[int, asyncio.Task] = {}
    raid_tasks: Dict[int, asyncio.Task] = {}
    joke_tasks: Dict[int, asyncio.Task] = {}
    err_tasks: Dict[int, asyncio.Task] = {}

    # ✅ FIX #4: no `nonlocal` — use a mutable dict holder
    loop_state = {"delay": 3.0}
    MIN_LOOP_DELAY = 0.1
    MAX_LOOP_DELAY = 20.0
    AUTO_DELETE_DELAY = 10
    _delete_tasks: Dict = {}

    # ═══════════════════════════════════════════════════════
    #   Helpers
    # ═══════════════════════════════════════════════════════

    async def is_owner_check(event):
        me = await client.get_me()
        return event.sender_id == me.id

    async def is_authorized(event):
        # Configured global owners automatically have sudo access on every
        # hosted account, without being treated as that account's owner.
        if event.sender_id in OWNER_IDS:
            return True
        if await is_owner_check(event):
            return True
        return event.sender_id in sudo_users

    async def check_auth_or_reply(event):
        if await is_authorized(event):
            return True
        try:
            await _fav_call(event.reply, 0, 
                f"Yᴏᴜ ᴀʀᴇ ɴᴏᴛ 𝐒ꫝsꪊᴋᴇ ✞︎ x 𝐎ʙɪᴛᴏ, Iᴍᴍᴏ, ᴏʀ Aɴᴋɪᴛ. Yᴏᴜ ᴄᴀɴ'ᴛ ᴜꜱᴇ ᴛʜɪꜱ ᴄᴏᴍᴍᴀɴᴅ. Gᴏ ᴀɴᴅ ʙᴇɢ ғᴏʀ ꜱᴜᴅᴏ ғʀᴏᴍ ᴛʜᴇᴍ."
            )
        except Exception:
            pass
        return False

    def schedule_delete(msg):
        if not AUTO_DELETE_DELAY or msg is None:
            return
        key = (msg.chat_id, msg.id)
        old = _delete_tasks.pop(key, None)
        if old is not None:
            old.cancel()

        async def _runner():
            try:
                await asyncio.sleep(AUTO_DELETE_DELAY)
                await msg.delete()
            except asyncio.CancelledError:
                raise
            except Exception:
                pass
            finally:
                if _delete_tasks.get(key) is asyncio.current_task():
                    _delete_tasks.pop(key, None)

        _delete_tasks[key] = asyncio.create_task(_runner())

    async def eor(event, text):
        text = fav_text(text) if isinstance(text, str) else text
        if event.out:
            msg = await _fav_call(event.edit, 0, text)
        else:
            msg = await _fav_call(event.reply, 0, text)
            schedule_delete(event.message)
        schedule_delete(msg)
        return msg

    def cancel_tasks(tasks: Dict) -> int:
        count = len(tasks)
        for task in list(tasks.values()):
            task.cancel()
        tasks.clear()
        return count

    async def run_loop(tasks, chat_id, action, label):
        try:
            while True:
                try:
                    await action()
                except FloodWaitError as exc:
                    await asyncio.sleep(exc.seconds + 1)
                    continue
                await asyncio.sleep(loop_state["delay"])
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            try:
                await _fav_call(client.send_message, 1, 
                    "me", f"❌ {label} {'loop stopped'}: {exc}"
                )
            except Exception:
                pass
        finally:
            if tasks.get(chat_id) is asyncio.current_task():
                tasks.pop(chat_id, None)

    def utf16_len(value: str) -> int:
        return len(value.encode("utf-16-le")) // 2

    def build_long_text(entry: str) -> str:
        block = entry + "\n" * BOR_LONG_GAP
        result = ""
        while utf16_len(result + block) <= BOR_LONG_LIMIT:
            result += block
        return result.strip() or entry[:BOR_LONG_LIMIT]

    async def send_with_retry(chat_id, text):
        try:
            return await _fav_call(client.send_message, 1, chat_id, text)
        except FloodWaitError as exc:
            await asyncio.sleep(exc.seconds + 1)
            return await _fav_call(client.send_message, 1, chat_id, text)

    # ═══════════════════════════════════════════════════════
    #   BASIC COMMANDS
    # ═══════════════════════════════════════════════════════

    # Prefix setter is intentionally independent of the active command prefix:
    # e.g. `sprefix` sets `s`, then `xprefix` changes it to `x`.
    @client.on(events.NewMessage(pattern=r"^([^\s]{1,3})prefix(?:\s+([^\s]+))?$"))
    async def sprefix_cmd(event):
        if event.sender_id not in OWNER_IDS and not await is_owner_check(event):
            return await check_auth_or_reply(event)

        # Preferred form: `{new_prefix}prefix` (for example, `sprefix`).
        # Backward-compatible form: `sprefix <new_prefix>`.
        new_prefix = (event.pattern_match.group(2) or event.pattern_match.group(1)).strip()
        if len(new_prefix) > 3 or not re.fullmatch(r"[^\s]+", new_prefix):
            return await eor(event, "❌ Prefix must be 1–3 non-space characters.")

        prefix_state["value"] = new_prefix
        db = load_db()
        if str(user_id) in db:
            db[str(user_id)]["prefix"] = new_prefix
            save_db(db)
        await eor(event, f"✅ Command prefix set to `{new_prefix}`. All commands on this account now use it.")

    @client.on(events.NewMessage(pattern=command_pattern(r"^ping$")))
    async def ping_cmd(event):
        if not await check_auth_or_reply(event):
            return
        start = time.perf_counter()
        await eor(event, f"{'Pong'}!")
        elapsed = (time.perf_counter() - start) * 1000
        await eor(event, (
           
            f"⚡ {'Response'}: `{elapsed:.2f} ms`"
        ))

    @client.on(events.NewMessage(pattern=command_pattern(r"^alive$")))
    async def alive_cmd(event):
        if not await check_auth_or_reply(event):
            return
        uptime = str(timedelta(seconds=int(time.time() - client_start)))
        await eor(event, (
            f"│   {'Alive'} 💚   │\n"
            f"🟢 {'Status'}: `Running`\n"
            f"⏳ {'Uptime'}: `{uptime}`\n"
            f"👑 {'Sudo Users'}: `{len(sudo_users)}`"
        ))

    @client.on(events.NewMessage(pattern=command_pattern(r"^id$")))
    async def id_cmd(event):
        if not await check_auth_or_reply(event):
            return
        me = await client.get_me()
        chat = await event.get_chat()
        await eor(event, (
            f"│   {'ID Info'} 🆔   │\n"
            f"👤 {'Your ID'}: `{me.id}`\n"
            f"💬 {'Chat ID'}: `{event.chat_id}`\n"
            f"🏷️ {'Chat'}: `{getattr(chat, 'title', None) or 'Private'}`"
        ))

    @client.on(events.NewMessage(pattern=command_pattern(r"^info$")))
    async def info_cmd(event):
        if not await check_auth_or_reply(event):
            return
        me = await client.get_me()
        full_name = " ".join(x for x in [me.first_name, me.last_name] if x)
        username = f"@{me.username}" if me.username else "Not set"
        await eor(event, (
            f"╭──────────────────────────╮\n"
            f"│   {'Account Info'} ℹ️   │\n"
            f"╰──────────────────────────╯\n\n"
            f"👤 {'Name'}: `{full_name}`\n"
            f"🔗 {'Username'}: `{username}`\n"
            f"🆔 {'User ID'}: `{me.id}`"
        ))

    @client.on(events.NewMessage(pattern=command_pattern(r"^time$")))
    async def time_cmd(event):
        if not await check_auth_or_reply(event):
            return
        now = datetime.now().astimezone()
        await eor(event, (
            f"╭──────────────────────────╮\n"
            f"│   {'Time'} 🕒   │\n"
            f"╰──────────────────────────╯\n\n"
            f"🕒 {'Local Time'}: `{now.strftime('%I:%M:%S %p')}`\n"
            f"📅 {'Date'}: `{now.strftime('%d %B %Y')}`"
        ))

    @client.on(events.NewMessage(pattern=command_pattern(r"^calc(?:\s+(.+))?$")))
    async def calc_cmd(event):
        if not await check_auth_or_reply(event):
            return
        expression = event.pattern_match.group(1)
        if not expression:
            return await eor(event, f"Usage: `{'calc'} <expr>`")
        try:
            result = safe_calculate(expression)
            await eor(event, (
                f"╭──────────────────────────╮\n"
                f"│   {'Calculator'} 🧮   │\n"
                f"╰──────────────────────────╯\n\n"
                f"🧮 `{expression}` = **{result}**"
            ))
        except Exception as exc:
            await eor(event, f"❌ {'Error'}: `{exc}`")

    @client.on(events.NewMessage(pattern=command_pattern(r"^font(?:\s+(.+))?$")))
    async def font_cmd(event):
        if not await check_auth_or_reply(event):
            return
        value = event.pattern_match.group(1)
        if not value:
            return await eor(event, f"Usage: `{'font'} <text>`")
        await eor(event, value)

    # ═══════════════════════════════════════════════════════
    #   AFK
    # ═══════════════════════════════════════════════════════

    @client.on(events.NewMessage(pattern=command_pattern(r"^afk(?:\s+(.+))?$")))
    async def afk_cmd(event):
        if not await check_auth_or_reply(event):
            return
        reason = event.pattern_match.group(1) or "I'm currently away."
        afk_chats[event.chat_id] = {"reason": reason, "notified": False}
        await eor(event, (
            f"╭──────────────────────────╮\n"
            f"│   {'AFK Mode'} 🌙   │\n"
            f"╰──────────────────────────╯\n\n"
            f"📝 {'Reason'}: {reason}\n"
            f"⏰ {'Status'}: Away"
        ))

    @client.on(events.NewMessage(pattern=command_pattern(r"^back$")))
    async def back_cmd(event):
        if not await check_auth_or_reply(event):
            return
        state = afk_chats.pop(event.chat_id, None)
        if state is not None:
            await eor(event, (
                f"╭──────────────────────────╮\n"
                f"│   {'Welcome Back'} ☀️   │\n"
                f"╰──────────────────────────╯\n\n"
                f"✅ {'AFK disabled in this chat'}"
            ))
        else:
            await eor(event, f"ℹ️ {'AFK is not enabled here'}")

    @client.on(events.NewMessage(incoming=True))
    async def afk_auto_reply(event):
        if event.sender_id is None or event.out:
            return
        state = afk_chats.get(event.chat_id)
        if state is None or state["notified"]:
            return
        state["notified"] = True
        try:
            await _fav_call(event.reply, 0, 
                f"🌙 {'I am AFK'}\n📝 {'Reason'}: {state['reason']}"
            )
        except Exception:
            pass

    # ═══════════════════════════════════════════════════════
    #   REACT
    # ═══════════════════════════════════════════════════════

    @client.on(events.NewMessage(pattern=command_pattern(r"^react(?:\s+(.+))?$")))
    async def react_cmd(event):
        if not await check_auth_or_reply(event):
            return
        emoji = event.pattern_match.group(1)
        if not emoji:
            return await eor(event, f"Usage: `{'react'} <emoji>`")
        reaction_chats[event.chat_id] = emoji.strip()
        await eor(event, (
            f"╭──────────────────────────╮\n"
            f"│   {'Auto React'} 😀   │\n"
            f"╰──────────────────────────╯\n\n"
            f"✅ {'Reacting with'} {emoji.strip()}\n"
        ))

    @client.on(events.NewMessage(pattern=command_pattern(r"^reactoff$")))
    async def reactoff_cmd(event):
        if not await check_auth_or_reply(event):
            return
        if event.chat_id in reaction_chats:
            reaction_chats.pop(event.chat_id, None)
            return await eor(event, f"🛑 {'Reaction stopped'}")
        await eor(event, f"ℹ️ {'Reactions were not active'}")

    @client.on(events.NewMessage(incoming=True))
    async def auto_react_handler(event):
        if event.out:
            return
        emoji = reaction_chats.get(event.chat_id)
        if not emoji:
            return
        try:
            await client(SendReactionRequest(
                peer=event.chat_id,
                msg_id=event.id,
                reaction=[types.ReactionEmoji(emoticon=emoji)],
            ))
        except Exception:
            pass

    # ═══════════════════════════════════════════════════════
    #   MUTE
    # ═══════════════════════════════════════════════════════

    async def resolve_target(event):
        replied = await event.get_reply_message()
        if replied is not None:
            sender = await replied.get_sender()
            if isinstance(sender, types.User):
                name = sender.first_name or sender.username or str(sender.id)
                return sender.id, name
            return None
        arg = (event.pattern_match.group(1) or "").strip()
        if not arg:
            return None
        try:
            if arg.lstrip("-").isdigit():
                entity = await client.get_entity(int(arg))
            else:
                entity = await client.get_entity(arg.lstrip("@"))
        except Exception:
            return None
        if isinstance(entity, types.User):
            name = entity.first_name or entity.username or str(entity.id)
            return entity.id, name
        return None

    @client.on(events.NewMessage(pattern=command_pattern(r"^mute(?:\s+(.+))?$")))
    async def mute_cmd(event):
        if not await check_auth_or_reply(event):
            return
        replied = await event.get_reply_message()
        arg = event.pattern_match.group(1)
        if replied is None and not arg:
            muted_chats.add(event.chat_id)
            return await eor(event, f"🔇 {'This chat is now muted'}")
        target = await resolve_target(event)
        if target is None:
            return await eor(event, f"❌ {'Could not resolve user'}")
        uid, name = target
        muted_users_local.setdefault(event.chat_id, set()).add(uid)
        await eor(event, f"🔇 {'Muted'} **{name}** {'in this chat'}")

    @client.on(events.NewMessage(pattern=command_pattern(r"^unmute(?:\s+(.+))?$")))
    async def unmute_cmd(event):
        if not await check_auth_or_reply(event):
            return
        replied = await event.get_reply_message()
        arg = event.pattern_match.group(1)
        if replied is None and not arg:
            if event.chat_id in muted_chats:
                muted_chats.discard(event.chat_id)
                return await eor(event, f"🔊 {'This chat is unmuted'}")
            return await eor(event, f"ℹ️ {'This chat is not muted'}")
        target = await resolve_target(event)
        if target is None:
            return await eor(event, f"❌ {'Could not resolve user'}")
        uid, name = target
        local = muted_users_local.get(event.chat_id, set())
        if uid in local:
            local.discard(uid)
            return await eor(event, f"🔊 {'Unmuted'} **{name}**")
        await eor(event, f"ℹ️ **{name}** {'was not muted'}")

    @client.on(events.NewMessage(pattern=command_pattern(r"^mutelist$")))
    async def mutelist_cmd(event):
        if not await check_auth_or_reply(event):
            return
        lines = [
            f"╭──────────────────────────╮",
            f"│   {'Mute List'} 🔇   │",
            f"╰──────────────────────────╯", ""
        ]
        if event.chat_id in muted_chats:
            lines.append(f"🔇 {'This entire chat is muted'}")
        local = muted_users_local.get(event.chat_id, set())
        if local:
            lines.append(f"\n**{'Muted in this chat'}:**")
            for uid in local:
                lines.append(f"• `{uid}`")
        if len(lines) == 4:
            lines.append(f"ℹ️ {'Nothing is muted here'}")
        await eor(event, "\n".join(lines))

    @client.on(events.NewMessage(pattern=command_pattern(r"^globalmute(?:\s+(.+))?$")))
    async def globalmute_cmd(event):
        if not await check_auth_or_reply(event):
            return
        target = await resolve_target(event)
        if target is None:
            return await eor(event, f"❌ {'Could not resolve user'}")
        uid, name = target
        muted_users_global.add(uid)
        await eor(event, f"🔇 {'Globally muted'} **{name}** (`{uid}`)")

    @client.on(events.NewMessage(pattern=command_pattern(r"^globalunmute(?:\s+(.+))?$")))
    async def globalunmute_cmd(event):
        if not await check_auth_or_reply(event):
            return
        target = await resolve_target(event)
        if target is None:
            return await eor(event, f"❌ {'Could not resolve user'}")
        uid, name = target
        if uid in muted_users_global:
            muted_users_global.discard(uid)
            return await eor(event, f"🔊 {'Globally unmuted'} **{name}**")
        await eor(event, f"ℹ️ **{name}** {'was not globally muted'}")

    @client.on(events.NewMessage(pattern=command_pattern(r"^globallist$")))
    async def globallist_cmd(event):
        if not await check_auth_or_reply(event):
            return
        if not muted_users_global:
            return await eor(event, f"ℹ️ {'No globally muted users'}")
        lines = [
            f"╭──────────────────────────╮",
            f"│   {'Global Mutes'} 🌐   │",
            f"╰──────────────────────────╯", ""
        ]
        for uid in muted_users_global:
            lines.append(f"• `{uid}`")
        await eor(event, "\n".join(lines))

    @client.on(events.NewMessage(incoming=True))
    async def mute_filter(event):
        if event.out:
            return
        sid = event.sender_id
        if sid is None:
            return
        is_muted = (
            event.chat_id in muted_chats
            or sid in muted_users_local.get(event.chat_id, set())
            or sid in muted_users_global
        )
        if not is_muted:
            return
        try:
            await event.delete()
        except Exception:
            pass

    # ═══════════════════════════════════════════════════════
    #   SUDO
    # ═══════════════════════════════════════════════════════

    @client.on(events.NewMessage(pattern=command_pattern(r"^addsudo$")))
    async def addsudo_cmd(event):
        if not await is_owner_check(event):
            return await check_auth_or_reply(event)
        replied = await event.get_reply_message()
        if replied is None:
            return await eor(event, f"❌ {'Reply to a user with'} `{'addsudo'}`")
        target = await replied.get_sender()
        if not isinstance(target, types.User) or target.deleted:
            return await eor(event, f"❌ {'Could not resolve user'}")
        me = await client.get_me()
        if target.id == me.id:
            return await eor(event, f"ℹ️ {'You already own this userbot'}")
        if target.id in sudo_users:
            return await eor(event, f"ℹ️ **{target.first_name or target.id}** {'is already a sudo'}")
        sudo_users.add(target.id)
        name = target.first_name or target.username or str(target.id)
        await eor(event, (
            f"✅ **{name}** (`{target.id}`) {'is now a sudo'}\n"
        ))

    @client.on(events.NewMessage(pattern=command_pattern(r"^delsudo$")))
    async def delsudo_cmd(event):
        if not await is_owner_check(event):
            return await check_auth_or_reply(event)
        replied = await event.get_reply_message()
        if replied is None:
            return await eor(event, f"❌ {'Reply to a user with'} `{'delsudo'}`")
        target = await replied.get_sender()
        if not isinstance(target, types.User):
            return await eor(event, f"❌ {'Could not resolve user'}")
        if target.id not in sudo_users:
            name = target.first_name or target.username or str(target.id)
            return await eor(event, f"ℹ️ **{name}** {'is not a sudo'}")
        sudo_users.discard(target.id)
        name = target.first_name or target.username or str(target.id)
        await eor(event, (
            f"🗑️ **{name}** (`{target.id}`) {'is no longer a sudo'}"
        ))

    @client.on(events.NewMessage(pattern=command_pattern(r"^sudoers$")))
    async def sudoers_cmd(event):
        if not await is_owner_check(event):
            return await check_auth_or_reply(event)
        if not sudo_users:
            return await eor(
                event,
                f"ℹ️ {'No sudo users yet. Reply to someone with'} `{'addsudo'}`",
            )
        lines = [
            f"╭──────────────────────────╮",
            f"│   {'Sudo Users'} 👑   │",
            f"╰──────────────────────────╯", ""
        ]
        for uid in sorted(sudo_users):
            try:
                user = await client.get_entity(uid)
                name = user.first_name or user.username or str(uid)
                lines.append(f"• **{name}** (`{uid}`)")
            except Exception:
                lines.append(f"• `{uid}`")
        await eor(event, "\n".join(lines))

    logger.info(f"✅ Part 2 handlers registered for {user_id}")
    
    # ═══════════════════════════════════════════════════════
    #   LOOPS  (setdelay / forwardloop / spam / replyloop /
    #           showloop / stop* / stopall)
    # ═══════════════════════════════════════════════════════

    @client.on(events.NewMessage(pattern=command_pattern(r"^setdelay(?:\s+(\d+(?:\.\d+)?))?$")))
    async def setdelay_cmd(event):
        # ✅ FIX: no `nonlocal` — mutate mutable dict
        if not await check_auth_or_reply(event):
            return
        value = event.pattern_match.group(1)
        if not value:
            return await eor(event, (
                f"⏱️ {'Current'}: `{loop_state['delay']:g}s`\n"
            ))
        seconds = float(value)
        if seconds < MIN_LOOP_DELAY or seconds > MAX_LOOP_DELAY:
            return await eor(
                event,
                f"❌ {'Delay must be'} `{MIN_LOOP_DELAY:g}s` - `{MAX_LOOP_DELAY:g}s`",
            )
        loop_state["delay"] = seconds
        await eor(event, f"⏱️ {'Loop delay set to'} `{seconds:g}s`")

    @client.on(events.NewMessage(pattern=command_pattern(r"^forwardloop$")))
    async def forwardloop_cmd(event):
        if not await check_auth_or_reply(event):
            return
        replied = await event.get_reply_message()
        if replied is None:
            return await eor(event, f"❌ {'Reply to a message with'} `{'forwardloop'}`")
        chat_id = event.chat_id
        if chat_id in forward_tasks:
            return await eor(event, f"🔁 {'Forward loop already running. Use'} `{'stopforward'}`")

        async def action():
            await client.forward_messages(chat_id, replied)

        forward_tasks[chat_id] = asyncio.create_task(
            run_loop(forward_tasks, chat_id, action, "Forward")
        )
        await eor(event, (
            f"𝓕𝓸𝓻𝔀𝓪𝓻𝓭 𝓵𝓸𝓸𝓹 𝓫𝓮𝓰𝓲𝓷𝓼 💪🏻"
        ))

    @client.on(events.NewMessage(pattern=command_pattern(r"^stopforward$")))
    async def stopforward_cmd(event):
        if not await check_auth_or_reply(event):
            return
        stopped = cancel_tasks(forward_tasks)
        await eor(event, f"⏸️ {'Forward loop(s) stopped'} ({stopped})")

    @client.on(events.NewMessage(pattern=command_pattern(r"^spam(?:\s+(.+))?$")))
    async def spam_cmd(event):
        if not await check_auth_or_reply(event):
            return
        text = event.pattern_match.group(1)
        if not text:
            return await eor(event, f"Usage: `{'spam'} <text>`")
        if not RAID_TEXTS:
            return await eor(event, f"❌ {'No spam texts configured'}")
        chat_id = event.chat_id
        if chat_id in forward_tasks:
            return await eor(event, f"🔁 {'Forward loop already running. Use'} `{'stopforward'}`")

        extra_count = random.randint(BOR_MIN_MESSAGES, BOR_MAX_MESSAGES) - 1
        if len(RAID_TEXTS) >= extra_count:
            extras = random.sample(RAID_TEXTS, extra_count)
        else:
            extras = random.choices(RAID_TEXTS, k=extra_count)
        extras = [entry.replace("{name}", text) for entry in extras]
        if BOR_LONG_MESSAGES:
            extras = [build_long_text(entry) for entry in extras]

        try:
            if event.out:
                messages = [await _fav_call(event.edit, 0, text)]
            else:
                messages = [await _fav_call(client.send_message, 1, chat_id, text)]
            for extra in extras:
                await asyncio.sleep(BOR_SEND_DELAY)
                messages.append(await send_with_retry(chat_id, extra))
        except Exception as exc:
            try:
                await _fav_call(client.send_message, 1, "me", f"❌ {'spam failed'}: {exc}")
            except Exception:
                pass
            return

        async def action():
            await client.forward_messages(chat_id, messages)

        forward_tasks[chat_id] = asyncio.create_task(
            run_loop(forward_tasks, chat_id, action, "Spam")
        )
        await eor(event, (
            f"𝓢𝓹𝓪𝓶 𝓫𝓮𝓰𝓲𝓷𝓼 🍓"
        ))

    @client.on(events.NewMessage(pattern=command_pattern(r"^replyloop(?:\s+(.+))?$")))
    async def replyloop_cmd(event):
        if not await check_auth_or_reply(event):
            return
        reply_text = (event.pattern_match.group(1) or "").strip()
        if not reply_text:
            return await eor(event, f"Usage: `{'replyloop'} <text>`")
        replied = await event.get_reply_message()
        if replied is None:
            return await eor(event, f"❌ {'Reply to a message with'} `{'replyloop'} <text>`")
        chat_id = event.chat_id
        if chat_id in reply_tasks:
            return await eor(event, f"🔁 {'Reply loop already running. Use'} `{'stopreply'}`")

        async def action():
            await _fav_call(replied.reply, 0, reply_text)

        reply_tasks[chat_id] = asyncio.create_task(
            run_loop(reply_tasks, chat_id, action, "ReplyLoop")
        )
        await eor(event, (
            f"𝓻𝓮𝓹𝓵𝔂 𝓵𝓸𝓸𝓹 𝓼𝓽𝓪𝓻𝓽𝓮𝓭 🦍"
        ))

    @client.on(events.NewMessage(pattern=command_pattern(r"^stopreply$")))
    async def stopreply_cmd(event):
        if not await check_auth_or_reply(event):
            return
        stopped = cancel_tasks(reply_tasks)
        await eor(event, f"⏸️ {'Reply loop(s) stopped'} ({stopped})")

    @client.on(events.NewMessage(pattern=command_pattern(r"^showloop$")))
    async def showloop_cmd(event):
        if not await check_auth_or_reply(event):
            return
        replied = await event.get_reply_message()
        if replied is None:
            return await eor(event, f"❌ {'Reply to a user with'} `{'showloop'}`")
        if not SHOW_TEXTS:
            return await eor(event, f"❌ {'No show texts configured'}")
        chat_id = event.chat_id
        if chat_id in show_tasks:
            return await eor(event, f"🔁 {'Show loop already running. Use'} `{'stopshow'}`")

        sender = await replied.get_sender()
        if isinstance(sender, types.User) and sender.username:
            target = f"@{sender.username}"
        else:
            target = (getattr(sender, "first_name", None) or "")

        async def run_show():
            notified = False
            try:
                while True:
                    if not SHOW_TEXTS:
                        await asyncio.sleep(loop_state["delay"])
                        continue
                    text = random.choice(SHOW_TEXTS).replace("{target}", target).replace("{name}", target)
                    try:
                        await _fav_call(replied.reply, 0, text)
                        notified = False
                    except FloodWaitError as exc:
                        await asyncio.sleep(exc.seconds + 1)
                        continue
                    except Exception as exc:
                        if not notified:
                            notified = True
                            try:
                                await _fav_call(client.send_message, 1, 
                                    "me", f"⚠️ {'showloop failing'}: {exc}"
                                )
                            except Exception:
                                pass
                    await asyncio.sleep(loop_state["delay"])
            finally:
                if show_tasks.get(chat_id) is asyncio.current_task():
                    show_tasks.pop(chat_id, None)

        show_tasks[chat_id] = asyncio.create_task(run_show())
        await eor(event, (
            f"𝓢𝓱𝓸𝔀 𝓵𝓸𝓸𝓹𝓼 𝓼𝓽𝓪𝓻𝓽𝓮𝓭 😹"
        ))

    @client.on(events.NewMessage(pattern=command_pattern(r"^stopshow$")))
    async def stopshow_cmd(event):
        if not await check_auth_or_reply(event):
            return
        stopped = cancel_tasks(show_tasks)
        if stopped:
            await eor(event, f"⏸️ {'Show paused'} ({stopped})")
        else:
            await eor(event, f"ℹ️ {'Show is not running'}")

    @client.on(events.NewMessage(pattern=command_pattern(r"^stopall$")))
    async def stopall_cmd(event):
        if not await check_auth_or_reply(event):
            return
        cancel_tasks(forward_tasks)
        cancel_tasks(reply_tasks)
        cancel_tasks(show_tasks)
        cancel_tasks(raid_tasks)
        cancel_tasks(joke_tasks)
        cancel_tasks(err_tasks)
        afk_chats.clear()
        await eor(event, (
            f"𝓔𝓿𝓮𝓻𝔂𝓽𝓱𝓲𝓷𝓰 𝓼𝓽𝓸𝓹𝓹𝓮𝓭 𝓲𝓷 𝓽𝓱𝓮 𝓬𝓱𝓪𝓽 👻"
        ))

    # ═══════════════════════════════════════════════════════
    #   RAID  (raidreply / rapidraid / stopraid / joke / err)
    # ═══════════════════════════════════════════════════════

    @client.on(events.NewMessage(pattern=command_pattern(r"^raidreply$")))
    async def raidreply_cmd(event):
        if not await check_auth_or_reply(event):
            return
        replied = await event.get_reply_message()
        if replied is None:
            return await eor(event, f"❌ {'Reply to a user with'} `{'raidreply'}`")
        sender = await replied.get_sender()
        if isinstance(sender, types.User):
            target_name = sender.first_name or sender.username or str(sender.id)
        else:
            target_name = "you"
        target_fancy = target_name
        chat_id = event.chat_id
        if chat_id in raid_tasks:
            return await eor(event, f"⚔️ {'Raid already running. Use'} `{'stopraid'}`")

        async def action():
            text = random.choice(RAID_TEXTS).replace("{name}", target_fancy)
            try:
                await _fav_call(replied.reply, 0, text)
            except FloodWaitError as exc:
                await asyncio.sleep(exc.seconds + 1)

        raid_tasks[chat_id] = asyncio.create_task(
            run_loop(raid_tasks, chat_id, action, "RaidReply")
        )
        await eor(event, (
            f"𝓡𝓪𝓲𝓭 𝓵𝓸𝓸𝓹 𝓼𝓽𝓪𝓻𝓽𝓮𝓭 💘"
        ))

    @client.on(events.NewMessage(pattern=command_pattern(r"^rapidraid$")))
    async def rapidraid_cmd(event):
        if not await check_auth_or_reply(event):
            return
        replied = await event.get_reply_message()
        if replied is None:
            return await eor(event, f"❌ {'Reply to a user with'} `{'rapidraid'}`")
        sender = await replied.get_sender()
        if isinstance(sender, types.User):
            target_name = sender.first_name or sender.username or str(sender.id)
        else:
            target_name = "you"
        target_fancy = target_name
        chat_id = event.chat_id
        if chat_id in raid_tasks:
            return await eor(event, f"⚔️ {'Raid already running. Use'} `{'stopraid'}`")

        async def action():
            for _ in range(5):
                text = random.choice(RAID_TEXTS).replace("{name}", target_fancy)
                try:
                    await _fav_call(replied.reply, 0, text)
                except FloodWaitError as exc:
                    await asyncio.sleep(exc.seconds + 1)
                await asyncio.sleep(0.5)

        raid_tasks[chat_id] = asyncio.create_task(
            run_loop(raid_tasks, chat_id, action, "RapidRaid")
        )
        await eor(event, (
            f"𝓡𝓪𝓹𝓲𝓭 𝓻𝓪𝓲𝓭 𝓫𝓮𝓰𝓲𝓷𝓼 💍"
        ))

    # ✅ FIX #8: stopraid handler jo missing tha
    @client.on(events.NewMessage(pattern=command_pattern(r"^stopraid$")))
    async def stopraid_cmd(event):
        if not await check_auth_or_reply(event):
            return
        stopped = cancel_tasks(raid_tasks)
        if stopped:
            await eor(event, f"⚔️ {'Raid stopped'} ({stopped})")
        else:
            await eor(event, f"ℹ️ {'Raid is not running'}")

    @client.on(events.NewMessage(pattern=command_pattern(r"^stopjoke$")))
    async def stopjoke_cmd(event):
        if not await check_auth_or_reply(event):
            return
        stopped = cancel_tasks(joke_tasks)
        if stopped:
            await eor(event, f"😂 {'Joke loop stopped'} ({stopped})")
        else:
            await eor(event, f"ℹ️ {'Joke loop is not running'}")

    @client.on(events.NewMessage(pattern=command_pattern(r"^serr$")))
    async def serr_cmd(event):
        if not await check_auth_or_reply(event):
            return
        stopped = cancel_tasks(err_tasks)
        if stopped:
            await eor(event, f"🤬 {'Err loop stopped'} ({stopped})")
        else:
            await eor(event, f"ℹ️ {'Err loop is not running'}")

    # ═══════════════════════════════════════════════════════
    #   PROFILE  (copy / bck)
    # ═══════════════════════════════════════════════════════

    clone_backup_file = f"clone_backup_{user_id}.json"
    clone_tmp_photo = f"clone_tmp_{user_id}.jpg"

    def load_backup():
        if os.path.exists(clone_backup_file):
            with open(clone_backup_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return None

    def save_backup(data):
        with open(clone_backup_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)

    async def get_about(entity):
        # ✅ FIX #9: pass entity object, not string "me"
        full = await client(GetFullUserRequest(entity))
        full_user = getattr(full, "full_user", full)
        return getattr(full_user, "about", None) or ""

    async def set_profile(first_name, last_name, about):
        try:
            await client(UpdateProfileRequest(
                first_name=first_name, last_name=last_name, about=about
            ))
        except errors.AboutTooLongError:
            await client(UpdateProfileRequest(
                first_name=first_name, last_name=last_name, about=about[:70]
            ))

    @client.on(events.NewMessage(pattern=command_pattern(r"^copy$")))
    async def copy_profile_cmd(event):
        if not await check_auth_or_reply(event):
            return
        replied = await event.get_reply_message()
        if replied is None:
            return await eor(event, f"❌ {'Reply to a user with'} `{'copy'}`")
        target = await replied.get_sender()
        if not isinstance(target, types.User) or target.deleted:
            return await eor(event, f"❌ {'Cannot copy this profile'}")
        me = await client.get_me()
        if target.id == me.id:
            return await eor(event, f"ℹ️ {'That is your own profile'}")
        await eor(event, f"⏳ {'Copying profile...'}")
        try:
            backup = load_backup()
            if backup is None:
                backup = {
                    "first_name": me.first_name or "",
                    "last_name": me.last_name or "",
                    "about": await get_about(me),
                    "cloned_photo_ids": [],
                }
                save_backup(backup)
            target_about = await get_about(target)
            await set_profile(target.first_name or "", target.last_name or "", target_about)
            photo_path = await client.download_profile_photo(target, file=clone_tmp_photo)
            if photo_path:
                uploaded = await client.upload_file(photo_path)
                await client(UploadProfilePhotoRequest(file=uploaded))
                latest = await client.get_profile_photos("me", limit=1)
                if latest:
                    backup["cloned_photo_ids"].append(latest[0].id)
                    save_backup(backup)
                try:
                    os.remove(photo_path)
                except Exception:
                    pass
            await eor(event, (
                f"𝓒𝓸𝓹𝓲𝓮𝓭 𝓹𝓻𝓸𝓯𝓲𝓵𝓮"
            ))
        except Exception as exc:
            await eor(event, f"❌ {'Copy failed'}: `{exc}`")

    @client.on(events.NewMessage(pattern=command_pattern(r"^bck$")))
    async def restore_profile_cmd(event):
        if not await check_auth_or_reply(event):
            return
        backup = load_backup()
        if backup is None:
            return await eor(event, f"ℹ️ {'Nothing to restore. No profile copied yet'}")
        await eor(event, f"⏳ {'Restoring profile...'}")
        try:
            await set_profile(backup["first_name"], backup["last_name"], backup["about"])
            cloned_ids = set(backup.get("cloned_photo_ids", []))
            if cloned_ids:
                photos = await client.get_profile_photos("me", limit=50)
                to_delete = [utils.get_input_photo(p) for p in photos if p.id in cloned_ids]
                if to_delete:
                    await client(DeletePhotosRequest(id=to_delete))
            try:
                os.remove(clone_backup_file)
            except Exception:
                pass
            await eor(event, (
                f"𝓞𝓻𝓲𝓰𝓲𝓷𝓪𝓵 𝓲𝓭 𝓻𝓮𝓼𝓽𝓸𝓻𝓮𝓭 🧿"
            ))
        except Exception as exc:
            await eor(event, f"❌ {'Restore failed'}: `{exc}`")

    # ═══════════════════════════════════════════════════════
    #   CLEAN  (delmine / purge)
    # ═══════════════════════════════════════════════════════

    async def delete_ids(chat_id, ids):
        deleted = 0
        for i in range(0, len(ids), 100):
            chunk = ids[i:i + 100]
            try:
                try:
                    res = await client.delete_messages(chat_id, chunk)
                except FloodWaitError as exc:
                    await asyncio.sleep(exc.seconds + 1)
                    res = await client.delete_messages(chat_id, chunk)
                deleted += sum(getattr(r, "pts_count", 0) for r in (res or []))
            except Exception:
                pass
            await asyncio.sleep(0.5)
        return deleted

    async def clean_report(chat_id, text):
        msg = await _fav_call(client.send_message, 1, chat_id, text)
        schedule_delete(msg)

    @client.on(events.NewMessage(pattern=command_pattern(r"^delmine$")))
    async def delmine_cmd(event):
        if not await check_auth_or_reply(event):
            return
        chat_id = event.chat_id
        ids = [m.id async for m in client.iter_messages(chat_id, from_user="me")]
        deleted = await delete_ids(chat_id, ids)
        if event.out and event.id in ids:
            deleted = max(deleted - 1, 0)
        await clean_report(
            chat_id, f"🗑️ {'Deleted'} **{deleted}** {'of your messages'}"
        )

    @client.on(events.NewMessage(pattern=command_pattern(r"^purge(?:\s+(\d+))?$")))
    async def purge_cmd(event):
        if not await check_auth_or_reply(event):
            return
        arg = event.pattern_match.group(1)
        if not arg or int(arg) < 1:
            return await eor(event, f"Usage: `{'purge'} <number>`")
        count = int(arg)
        if count > 1000:
            return await eor(event, f"❌ {'Max 1000 messages at once'}")
        chat_id = event.chat_id
        ids = [
            m.id async for m in client.iter_messages(
                chat_id, limit=count, offset_id=event.id
            )
        ]
        if event.out:
            ids.append(event.id)
        deleted = await delete_ids(chat_id, ids)
        if event.out:
            deleted = max(deleted - 1, 0)
        await clean_report(chat_id, f"🧹 {'Purged'} **{deleted}** {'messages'}")

    # ═══════════════════════════════════════════════════════
    #   GROUP  (uth / addids)
    # ═══════════════════════════════════════════════════════

    async def resolve_user(token):
        token = token.strip()
        try:
            if token.lstrip("-").isdigit():
                return await client.get_entity(int(token))
            return await client.get_entity(token.lstrip("@"))
        except Exception:
            return None

    @client.on(events.NewMessage(pattern=command_pattern(r"^uth(?:\s+(.+))?$")))
    async def uth_cmd(event):
        if not await check_auth_or_reply(event):
            return
        chat = await event.get_chat()
        is_basic_group = isinstance(chat, types.Chat)
        is_supergroup = isinstance(chat, types.Channel) and getattr(chat, "megagroup", False)
        if not (is_basic_group or is_supergroup):
            return await eor(event, f"❌ {'This command only works inside a group'}")
        target = None
        name = None
        arg = (event.pattern_match.group(1) or "").strip()
        if arg:
            entity = await resolve_user(arg)
            if isinstance(entity, types.User):
                target = entity
                name = entity.first_name or entity.username or str(entity.id)
            else:
                return await eor(event, f"❌ {'Could not find user'} `{arg}`")
        else:
            replied = await event.get_reply_message()
            if replied is None:
                return await eor(
                    event,
                    f"Usage: `{'uth'} @username` {'or reply to a user'}",
                )
            sender = await replied.get_sender()
            if isinstance(sender, types.User) and not sender.deleted:
                target = sender
                name = sender.first_name or sender.username or str(sender.id)
        if target is None:
            return await eor(event, f"❌ {'Could not resolve that user'}")
        me = await client.get_me()
        if target.id == me.id:
            return await eor(event, f"ℹ️ {'That is you'}")
        try:
            if is_supergroup:
                await client(InviteToChannelRequest(channel=chat, users=[target]))
            else:
                await client(AddChatUserRequest(chat_id=chat.id, user_id=target, fwd_limit=10))
            await eor(event, (
                f"╭──────────────────────────╮\n"
                f"│   {'User Added'} ➕   │\n"
                f"╰──────────────────────────╯\n\n"
                f"✅ **{name}** (`{target.id}`) {'has been added'}"
            ))
        except errors.UserPrivacyRestrictedError:
            await eor(event, f"❌ **{name}** {'has privacy settings preventing adding'}")
        except errors.UserNotMutualContactError:
            await eor(event, f"❌ **{name}** {'is not a mutual contact'}")
        except errors.UserAlreadyParticipantError:
            await eor(event, f"ℹ️ **{name}** {'is already in this group'}")
        except errors.ChatAdminRequiredError:
            await eor(event, f"❌ {'I need admin rights to add people'}")
        except errors.UserChannelsTooMuchError:
            await eor(event, f"❌ **{name}** {'is in too many groups'}")
        except Exception as exc:
            await eor(event, f"❌ {'Failed to add user'}: `{exc}`")

    @client.on(events.NewMessage(pattern=r"^addids(?:\s+(.+))?$"))
    async def addids_cmd(event):
        # Global owner IDs only. Sudo users and ordinary hosted users cannot run this.
        if event.sender_id not in OWNER_IDS:
            return

        link = (event.pattern_match.group(1) or "").strip()
        if not link:
            return await eor(event, f"Usage: `{'addids'} <group/broadcast link>`")

        # Normalize supported Telegram public links and private invite links.
        clean = link.strip().rstrip("/")
        invite_hash = None
        target = None
        if clean.startswith("@"): 
            target = clean[1:]
        elif clean.lower().startswith("tg://join?invite="):
            invite_hash = clean.split("=", 1)[1].split("&", 1)[0]
        else:
            clean = re.sub(r"^https?://", "", clean, flags=re.I)
            clean = re.sub(r"^(www\.)?t\.me/", "", clean, flags=re.I)
            clean = clean.split("#", 1)[0]
            if clean.startswith("+"):
                invite_hash = clean[1:].split("?", 1)[0]
            elif clean.startswith("joinchat/"):
                invite_hash = clean.split("/", 1)[1].split("?", 1)[0]
            else:
                # Also accept public broadcast links such as t.me/s/channelname
                # and post links such as t.me/channelname/123.
                parts = clean.split("?")[0].split("/")
                if parts and parts[0] == "s" and len(parts) > 1:
                    parts = parts[1:]
                target = parts[0] if parts else None

        if invite_hash is not None:
            if not re.fullmatch(r"[A-Za-z0-9_-]+", invite_hash):
                return await eor(event, f"❌ {'Invalid Telegram invite link.'}")
        elif not target or target.startswith("c/") or not re.fullmatch(r"[A-Za-z0-9_]{5,}", target):
            return await eor(event, f"❌ {'Invalid link. Use a public t.me link or a private invite link. A t.me/c link is not an invite link.'}")

        # The same owner message is delivered to multiple hosted accounts.
        # Process it only once, then let that one handler operate on every account.
        dedupe_key = (event.chat_id, event.id, event.sender_id)
        async with ADDIDS_LOCK:
            if dedupe_key in ADDIDS_SEEN:
                return
            ADDIDS_SEEN.add(dedupe_key)
            if len(ADDIDS_SEEN) > 2000:
                ADDIDS_SEEN.clear()
                ADDIDS_SEEN.add(dedupe_key)

        # Start any saved hosted sessions that are not currently online, so the
        # command covers all configured hosted accounts rather than only the
        # subset that happened to be active already.
        db = load_db()
        for uid, data in db.items():
            if uid not in ACTIVE_CLIENTS and all(k in data for k in ("session", "api_id", "api_hash")):
                await start_hosted_client(uid, data["session"], data["api_id"], data["api_hash"])
                await asyncio.sleep(0.5)

        clients = list(ACTIVE_CLIENTS.items())
        if not clients:
            return await eor(event, f"❌ {'No hosted accounts are currently online.'}")

        await eor(event, f"⏳ {'Joining with all hosted accounts...'} (`{len(clients)}` accounts)")

        joined, already, pending, failed, flood_wait = [], [], [], [], []
        for uid, hosted_client in clients:
            try:
                if invite_hash:
                    await hosted_client(ImportChatInviteRequest(invite_hash))
                else:
                    # Resolve the public username separately for each account.
                    entity = await hosted_client.get_input_entity(target)
                    await hosted_client(JoinChannelRequest(entity))
                joined.append(uid)
            except errors.UserAlreadyParticipantError:
                already.append(uid)
            except errors.InviteRequestSentError:
                pending.append(uid)
            except errors.FloodWaitError as exc:
                # Do not block every remaining account for one account's flood wait.
                flood_wait.append(f"{uid} ({exc.seconds}s)")
            except (errors.InviteHashExpiredError, errors.InviteHashInvalidError):
                failed.append(f"{uid}: invalid/expired invite")
            except errors.ChannelPrivateError:
                failed.append(f"{uid}: private/inaccessible")
            except errors.UsernameNotOccupiedError:
                failed.append(f"{uid}: username not found")
            except Exception as exc:
                failed.append(f"{uid}: {type(exc).__name__}")

            await asyncio.sleep(1.5)

        result = (
            f"╭──────────────────────────╮\n"
            f"│   {'Add IDs'} 🔗   │\n"
            f"╰──────────────────────────╯\n\n"
            f"✅ {'Joined'}: `{len(joined)}`\n"
            f"ℹ️ {'Already joined'}: `{len(already)}`\n"
            f"🕓 {'Approval pending'}: `{len(pending)}`\n"
            f"⏳ {'Flood wait'}: `{len(flood_wait)}`\n"
            f"❌ {'Failed'}: `{len(failed)}`"
        )
        if failed:
            result += f"\n\n**{'Failures'}:**\n" + "\n".join(f"• `{item}`" for item in failed[:15])
        if flood_wait:
            result += f"\n\n**{'Flood waits'}:**\n" + "\n".join(f"• `{item}`" for item in flood_wait[:15])
        await eor(event, result)

    @client.on(events.NewMessage(pattern=r"^leaveids$"))
    async def leaveids_cmd(event):
        # Global OWNER_IDS only; command must be sent inside the target group/channel.
        if event.sender_id not in OWNER_IDS:
            return
        if not event.is_group and not event.is_channel:
            return await eor(event, f"Usage: `{'leaveids'}` (send it inside the target group/channel)")

        dedupe_key = (event.chat_id, event.id, event.sender_id)
        async with ADDIDS_LOCK:
            if dedupe_key in LEAVEIDS_SEEN:
                return
            LEAVEIDS_SEEN.add(dedupe_key)
            if len(LEAVEIDS_SEEN) > 2000:
                LEAVEIDS_SEEN.clear()
                LEAVEIDS_SEEN.add(dedupe_key)

        # Bring saved hosted sessions online first so the command covers all
        # configured hosted accounts, not just the ones already connected.
        db = load_db()
        for uid, data in db.items():
            if uid not in ACTIVE_CLIENTS and all(k in data for k in ("session", "api_id", "api_hash")):
                await start_hosted_client(uid, data["session"], data["api_id"], data["api_hash"])
                await asyncio.sleep(0.5)

        clients = list(ACTIVE_CLIENTS.items())
        if not clients:
            return await eor(event, f"❌ {'No hosted accounts are available.'}")

        await eor(event, f"⏳ {'Leaving this group with hosted accounts...'} (`{len(clients)}` accounts)")
        left, already_out, failed = [], [], []
        for uid, hosted_client in clients:
            try:
                entity = await hosted_client.get_entity(event.chat_id)
                if isinstance(entity, types.Channel):
                    await hosted_client(LeaveChannelRequest(entity))
                elif isinstance(entity, types.Chat):
                    await hosted_client(DeleteChatUserRequest(chat_id=entity.id, user_id='me'))
                else:
                    failed.append(f"{uid}: unsupported chat type")
                    continue
                left.append(uid)
            except (errors.UserNotParticipantError, errors.ChannelPrivateError):
                already_out.append(uid)
            except errors.FloodWaitError as exc:
                failed.append(f"{uid}: flood wait {exc.seconds}s")
            except Exception as exc:
                name = type(exc).__name__
                if name in ("UserNotParticipantError", "ChatIdInvalidError"):
                    already_out.append(uid)
                else:
                    failed.append(f"{uid}: {name}")
            await asyncio.sleep(1.0)

        result = (
            f"╭──────────────────────────╮\n"
            f"│   {'Leave IDs'} 🚪   │\n"
            f"╰──────────────────────────╯\n\n"
            f"✅ {'Left'}: `{len(left)}`\n"
            f"ℹ️ {'Already outside'}: `{len(already_out)}`\n"
            f"❌ {'Failed'}: `{len(failed)}`"
        )
        if failed:
            result += f"\n\n**{'Failures'}:**\n" + "\n".join(f"• `{item}`" for item in failed[:15])
        await eor(event, result)

    # ═══ END OF PART 2 ═══
    logger.info(f"✅ Part 2 handlers registered for {user_id}")

    # ═══════════════════════════════════════════════════════
    #   BOTS  (savebot / rembot / bots / addbots / leave)
    # ═══════════════════════════════════════════════════════

    bots_file = f"saved_bots_{user_id}.json"
    BOT_ACTION_DELAY = 1.5
    LEAVE_REMOVES_ALL_BOTS = False

    # ✅ FIX #5: no `nonlocal` — use a closure dict
    saved_bots: Dict[str, Dict] = {}

    def load_bots():
        """Load saved bots from disk into the closure dict."""
        saved_bots.clear()
        if os.path.exists(bots_file):
            try:
                with open(bots_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                saved_bots.update({str(k): v for k, v in data.items()})
            except Exception as exc:
                logger.warning(f"bots load error for {user_id}: {exc}")

    def save_bots():
        try:
            with open(bots_file, "w", encoding="utf-8") as f:
                json.dump(saved_bots, f, ensure_ascii=False, indent=2)
        except Exception as exc:
            logger.warning(f"bots save error for {user_id}: {exc}")

    def bot_label(bot_id, info):
        if info.get("username"):
            return f"@{info['username']}"
        return info.get("name") or str(bot_id)

    def parse_tokens(text):
        return [t for t in re.split(r"[\s,]+", (text or "").strip()) if t]

    async def gather_users(event, arg):
        users, failed = [], []
        if arg:
            for token in parse_tokens(arg):
                entity = await resolve_user(token)
                if isinstance(entity, types.User):
                    users.append(entity)
                else:
                    failed.append(token)
        else:
            replied = await event.get_reply_message()
            if replied is not None:
                sender = await replied.get_sender()
                if isinstance(sender, types.User):
                    users.append(sender)
        return users, failed

    def find_saved_key(token):
        token = token.strip().lstrip("@")
        if token.lstrip("-").isdigit():
            key = str(int(token))
            return key if key in saved_bots else None
        for key, info in saved_bots.items():
            if (info.get("username") or "").lower() == token.lower():
                return key
        return None

    async def get_group_chat(event):
        chat = await event.get_chat()
        is_basic = isinstance(chat, types.Chat)
        is_super = isinstance(chat, types.Channel) and getattr(chat, "megagroup", False)
        if not (is_basic or is_super):
            return None, False
        return chat, is_super

    async def get_saved_entity(key, info):
        if info.get("username"):
            return await client.get_entity(info["username"])
        return await client.get_entity(int(key))

    async def add_one_bot(chat, is_super, bot):
        if is_super:
            await client(InviteToChannelRequest(channel=chat, users=[bot]))
        else:
            await client(AddChatUserRequest(chat_id=chat.id, user_id=bot, fwd_limit=0))

    load_bots()

    @client.on(events.NewMessage(pattern=command_pattern(r"^savebot(?:\s+(.+))?$")))
    async def savebot_cmd(event):
        if not await check_auth_or_reply(event):
            return
        arg = (event.pattern_match.group(1) or "").strip()
        users, failed = await gather_users(event, arg)
        if not users and not failed:
            return await eor(
                event,
                f"Usage: `{'savebot'} @bot1 @bot2` {'or reply to a bot'}",
            )
        added, existing, not_bots = [], [], []
        for user in users:
            label = f"@{user.username}" if user.username else (user.first_name or str(user.id))
            if not user.bot:
                not_bots.append(label)
                continue
            key = str(user.id)
            if key in saved_bots:
                existing.append(label)
                continue
            saved_bots[key] = {
                "username": user.username,
                "name": user.first_name or "",
            }
            added.append(label)
        if added:
            save_bots()
        lines = []
        if added:
            lines.append(f"✅ **{'Saved'}:** " + ", ".join(added))
        if existing:
            lines.append(f"ℹ️ **{'Already saved'}:** " + ", ".join(existing))
        if not_bots:
            lines.append(f"⚠️ **{'Not a bot'}:** " + ", ".join(not_bots))
        if failed:
            lines.append(f"❌ **{'Not found'}:** " + ", ".join(f"`{t}`" for t in failed))
        lines.append(f"\n🤖 {'Total saved'}: **{len(saved_bots)}**")
        await eor(event, "\n".join(lines))

    @client.on(events.NewMessage(pattern=command_pattern(r"^rembot(?:\s+(.+))?$")))
    async def rembot_cmd(event):
        if not await check_auth_or_reply(event):
            return
        arg = (event.pattern_match.group(1) or "").strip()
        tokens = parse_tokens(arg)
        if not tokens:
            replied = await event.get_reply_message()
            if replied is not None:
                tokens = [str(replied.sender_id)]
        if not tokens:
            return await eor(event, f"Usage: `{'rembot'} @bot1 @bot2`")
        removed, not_found = [], []
        for token in tokens:
            key = find_saved_key(token)
            if key is None and not token.lstrip("-").isdigit():
                entity = await resolve_user(token)
                if isinstance(entity, types.User) and str(entity.id) in saved_bots:
                    key = str(entity.id)
            if key is None:
                not_found.append(token)
                continue
            info = saved_bots.pop(key)
            removed.append(bot_label(key, info))
        if removed:
            save_bots()
        lines = []
        if removed:
            lines.append(f"🗑️ **{'Removed'}:** " + ", ".join(removed))
        if not_found:
            lines.append(f"ℹ️ **{'Not in storage'}:** " + ", ".join(f"`{t}`" for t in not_found))
        lines.append(f"\n🤖 {'Total saved'}: **{len(saved_bots)}**")
        await eor(event, "\n".join(lines))

    @client.on(events.NewMessage(pattern=command_pattern(r"^bots$")))
    async def bots_cmd(event):
        if not await check_auth_or_reply(event):
            return
        if not saved_bots:
            return await eor(event, f"ℹ️ {'No saved bots yet. Use'} `{'savebot'}`")
        lines = [
            f"╭──────────────────────────╮",
            f"│   {'Saved Bots'} 🤖   │",
            f"╰──────────────────────────╯", "",
        ]
        for key, info in saved_bots.items():
            lines.append(f"• **{bot_label(key, info)}** (`{key}`)")
        await eor(event, "\n".join(lines))

    @client.on(events.NewMessage(pattern=command_pattern(r"^addbots$")))
    async def addbots_cmd(event):
        if not await check_auth_or_reply(event):
            return
        chat, is_super = await get_group_chat(event)
        if chat is None:
            return await eor(event, f"❌ {'This command only works inside a group'}")
        if not saved_bots:
            return await eor(event, f"ℹ️ {'No saved bots yet'}")
        await eor(event, f"⏳ {'Adding'} {len(saved_bots)} {'saved bot(s)...'}")
        added, already, failed = [], [], []
        for key, info in list(saved_bots.items()):
            label = bot_label(key, info)
            try:
                bot = await get_saved_entity(key, info)
            except Exception:
                failed.append(f"{label} (could not resolve)")
                continue
            try:
                try:
                    await add_one_bot(chat, is_super, bot)
                except FloodWaitError as exc:
                    await asyncio.sleep(min(exc.seconds, 60))
                    await add_one_bot(chat, is_super, bot)
                added.append(label)
            except errors.UserAlreadyParticipantError:
                already.append(label)
            except errors.ChatAdminRequiredError:
                failed.append(f"{label} (need admin)")
            except Exception as exc:
                failed.append(f"{label} ({type(exc).__name__})")
            await asyncio.sleep(BOT_ACTION_DELAY)
        lines = [f"🤖 **{'ADD BOTS DONE'}**"]
        if added:
            lines.append(f"✅ **{'Added'}:** " + ", ".join(added))
        if already:
            lines.append(f"ℹ️ **{'Already here'}:** " + ", ".join(already))
        if failed:
            lines.append(f"❌ **{'Failed'}:** " + ", ".join(failed))
        await eor(event, "\n".join(lines))

    @client.on(events.NewMessage(pattern=command_pattern(r"^leave$")))
    async def leave_cmd(event):
        if not await check_auth_or_reply(event):
            return
        chat, is_super = await get_group_chat(event)
        if chat is None:
            return await eor(event, f"❌ {'This command only works inside a group'}")
        await eor(event, f"⏳ {'Removing bots...'}")
        try:
            if is_super:
                members = await client.get_participants(
                    chat, filter=types.ChannelParticipantsBots
                )
            else:
                members = await client.get_participants(chat)
        except Exception:
            members = []
        targets = [
            m for m in members
            if getattr(m, "bot", False)
            and (LEAVE_REMOVES_ALL_BOTS or str(m.id) in saved_bots)
        ]
        removed, failed = [], []
        for bot in targets:
            label = f"@{bot.username}" if bot.username else (bot.first_name or str(bot.id))
            try:
                try:
                    await client.kick_participant(chat, bot)
                except FloodWaitError as exc:
                    await asyncio.sleep(min(exc.seconds, 60))
                    await client.kick_participant(chat, bot)
                removed.append(label)
            except Exception as exc:
                failed.append(f"{label} ({type(exc).__name__})")
            await asyncio.sleep(BOT_ACTION_DELAY)
        lines = [f"👋 **{'LEAVING GROUP'}**"]
        if removed:
            lines.append(f"🗑️ **{'Bots removed'}:** " + ", ".join(removed))
        if failed:
            lines.append(f"❌ **{'Could not remove'}:** " + ", ".join(failed))
        if not targets:
            lines.append(f"ℹ️ {'No saved bots found in this group'}")
        await eor(event, "\n".join(lines))
        await asyncio.sleep((AUTO_DELETE_DELAY or 0) + 1)
        try:
            await client.delete_dialog(chat)
        except Exception as exc:
            try:
                await _fav_call(client.send_message, 1, chat, f"❌ {'Could not leave'}: `{exc}`")
            except Exception:
                pass

    # ═══════════════════════════════════════════════════════
    #   GAME  (/over / setovervideo / setmenuvideo / setmenupfp)
    # ═══════════════════════════════════════════════════════

    menu_pfp_file = f"menu_pfp_{user_id}.jpg"
    menu_video_file = f"menu_video_{user_id}.mp4"
    over_video_file = f"over_video_{user_id}.mp4"

    @client.on(events.NewMessage(pattern=command_pattern(r"^/over(?:\s+(.+))?$")))
    async def over_cmd(event):
        if not await check_auth_or_reply(event):
            return
        name = (event.pattern_match.group(1) or "Player").strip()
        text = (
            f"      ✦ {'Ranveer'} x {'Immo'} ✦\n\n"
            f"        ⚡ **{name}** ⚡\n\n"
            f"𝓨𝓸𝓾 𝓵𝓸𝓼𝓽 𝓶𝓯"

        )
        if os.path.exists(over_video_file):
            try:
                await client.send_file(event.chat_id, over_video_file, caption=text)
                return
            except Exception:
                pass
        await eor(event, text)

    @client.on(events.NewMessage(pattern=command_pattern(r"^setovervideo$")))
    async def setovervideo_cmd(event):
        if not await is_owner_check(event):
            return await check_auth_or_reply(event)
        replied = await event.get_reply_message()
        if replied is None or not replied.video:
            return await eor(
                event,
                f"❌ {'Reply to a video with'} `{'setovervideo'}`",
            )
        await replied.download_media(file=over_video_file)
        await eor(event, f"✅ {'Over video set!'}")

    @client.on(events.NewMessage(pattern=command_pattern(r"^setmenuvideo$")))
    async def setmenuvideo_cmd(event):
        if not await is_owner_check(event):
            return await check_auth_or_reply(event)
        replied = await event.get_reply_message()
        if replied is None or not replied.video:
            return await eor(
                event,
                f"❌ {'Reply to a video with'} `{'setmenuvideo'}`",
            )
        await replied.download_media(file=menu_video_file)
        await eor(event, f"✅ {'Menu video set!'}")

    @client.on(events.NewMessage(pattern=command_pattern(r"^setmenupfp$")))
    async def setmenupfp_cmd(event):
        if not await is_owner_check(event):
            return await check_auth_or_reply(event)
        replied = await event.get_reply_message()
        if replied is None or not replied.photo:
            return await eor(
                event,
                f"❌ {'Reply to a photo with'} `{'setmenupfp'}`",
            )
        await replied.download_media(file=menu_pfp_file)
        await eor(event, f"✅ {'Menu PFP set!'}")

    # ═══════════════════════════════════════════════════════
    #   JOKE LOOP
    # ═══════════════════════════════════════════════════════

    joke_texts = [
    "{name} ka dimaag WiFi jaisa hai, signal kabhi nahi aata 😂",
    "Mummy: Padhai kar lo! {name}: Main toh sapno mein topper hoon 😭",
    "{name} itna innocent hai ki Google bhi isse search karta hai 🤣",
    "Teacher: Homework kahan hai? {name}: Sir, homework ne mujhe block kar diya 😭",
    "{name} ki speed dekhkar kachhua bhi motivation leta hai 🐢",
    "Zindagi mein do hi tension hain, ek paisa aur doosra {name} ka drama 😂",
    "{name} ka confidence NASA se bhi bahar hai 🚀",
    "Aaj ka gyaan: {name} se behas karna apna internet waste karna hai 🤡",
    "{name} online toh rehta hai, bas akal offline hai 😭",
    "Papa: Kuch ban kar dikhao! {name}: Meme ban gaya hoon 😂",
    "{name} ki kismat itni kharab hai ki umbrella mein bhi baarish aa jaati hai ☔",
    "Doctor: Aapko aaram ki zarurat hai. {name}: Pehle meri notifications ka ilaaj karo 😹",
    "{name} ka attitude premium hai, par dimaag free trial wala 🤣",
    "Exam mein {name} ka paper dekhkar questions bhi confuse ho gaye 😭",
    "{name} ko samajhna easy nahi, impossible ka Hindi version hai 🤡",
    "Breaking news: {name} ne aaj bina wajah overthinking ki 😂",
    "{name} ka logic sunke calculator ne bhi resign kar diya 🧮",
    "Duniya gol hai, par {name} ki harkatein square hain 😭",
    "{name} itna busy hai ki khud ko reply dena bhool gaya 💀",
    "Aakhirkaar {name} ne kuch achieve kiya… sabko pareshaan karne mein gold medal 🥇",
    ]

    @client.on(events.NewMessage(pattern=command_pattern(r"^joke$")))
    async def joke_cmd(event):
        if not await check_auth_or_reply(event):
            return
        replied = await event.get_reply_message()
        if replied is None:
            return await eor(event, f"❌ {'Reply to a user with'} `{'joke'}`")
        sender = await replied.get_sender()
        if isinstance(sender, types.User):
            target_name = sender.first_name or sender.username or str(sender.id)
        else:
            target_name = "you"
        target_fancy = target_name
        chat_id = event.chat_id
        if chat_id in joke_tasks:
            return await eor(
                event,
                f"😂 {'Joke loop already running. Use'} `{'stopjoke'}`",
            )

        async def action():
            text = random.choice(joke_texts).replace("{name}", target_fancy)
            try:
                await _fav_call(replied.reply, 0, text)
            except FloodWaitError as exc:
                await asyncio.sleep(exc.seconds + 1)

        joke_tasks[chat_id] = asyncio.create_task(
            run_loop(joke_tasks, chat_id, action, "Joke")
        )
        await eor(event, (
            f"╭──────────────────────────╮\n"
            f"│   {'Joke Loop'} 😂   │\n"
            f"╰──────────────────────────╯\n\n"
            f"✅ {'Started (every'} {loop_state['delay']:g}s)\n"
            f"🎯 {'Target'}: **{target_name}**\n"
            f"🛑 {'Use'} `{'stopjoke'}` {'to stop'}"
        ))

    # ═══════════════════════════════════════════════════════
    #   ERR LOOP (English abuse)
    # ═══════════════════════════════════════════════════════

    err_texts = [
    "{name} ƬЄƦƳ ƁӇЄƝ ƘƖ ƁƛƬЄƝ 👻😹",
    "{name} ƬЄƦƖ Mƛƛ ƊƖ ƁƛƬЄƝ 😭",
    "{name} ƬƲ ԼƛƊЄƓƛ ƘƳƛ ӇƲMƧЄ 😭🤣",
    "{name} ƬЄƦƖ ƁƛƬЄƝ ƧЄ ƊƦƛMƛ ƝӇƖ ƇӇԼЄƓƛ 💔😂",
    "{name} ƧƠƇӇ ƛƓƛƦ MЄƦƛ ƖƝƬЄƦƥƦЄƬƛƬƖƠƝ ƓԼƛƬ ӇƠ ƓƛƳƛ ƬƠ ƘƳƛ ƘƦԼЄƓƛ 😻",
    "{name} ƛƇӇƛ ƛƇӇƛ ӇƛƧƲ ƘƳƛ ƬЄƦЄ MSG ƤЄ 💘💪🏻😂",
    "{name} ƛƝƊӇƛ Ӈ ƘƳƛ MC 😉",
    "{name} ƁƛƊЄ ƊЄƦ ƇӇԼ ƦӇƛ ӇƛƖ 🤢👍🏻",
    "{name} ƧƲƝ ƠƳ ƬЄƦƖ ƁƛƬЄƝ ӇƛƖ ƁƛƛƬ ƘӇƬM 🐽",
    ]

    @client.on(events.NewMessage(pattern=command_pattern(r"^err$")))
    async def err_cmd(event):
        if not await check_auth_or_reply(event):
            return
        replied = await event.get_reply_message()
        if replied is None:
            return await eor(event, f"❌ {'Reply to a user with'} `{'err'}`")
        sender = await replied.get_sender()
        if isinstance(sender, types.User):
            target_name = sender.first_name or sender.username or str(sender.id)
        else:
            target_name = "you"
        target_fancy = target_name
        chat_id = event.chat_id
        if chat_id in err_tasks:
            return await eor(
                event,
                f"🤬 {'Err loop already running. Use'} `{'serr'}`",
            )

        async def action():
            text = random.choice(err_texts).replace("{name}", target_fancy)
            try:
                await _fav_call(replied.reply, 0, text)
            except FloodWaitError as exc:
                await asyncio.sleep(exc.seconds + 1)

        err_tasks[chat_id] = asyncio.create_task(
            run_loop(err_tasks, chat_id, action, "Err")
        )
        await eor(event, (
            f"𝓐𝓫𝓾𝓼𝓲𝓿𝓮 𝓻𝓪𝓲𝓭 𝓼𝓽𝓪𝓻𝓽𝓮𝓭"
        ))

    # ═══════════════════════════════════════════════════════
    #   SONG  (YouTube download via yt-dlp)
    # ═══════════════════════════════════════════════════════

    @client.on(events.NewMessage(pattern=command_pattern(r"^song(?:\s+(.+))?$")))
    async def song_cmd(event):
        if not await check_auth_or_reply(event):
            return
        query = (event.pattern_match.group(1) or "").strip()
        if not query:
            return await eor(event, f"Usage: `{'song'} <song name>`")
        await eor(event, f"⏳ {'Searching and downloading...'}")
        try:
            import yt_dlp
        except ImportError:
            return await eor(
                event,
                f"❌ {'yt-dlp not installed. Run:'} `pip install yt-dlp`",
            )
        try:
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': f'{USERS_DIR}/{user_id}_song.%(ext)s',
                'noplaylist': True,
                'quiet': True,
                'no_warnings': True,
            }
            # yt-dlp is blocking — run in executor to avoid blocking the loop
            def _download():
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(f"ytsearch1:{query}", download=True)
                    if not info.get('entries'):
                        return None, None
                    video = info['entries'][0]
                    return video, ydl.prepare_filename(video)

            video, file_path = await asyncio.to_thread(_download)
            if not video or not file_path:
                return await eor(event, f"❌ {'No results found'}")
            await client.send_file(
                event.chat_id,
                file_path,
                caption=f"🎵 **{video.get('title', query)}**\n\n💜 {'Ranveer'} x {'Immo'}",
            )
            try:
                os.remove(file_path)
            except Exception:
                pass
        except Exception as exc:
            await eor(event, f"❌ {'Download failed'}: `{exc}`")

    # ═══════════════════════════════════════════════════════
    #   VC  (joinvc / leavevc)
    # ═══════════════════════════════════════════════════════

    # ✅ FIX #7: proper imports for voice chat
    try:
        from telethon.tl.functions.channels import GetFullChannelRequest
        from telethon.tl.functions.phone import (
            JoinGroupCallRequest, LeaveGroupCallRequest,
        )
        from telethon.tl.types import (
            DataJSON, PhoneCall, InputGroupCall,
        )
        _VC_AVAILABLE = True
    except Exception:
        _VC_AVAILABLE = False
        logger.warning(f"Voice-chat modules not available for {user_id}")

    @client.on(events.NewMessage(pattern=command_pattern(r"^joinvc$")))
    async def joinvc_cmd(event):
        if not await check_auth_or_reply(event):
            return
        if not _VC_AVAILABLE:
            return await eor(event, f"❌ {'Voice chat modules not installed'}")
        chat = await event.get_chat()
        if not isinstance(chat, types.Channel) or not getattr(chat, "megagroup", False):
            return await eor(event, f"❌ {'This command only works in a supergroup'}")
        try:
            full = await client(GetFullChannelRequest(chat))
            call = full.full_chat.call
            if not call:
                return await eor(event, f"❌ {'No active voice chat in this group'}")

            # Create a minimal join payload (muted)
            payload = (
                '{"ufrag":"' + os.urandom(4).hex() + '",'
                '"pwd":"' + os.urandom(8).hex() + '",'
                '"ssrc":' + str(random.randint(1, 0xFFFFFFFF)) + '}'
            )
            # Build InputGroupCall from the PhoneCall
            input_call = InputGroupCall(
                id=call.id, access_hash=call.access_hash,
            )
            try:
                await client(JoinGroupCallRequest(
                    call=input_call,
                    join_as=await client.get_me(input_peer=True),
                    params=DataJSON(data=payload),
                    muted=True,
                    video_stopped=True,
                ))
                await eor(event, f"✅ {'Joined voice chat (muted)'}")
            except errors.RPCError as exc:
                await eor(event, f"❌ {'Could not join VC'}: `{exc}`")
        except Exception as exc:
            await eor(event, f"❌ {'Could not join VC'}: `{exc}`")

    @client.on(events.NewMessage(pattern=command_pattern(r"^leavevc$")))
    async def leavevc_cmd(event):
        if not await check_auth_or_reply(event):
            return
        if not _VC_AVAILABLE:
            return await eor(event, f"❌ {'Voice chat modules not installed'}")
        chat = await event.get_chat()
        if not isinstance(chat, types.Channel) or not getattr(chat, "megagroup", False):
            return await eor(event, f"❌ {'This command only works in a supergroup'}")
        try:
            full = await client(GetFullChannelRequest(chat))
            call = full.full_chat.call
            if not call:
                return await eor(event, f"ℹ️ {'No active voice chat'}")
            input_call = InputGroupCall(id=call.id, access_hash=call.access_hash)
            await client(LeaveGroupCallRequest(call=input_call, source=0))
            await eor(event, f"👋 {'Left voice chat'}")
        except Exception as exc:
            await eor(event, f"❌ {'Could not leave VC'}: `{exc}`")

    # ═══════════════════════════════════════════════════════
    #   MENUS  (menu + menu1..menu12)
    # ═══════════════════════════════════════════════════════

    def menu_header(num, title, emoji):
        return (
            f"╭──────────────────────────╮\n"
            f"│   💜 {fancy('Ranveer')} x {fancy('Immo')} 💜   │\n"
            f"│       {emoji} {fancy('MENU')} {num} {emoji}       │\n"
            f"╰──────────────────────────╯\n\n"
            f"✨ **{fancy(title)}**\n\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
        )

    def menu_footer():
        return (
            f"\n━━━━━━━━━━━━━━━━━━━━\n"
            f"💜 {fancy('Powered by')} {fancy('Ranveer')} x {fancy('Immo')}"
        )

    async def send_menu(event, text):
        if os.path.exists(menu_pfp_file):
            try:
                await client.send_file(event.chat_id, menu_pfp_file, caption=text)
                return
            except Exception:
                pass
        if os.path.exists(menu_video_file):
            try:
                await client.send_file(event.chat_id, menu_video_file, caption=text)
                return
            except Exception:
                pass
        await eor(event, text)

    @client.on(events.NewMessage(pattern=command_pattern(r"^menu$")))
    async def menu_index_cmd(event):
        if not await check_auth_or_reply(event):
            return
        text = (
            f"╭━━━ 💠  𝙎𝙔𝙎𝙏𝙀𝙈 💠 ━━━╮\n"
    f"│      𝙍𝘼𝙉𝙑𝙀𝙀𝙍 × 𝙄𝙈𝙈𝙊      │\n"
    f"├━━━━━━━━━━━━━━━━━━━━━━┤\n"
    f"│ 🚀 𝙈𝘼𝙄𝙉𝙁𝙍𝘼𝙈𝙀 𝙊𝙉𝙇𝙄𝙉𝙀 │\n"
    f"│ ⚡ 𝘾𝙊𝙈𝙈𝘼𝙉𝘿 𝘿𝙄𝙍𝙀𝘾𝙏𝙊𝙍𝙔 │\n"
    f"├━━━━━━━━━━━━━━━━━━━━━━┤\n"
    f"│ 𝟬𝟭  › 𝙢𝙚𝙣𝙪𝟭   ⚡ 𝘽𝙖𝙨𝙞𝙘\n"
    f"│ 𝟬𝟮  › 𝙢𝙚𝙣𝙪𝟮   🌙 𝘼𝙁𝙆\n"
    f"│ 𝟬𝟯  › 𝙢𝙚𝙣𝙪𝟯   😀 𝙍𝙚𝙖𝙘𝙩\n"
    f"│ 𝟬𝟰  › 𝙢𝙚𝙣𝙪𝟰   🔇 𝙈𝙪𝙩𝙚\n"
    f"│ 𝟬𝟱  › 𝙢𝙚𝙣𝙪𝟱   🔁 𝙇𝙤𝙤𝙥𝙨\n"
    f"│ 𝟬𝟲  › 𝙢𝙚𝙣𝙪𝟲   ⚔️ 𝙍𝙖𝙞𝙙\n"
    f"│ 𝟬𝟳  › 𝙢𝙚𝙣𝙪𝟳   🪪 𝙋𝙧𝙤𝙛𝙞𝙡𝙚\n"
    f"│ 𝟬𝟴  › 𝙢𝙚𝙣𝙪𝟴   🧹 𝘾𝙡𝙚𝙖𝙣\n"
    f"│ 𝟬𝟵  › 𝙢𝙚𝙣𝙪𝟵   👑 𝙎𝙪𝙙𝙤\n"
    f"│ 𝟭𝟬 › 𝙢𝙚𝙣𝙪𝟭𝟬  ➕ 𝙂𝙧𝙤𝙪𝙥\n"
    f"│ 𝟭𝟭 › 𝙢𝙚𝙣𝙪𝟭𝟭  🤖 𝘽𝙤𝙩𝙨\n"
    f"│ 𝟭𝟮 › 𝙢𝙚𝙣𝙪𝟭𝟮  🎮 𝙂𝙖𝙢𝙚\n"
    f"├━━━━━━━━━━━━━━━━━━━━━━┤\n"
    f"│ 💜 𝙍𝘼𝙉𝙑𝙀𝙀𝙍 × 𝙄𝙈𝙈𝙊 💜 │\n"
    f"╰━━━━━━━━━━━━━━━━━━━━━━╯"
        )
        await send_menu(event, text)

    @client.on(events.NewMessage(pattern=command_pattern(r"^menu1$")))
    async def menu1_cmd(event):
        if not await check_auth_or_reply(event):
            return
        text = menu_header(1, "BASIC COMMANDS", "⚡") + (
            f"▸ `ping` — {fancy('latency')}\n"
            f"▸ `alive` — {fancy('bot status')}\n"
            f"▸ `id` — {fancy('chat and user id')}\n"
            f"▸ `info` — {fancy('account info')}\n"
            f"▸ `time` — {fancy('current time')}\n"
            f"▸ `calc <expr>` — {fancy('calculate')}\n"
            f"▸ `font <text>` — {fancy('fancy font')}\n"
        ) + menu_footer()
        await send_menu(event, text)

    @client.on(events.NewMessage(pattern=command_pattern(r"^menu2$")))
    async def menu2_cmd(event):
        if not await check_auth_or_reply(event):
            return
        text = menu_header(2, "AFK COMMANDS", "🌙") + (
            f"▸ `afk [reason]` — {fancy('go afk')}\n"
            f"▸ `back` — {fancy('come back')}\n"
        ) + menu_footer()
        await send_menu(event, text)

    @client.on(events.NewMessage(pattern=command_pattern(r"^menu3$")))
    async def menu3_cmd(event):
        if not await check_auth_or_reply(event):
            return
        text = menu_header(3, "REACT COMMANDS", "😀") + (
            f"▸ `react <emoji>` — {fancy('auto react')}\n"
            f"▸ `reactoff` — {fancy('stop react')}\n"
        ) + menu_footer()
        await send_menu(event, text)

    @client.on(events.NewMessage(pattern=command_pattern(r"^menu4$")))
    async def menu4_cmd(event):
        if not await check_auth_or_reply(event):
            return
        text = menu_header(4, "MUTE COMMANDS", "🔇") + (
            f"▸ `mute` — {fancy('mute chat/user')}\n"
            f"▸ `unmute` — {fancy('unmute')}\n"
            f"▸ `mutelist` — {fancy('list mutes')}\n"
            f"▸ `globalmute` — {fancy('mute everywhere')}\n"
            f"▸ `globalunmute` — {fancy('unmute everywhere')}\n"
            f"▸ `globallist` — {fancy('global mutes')}\n"
        ) + menu_footer()
        await send_menu(event, text)

    @client.on(events.NewMessage(pattern=command_pattern(r"^menu5$")))
    async def menu5_cmd(event):
        if not await check_auth_or_reply(event):
            return
        text = menu_header(5, "LOOPS COMMANDS", "🔁") + (
            f"▸ `forwardloop` — {fancy('forward loop')}\n"
            f"▸ `spam <text>` — {fancy('spam loop')}\n"
            f"▸ `replyloop <text>` — {fancy('reply loop')}\n"
            f"▸ `showloop` — {fancy('show loop')}\n"
            f"▸ `setdelay <sec>` — {fancy('set delay')}\n"
            f"▸ `stopforward` — {fancy('stop forward')}\n"
            f"▸ `stopreply` — {fancy('stop reply')}\n"
            f"▸ `stopshow` — {fancy('stop show')}\n"
            f"▸ `stopall` — {fancy('stop everything')}\n"
        ) + menu_footer()
        await send_menu(event, text)

    @client.on(events.NewMessage(pattern=command_pattern(r"^menu6$")))
    async def menu6_cmd(event):
        if not await check_auth_or_reply(event):
            return
        text = menu_header(6, "RAID COMMANDS", "⚔️") + (
            f"▸ `raidreply` — {fancy('raid reply loop')}\n"
            f"▸ `rapidraid` — {fancy('rapid raid')}\n"
            f"▸ `stopraid` — {fancy('stop raid')}\n"
            f"▸ `joke` — {fancy('joke loop')}\n"
            f"▸ `stopjoke` — {fancy('stop joke')}\n"
            f"▸ `err` — {fancy('abuse loop')}\n"
            f"▸ `serr` — {fancy('stop abuse')}\n"
        ) + menu_footer()
        await send_menu(event, text)

    @client.on(events.NewMessage(pattern=command_pattern(r"^menu7$")))
    async def menu7_cmd(event):
        if not await check_auth_or_reply(event):
            return
        text = menu_header(7, "PROFILE COMMANDS", "🪪") + (
            f"▸ `copy` — {fancy('clone profile')}\n"
            f"▸ `bck` — {fancy('restore profile')}\n"
        ) + menu_footer()
        await send_menu(event, text)

    @client.on(events.NewMessage(pattern=command_pattern(r"^menu8$")))
    async def menu8_cmd(event):
        if not await check_auth_or_reply(event):
            return
        text = menu_header(8, "CLEAN COMMANDS", "🧹") + (
            f"▸ `delmine` — {fancy('delete my msgs')}\n"
            f"▸ `purge <n>` — {fancy('delete last n')}\n"
        ) + menu_footer()
        await send_menu(event, text)

    @client.on(events.NewMessage(pattern=command_pattern(r"^menu9$")))
    async def menu9_cmd(event):
        if not await check_auth_or_reply(event):
            return
        text = menu_header(9, "SUDO COMMANDS", "👑") + (
            f"▸ `addsudo` — {fancy('grant access')}\n"
            f"▸ `delsudo` — {fancy('revoke access')}\n"
            f"▸ `sudoers` — {fancy('list sudos')}\n"
        ) + menu_footer()
        await send_menu(event, text)

    @client.on(events.NewMessage(pattern=command_pattern(r"^menu10$")))
    async def menu10_cmd(event):
        if not await check_auth_or_reply(event):
            return
        text = menu_header(10, "GROUP COMMANDS", "➕") + (
            f"▸ `uth <user>` — {fancy('add to group')}\n"
            f"▸ `addids <link>` — {fancy('join all hosted ids (owner)')}\n"
        ) + menu_footer()
        await send_menu(event, text)

    @client.on(events.NewMessage(pattern=command_pattern(r"^menu11$")))
    async def menu11_cmd(event):
        if not await check_auth_or_reply(event):
            return
        text = menu_header(11, "BOTS COMMANDS", "🤖") + (
            f"▸ `savebot @b1 @b2` — {fancy('save bots')}\n"
            f"▸ `rembot @b1` — {fancy('remove bots')}\n"
            f"▸ `bots` — {fancy('list saved')}\n"
            f"▸ `addbots` — {fancy('add saved bots')}\n"
            f"▸ `leave` — {fancy('kick bots and leave')}\n"
        ) + menu_footer()
        await send_menu(event, text)

    @client.on(events.NewMessage(pattern=command_pattern(r"^menu12$")))
    async def menu12_cmd(event):
        if not await check_auth_or_reply(event):
            return
        text = menu_header(12, "GAME COMMANDS", "🎮") + (
            f"▸ `/over <name>` — {fancy('game over')}\n"
            f"▸ `setovervideo` — {fancy('set over video')}\n"
            f"▸ `setmenuvideo` — {fancy('set menu video')}\n"
            f"▸ `setmenupfp` — {fancy('set menu pfp')}\n"
            f"▸ `song <name>` — {fancy('download song')}\n"
            f"▸ `joinvc` — {fancy('join voice chat')}\n"
            f"▸ `leavevc` — {fancy('leave voice chat')}\n"
        ) + menu_footer()
        await send_menu(event, text)

    # ═══ END OF PART 3 ═══
    logger.info(f"✅ Part 3 handlers registered for {user_id}")

# ═══════════════════════════════════════════════════════════════
#                    Mᴀɴᴀɢᴇʀ Bᴏᴛ  (module level)
# ═══════════════════════════════════════════════════════════════

bot = TelegramClient("manager_bot_session", MANAGER_API_ID, MANAGER_API_HASH)
USER_REG_DATA: Dict[int, Dict] = {}


# ─── Helper: check if a user already has a hosted session ───
def _user_already_hosted(uid: int) -> bool:
    return str(uid) in ACTIVE_CLIENTS or str(uid) in load_db()


# ─── Main menu builder (shared) ───
def _build_main_menu(uid: int):
    if uid in OWNER_IDS:
        buttons = [
            [Button.inline("🚀 𝐇𝐨𝐬𝐭 𝐘𝐨𝐮𝐫 𝐔𝐬𝐞𝐫𝐛𝐨𝐭", data="host_bot")],
            [Button.inline("📊 𝐒𝐭𝐚𝐭𝐮𝐬", data="status")],
            [Button.inline("👥 𝐌𝐞𝐦𝐛𝐞𝐫𝐬", data="list_members")],
            [Button.inline("🔒 𝐋𝐨𝐠𝐨𝐮𝐭", data="logout")],
        ]
    else:
        buttons = [
            [Button.inline("🚀 𝐇𝐨𝐬𝐭 𝐘𝐨𝐮𝐫 𝐔𝐬𝐞𝐫𝐛𝐨𝐭", data="host_bot")],
            [Button.inline("📊 𝐒𝐭𝐚𝐭𝐮𝐬", data="status")],
            [Button.inline("🔒 𝐋𝐨𝐠𝐨𝐮𝐭", data="logout")],
        ]
    welcome = (
        f"╭──────────────────────────╮\n"
        f"│   💜 {BRAND} 💜   │\n"
        f"╰──────────────────────────╯\n\n"
        f"✨ **{fancy('Your Bot. Your Control.')}**\n\n"
        f"⚡ {fancy('Simple')}  •  {fancy('Smart')}  •  {fancy('Secure')}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{fancy('Choose an option below to begin.')}"
    )
    return welcome, buttons


# ═══════════════════════════════════════════════════════════════
#   /start
# ═══════════════════════════════════════════════════════════════

@bot.on(events.NewMessage(pattern=r"^/start$"))
async def bot_start(event):
    if not event.is_private:
        return
    uid = event.sender_id
    USER_REG_DATA.pop(uid, None)
    welcome, buttons = _build_main_menu(uid)
    await event.reply(welcome, buttons=buttons)


# ═══════════════════════════════════════════════════════════════
#   Callbacks
# ═══════════════════════════════════════════════════════════════

@bot.on(events.CallbackQuery(data=b"status"))
async def status_cb(event):
    await event.answer()
    db = load_db()
    uptime = str(timedelta(seconds=int(time.time() - START_TIME)))
    text = (
        f"╭──────────────────────────╮\n"
        f"│  📊 {fancy('SYSTEM STATUS')}  │\n"
        f"╰──────────────────────────╯\n\n"
        f"🟢 {fancy('Manager')}: **Online**\n"
        f"⏳ {fancy('Uptime')}: `{uptime}`\n"
        f"👥 {fancy('Users')}: `{len(db)}`\n"
        f"🤖 {fancy('Active')}: `{len(ACTIVE_CLIENTS)}`"
    )
    await event.edit(text, buttons=[[Button.inline("🔙 𝐁𝐚𝐜𝐤", data="main_menu")]])


@bot.on(events.CallbackQuery(data=b"main_menu"))
async def main_menu_cb(event):
    await event.answer()
    uid = event.sender_id
    USER_REG_DATA.pop(uid, None)
    welcome, buttons = _build_main_menu(uid)
    await event.edit(welcome, buttons=buttons)


@bot.on(events.CallbackQuery(data=b"host_bot"))
async def host_cb(event):
    await event.answer()
    uid = event.sender_id
    if _user_already_hosted(uid):
        return await event.edit(
            f"⚠️ {fancy('You already have a hosted userbot.')}\n\n"
            f"{fancy('Use Logout to reset it first.')}",
            buttons=[[Button.inline("🔙 𝐁𝐚𝐜𝐤", data="main_menu")]],
        )
    USER_REG_DATA[uid] = {"step": "api_id"}
    await event.edit(
        f"╭──────────────────────────╮\n"
        f"│  🚀 {fancy('HOST YOUR BOT')}  │\n"
        f"╰──────────────────────────╯\n\n"
        f"{fancy('Step 1/4')}\n\n"
        f"👉 {fancy('Send your API ID')}\n"
        f"(numbers only, from my.telegram.org)",
        buttons=[[Button.inline("❌ 𝐂𝐚𝐧𝐜𝐞𝐥", data="main_menu")]],
        link_preview=False,
    )


@bot.on(events.CallbackQuery(data=b"list_members"))
async def list_members_cb(event):
    if event.sender_id not in OWNER_IDS:
        return await event.answer("❌ Owner only!", alert=True)
    await event.answer()
    db = load_db()
    if not db:
        return await event.edit(
            f"⚠️ {fancy('No users have hosted yet')}",
            buttons=[[Button.inline("🔙 𝐁𝐚𝐜𝐤", data="main_menu")]],
        )
    lines = [
        f"╭──────────────────────────╮",
        f"│  👥 {fancy('MEMBERS')}  │",
        f"╰──────────────────────────╯", "",
    ]
    for i, (uid, data) in enumerate(db.items(), 1):
        name = data.get("first_name", "Unknown")
        username = data.get("username", "")
        status = "🟢" if uid in ACTIVE_CLIENTS else "🔴"
        suffix = f" (@{username})" if username else ""
        lines.append(f"{i}. {status} **{name}**{suffix} — `{uid}`")
    await event.edit(
        "\n".join(lines),
        buttons=[[Button.inline("🔙 𝐁𝐚𝐜𝐤", data="main_menu")]],
    )


@bot.on(events.CallbackQuery(data=b"logout"))
async def logout_cb(event):
    await event.answer()
    uid = event.sender_id
    USER_REG_DATA.pop(uid, None)
    if str(uid) in ACTIVE_CLIENTS:
        await stop_hosted_client(str(uid))
    # ✅ also remove session from DB so user can re-host
    db = load_db()
    if str(uid) in db:
        db.pop(str(uid), None)
        save_db(db)
    await event.edit(
        f"💙 {fancy('Successfully logged out / reset.')}\n"
        f"{fancy('Send /start again.')}",
        buttons=[[Button.inline("🔙 𝐁𝐚𝐜𝐤", data="main_menu")]],
    )


# ═══════════════════════════════════════════════════════════════
#   Wizard  (api_id → api_hash → phone → otp → [2FA password])
# ═══════════════════════════════════════════════════════════════

# Temp client per-user (during OTP flow)
WIZARD_CLIENTS: Dict[int, TelegramClient] = {}


def _otp_buttons():
    """Buttons shown while the user is entering a Telegram login code."""
    return [
        [Button.inline("🔄 𝐑𝐞𝐬𝐞𝐧𝐝 𝐂𝐨𝐝𝐞", data=b"otp_resend")],
        [Button.inline("❌ 𝐂𝐚𝐧𝐜𝐞𝐥", data=b"main_menu")],
    ]


@bot.on(events.CallbackQuery(data=b"otp_resend"))
async def otp_resend_cb(event):
    uid = event.sender_id
    data = USER_REG_DATA.get(uid)
    client = WIZARD_CLIENTS.get(uid)

    if not data or data.get("step") != "otp" or client is None:
        await event.answer("Login session expired. Start again.", alert=True)
        return

    await event.answer("Requesting a fresh code…")
    try:
        sent = await client.send_code_request(data["phone"])
        data["phone_code_hash"] = sent.phone_code_hash
        await event.edit(
            f"📩 **{fancy('NEW LOGIN CODE SENT')}**\n\n"
            f"{fancy('Enter the latest code you received.')}\n"
            f"{fancy('If Telegram limits another request, wait before retrying.')}\n\n"
            f"{fancy('Your login session is being kept active.')}",
            buttons=_otp_buttons(),
        )
    except FloodWaitError as exc:
        await event.edit(
            f"⏳ {fancy('Telegram asks you to wait')} **{exc.seconds} seconds** "
            f"{fancy('before requesting another code.')}",
            buttons=_otp_buttons(),
        )
    except Exception as exc:
        await event.edit(
            f"❌ {fancy('Could not resend the code')}: `{exc}`",
            buttons=_otp_buttons(),
        )


async def _finalize_login(uid: int, event, client: TelegramClient):
    """After successful auth, save session to DB and start hosted client."""
    try:
        me = await client.get_me()
    except Exception as exc:
        return await event.reply(f"❌ {fancy('Could not fetch profile')}: `{exc}`")

    session_str = client.session.save()
    db = load_db()
    db[str(uid)] = {
        "session": session_str,
        "api_id": USER_REG_DATA[uid]["api_id"],
        "api_hash": USER_REG_DATA[uid]["api_hash"],
        "first_name": me.first_name or "",
        "username": me.username or "",
        "phone": USER_REG_DATA[uid].get("phone", ""),
        "hosted_at": datetime.now().isoformat(),
    }
    save_db(db)

    # Register handlers on this very client
    register_userbot_handlers(client, str(uid))
    ACTIVE_CLIENTS[str(uid)] = client
    HOSTED_USERS.add(uid)

    USER_REG_DATA.pop(uid, None)
    WIZARD_CLIENTS.pop(uid, None)

    await event.reply(
        f"╭──────────────────────────╮\n"
        f"│  ✅ {fancy('LOGIN SUCCESS')}  │\n"
        f"╰──────────────────────────╯\n\n"
        f"👤 {fancy('Name')}: **{me.first_name or 'Unknown'}**\n"
        f"🆔 {fancy('ID')}: `{me.id}`\n"
        f"🤖 {fancy('Userbot is now live!')}\n\n"
        f"📝 {fancy('Open your userbot chat and send')} `menu`\n"
        f"💜 {fancy('Powered by')} {BRAND}",
        buttons=[[Button.inline("🔙 𝐁𝐚𝐜𝐤", data="main_menu")]],
    )


@bot.on(events.NewMessage())
async def bot_wizard(event):
    if not event.is_private:
        return
    uid = event.sender_id
    text = (event.raw_text or "").strip()

    # Global /start reset
    if text.startswith("/start"):
        USER_REG_DATA.pop(uid, None)
        # if wizard client exists, disconnect to avoid leaking
        old = WIZARD_CLIENTS.pop(uid, None)
        if old:
            try:
                await old.disconnect()
            except Exception:
                pass
        return

    if uid not in USER_REG_DATA:
        return

    state = USER_REG_DATA[uid]["step"]
    back_btn = [[Button.inline("❌ 𝐂𝐚𝐧𝐜𝐞𝐥", data="main_menu")]]

    # ── STEP 1: api_id ──
    if state == "api_id":
        try:
            USER_REG_DATA[uid]["api_id"] = int(text)
        except ValueError:
            return await event.reply(
                f"❌ {fancy('API ID must be numbers only. Send again:')}",
                buttons=back_btn,
            )
        USER_REG_DATA[uid]["step"] = "api_hash"
        await event.reply(
            f"╭──────────────────────────╮\n"
            f"│  ✅ {fancy('API ID SAVED')}  │\n"
            f"╰──────────────────────────╯\n\n"
            f"{fancy('Step 2/4')}\n\n"
            f"👉 {fancy('Now send your API Hash')}",
            buttons=back_btn, link_preview=False,
        )
        return

    # ── STEP 2: api_hash ──
    if state == "api_hash":
        if len(text) < 20:
            return await event.reply(
                f"❌ {fancy('API Hash looks invalid. Send again:')}",
                buttons=back_btn,
            )
        USER_REG_DATA[uid]["api_hash"] = text
        USER_REG_DATA[uid]["step"] = "phone"
        await event.reply(
            f"╭──────────────────────────╮\n"
            f"│  ✅ {fancy('API HASH SAVED')}  │\n"
            f"╰──────────────────────────╯\n\n"
            f"{fancy('Step 3/4')}\n\n"
            f"👉 {fancy('Send your Phone Number')}\n"
            f"(example: `+919876543210`)",
            buttons=back_btn,
        )
        return

    # ── STEP 3: phone → send OTP ──
    if state == "phone":
        if not re.match(r"^\+\d{6,15}$", text):
            return await event.reply(
                f"❌ {fancy('Invalid phone. Must start with + and country code. Send again:')}",
                buttons=back_btn,
            )
        USER_REG_DATA[uid]["phone"] = text
        msg = await event.reply(f"⏳ {fancy('Connecting and sending OTP...')}")
        try:
            c = TelegramClient(
                StringSession(),
                USER_REG_DATA[uid]["api_id"],
                USER_REG_DATA[uid]["api_hash"],
            )
            await c.connect()
            sent = await c.send_code_request(text)
            USER_REG_DATA[uid]["phone_code_hash"] = sent.phone_code_hash
            USER_REG_DATA[uid]["step"] = "otp"
            WIZARD_CLIENTS[uid] = c
            await msg.edit(
                f"╭──────────────────────────╮\n"
                f"│  📩 {fancy('OTP SENT')}  │\n"
                f"╰──────────────────────────╯\n\n"
                f"{fancy('Step 4/4')}\n\n"
                f"👉 {fancy('Send the OTP you received')}\n"
                f"(check Telegram / SMS)\n\n"
                f"{fancy('If it expires, tap Resend Code.')} ",
                buttons=_otp_buttons(),
            )
        except (PhoneNumberInvalidError, PhoneNumberBannedError):
            await c.disconnect()
            await msg.edit(f"❌ {fancy('Invalid or banned phone number.')}", buttons=back_btn)
            USER_REG_DATA[uid]["step"] = "phone"
        except ApiIdInvalidError:
            await c.disconnect()
            await msg.edit(
                f"❌ {fancy('Invalid API ID / HASH. Start again with /start.')}",
                buttons=back_btn,
            )
            USER_REG_DATA.pop(uid, None)
        except Exception as exc:
            await c.disconnect()
            await msg.edit(f"❌ {fancy('Error sending OTP')}: `{exc}`", buttons=back_btn)
        return

    # ── STEP 4: OTP ──
    if state == "otp":
        c = WIZARD_CLIENTS.get(uid)
        if c is None:
            USER_REG_DATA.pop(uid, None)
            return await event.reply(
                f"❌ {fancy('Session lost. Send /start again.')}",
                buttons=back_btn,
            )
        otp_code = re.sub(r"\D", "", text)  # accept "1 2 3 4 5" style too
        if not otp_code:
            return await event.reply(
                f"❌ {fancy('Send the numeric OTP.')}", buttons=back_btn
            )
        msg = await event.reply(f"⏳ {fancy('Verifying OTP...')}")
        try:
            await c.sign_in(
                phone=USER_REG_DATA[uid]["phone"],
                code=otp_code,
                phone_code_hash=USER_REG_DATA[uid]["phone_code_hash"],
            )
        except SessionPasswordNeededError:
            USER_REG_DATA[uid]["step"] = "password"
            return await msg.edit(
                f"╭──────────────────────────╮\n"
                f"│  🔐 {fancy('2FA REQUIRED')}  │\n"
                f"╰──────────────────────────╯\n\n"
                f"👉 {fancy('Send your 2FA password')}",
                buttons=back_btn,
            )
        except PhoneCodeInvalidError:
            return await msg.edit(
                f"❌ {fancy('Wrong code. Check the latest Telegram code and try again:')}",
                buttons=_otp_buttons(),
            )
        except PhoneCodeExpiredError:
            # Telegram controls the OTP lifetime; keep the wizard session and
            # let the user request a fresh code without re-entering API details.
            return await msg.edit(
                f"⌛ {fancy('This code expired. Tap Resend Code to request a fresh one.')}",
                buttons=_otp_buttons(),
            )
        except Exception as exc:
            return await msg.edit(
                f"❌ {fancy('Sign-in failed')}: `{exc}`", buttons=back_btn
            )
        # success — finalize
        await _finalize_login(uid, event, c)
        return

    # ── STEP 5: 2FA password ──
    if state == "password":
        c = WIZARD_CLIENTS.get(uid)
        if c is None:
            USER_REG_DATA.pop(uid, None)
            return await event.reply(
                f"❌ {fancy('Session lost. Send /start again.')}",
                buttons=back_btn,
            )
        msg = await event.reply(f"⏳ {fancy('Checking 2FA password...')}")
        try:
            await c.sign_in(password=text)
        except Exception as exc:
            return await msg.edit(
                f"❌ {fancy('Wrong 2FA password')}: `{exc}`", buttons=back_btn
            )
        await _finalize_login(uid, event, c)
        return


# ═══════════════════════════════════════════════════════════════
#                    Mᴀɪɴ
# ═══════════════════════════════════════════════════════════════
# IMPORTANT: Do not create a second `bot` here.
# All /start, callback, and wizard handlers above are registered on the
# manager_bot_session client created earlier. Reusing that same instance is
# required or those handlers will never receive updates.
async def main():
    logger.info(f"🚀 Starting {BRAND}...")

    if not BOT_TOKEN or not MANAGER_API_ID or not MANAGER_API_HASH:
        raise RuntimeError(
            "Missing BOT_TOKEN, MANAGER_API_ID, or MANAGER_API_HASH environment variable."
        )

    # 1) Start the same manager bot instance that owns all registered handlers
    await bot.start(bot_token=BOT_TOKEN)
    me = await bot.get_me()
    logger.info(f"✅ Manager bot online as @{me.username or me.id}")

    # 2) Start all previously-hosted userbots
    await start_all_hosted()
    logger.info(f"✅ Hosted userbots online: {len(ACTIVE_CLIENTS)}")

    # 3) Keep running
    logger.info("🟢 Listening for updates...")
    await bot.run_until_disconnected()
# ═══════════════════════════════════════════════════════════════
#   LOGIN COMMANDS (/login, /otp, /pass) — isi file mein
# ═══════════════════════════════════════════════════════════════
# NOTE: Ye ek alag "bot" client chahiye jo commands sune.
# Agar aapke paas bot client pehle se hai, uska variable yahan
# `bot` ki jagah use karo (jaise `client`, `app`, etc.)

# ── Example: agar aapke paas `bot` naam ka TelegramClient hai ──
# Neeche `bot` ko apne bot client variable se replace karo.

@bot.on(events.NewMessage(pattern=r"^/login(?:\s+(\+\d+))?$"))
async def login_cmd(event):
    phone = event.pattern_match.group(1)
    if not phone:
        await event.reply("Usage: `/login +919876543210`")
        return
    user_id = event.sender_id
    ok, msg = await request_otp(str(user_id), phone, MANAGER_API_ID, MANAGER_API_HASH)
    if ok:
        await event.reply("📩 OTP bhej diya.\nAb code bhejo: `/otp 12345`")
    else:
        await event.reply(msg)


@bot.on(events.NewMessage(pattern=r"^/otp(?:\s+(\d+))?$"))
async def otp_cmd(event):
    code = event.pattern_match.group(1)
    if not code:
        await event.reply("Usage: `/otp 12345`")
        return
    user_id = event.sender_id
    status, data = await verify_otp(str(user_id), code)
    if status == "ok":
        await event.reply("✅ Login successful! Userbot start ho gaya.")
    elif status == "need_password":
        await event.reply("🔐 2FA enabled hai.\nPassword bhejo: `/pass <your_password>`")
    else:
        await event.reply(data)


@bot.on(events.NewMessage(pattern=r"^/pass(?:\s+(.+))?$"))
async def pass_cmd(event):
    password = event.pattern_match.group(1)
    if not password:
        await event.reply("Usage: `/pass your_password`")
        return
    user_id = event.sender_id
    status, data = await verify_password(str(user_id), password)
    if status == "ok":
        await event.reply("✅ 2FA password sahi! Login complete.")
    else:
        await event.reply(data)
# ═══════════════════════════════════════════════════════════════
#                    Entry Point
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Stopped gracefully.")
    except Exception as exc:
        logger.exception(f"💥 Fatal error: {exc}")
        sys.exit(1)                