import logging
import re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

BOT_TOKEN = "9226589394:AAH99URfXVbp6yE6OIGVjgwP7w9Dlfr-Llw"
ADMIN_ID = 5818467624

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)

CATALOG = {
    "cat_data": {
        "title": " Data Plans (ဒေတာသီးသန့်)",
        "items": {
            "d1": ("1 GB (3 Day)", "900 ks"),
            "d2": ("1 GB (1 Month)", "1,050 ks"),
            "d3": ("2 GB (1 Month)", "2,000 ks"),
            "d4": ("5 GB (15 Day)", "4,400 ks"),
            "d5": ("5 GB (1 Month)", "4,800 ks"),
            "d6": ("10 GB (30 Day)", "8,500 ks"),
            "d7": ("15 GB (60 Day)", "12,500 ks"),
            "d8": ("1.2 GB (YouTube Only)", "980 ks"),
            "d9": ("1.2 GB (Telegram Only)", "980 ks"),
        },
    },
    "cat_combo": {
        "title": " Combo & Big Plans (Data + Min)",
        "items": {
            "c1": ("1.6GB + 17min Onnet", "1,900 ks"),
            "c2": ("15K Plan: 15G + On 8000m + SMS 5000 (1M)", "13,600 ks"),
            "c3": ("20K Plan: 40G + On 250m + Any 25m (1M)", "17,900 ks"),
            "c4": ("25K Plan: 40G + On 1400m + SMS 8000 (1M)", "22,500 ks"),
            "c5": ("30K Plan: 120 GB Data Only (1M)", "27,000 ks"),
        },
    },
    "cat_min": {
        "title": " Voice / Minute Plans (ဖုန်းပြောမိနစ်)",
        "items": {
            "m1": ("Onnet 13min + SMS (1 Day)", "200 ks"),
            "m2": ("Onnet 69min + SMS (7 Day)", "950 ks"),
            "m3": ("Onnet 138min + SMS (1 Month)", "1,900 ks"),
            "m4": ("Onnet 50 min", "500 ks"),
            "m5": ("Onnet 100 min", "900 ks"),
            "m6": ("Onnet 150 min", "1,300 ks"),
            "m7": ("Onnet 200 min", "1,700 ks"),
            "m8": ("Anynet 13 min (3 Day)", "290 ks"),
            "m9": ("Anynet 41 min (10 Day)", "880 ks"),
            "m10": ("Anynet 114 min (1 Month)", "2,400 ks"),
        },
    },
    "cat_pay": {
        "title": " Mytel Pay & E-Load",
        "items": {
            "p1": ("Mytel Pay 10,000 ks", "10,100 ks"),
            "p2": ("Mytel Pay Agent 50,000 ks", "50,300 ks"),
            "p3": ("Mytel Pay Agent 100,000 ks", "100,400 ks"),
            "p4": ("Mytel E-load 10,500 ks", "10,000 ks"),
        },
    },
    "cat_bill": {
        "title": " Mytel Bill (ဖုန်းဘေလ်)",
        "items": {
            "b1": ("Mytel Bill 1,000 ks", "980 ks"),
            "b2": ("Mytel Bill 5,000 ks (အနည်းဆုံး)", "4,800 ks"),
            "b3": ("Mytel Bill 10,000 ks", "9,600 ks"),
        },
    },
}

PAYMENT_TEXT = (
    " ငွေလွှဲရန် အကောင့်\n"
    "\n"
    " `09695433033` (BO BO HAN)\n"
    "\n"
    " မှာယူပုံ အဆင့်ဆင့်\n"
    "၁။ အပေါ်ပါ နံပါတ်သို့ ကျသင့်ငွေ လွှဲပေးပါ။\n"
    "၂။ ငွေလွှဲပြီးကြောင်း Screenshot (ပြေစာ) နှင့် ထည့်ပေးရမည့် ဖုန်းနံပါတ် ကို ဒီ Chat ထဲသို့ ပို့ပေးပါ။"
)

def format_phones_for_copy(text: str) -> str:
    phones = re.findall(r"(?:09|\+?959)\d{7,9}", text)
    if not phones:
        return ""
    unique_phones = list(dict.fromkeys(phones))
    return "\n".join(f" `{ph}`" for ph in unique_phones)

def get_main_menu_keyboard(user_id: int = 0):
    keyboard = [
        [InlineKeyboardButton(" Data Plans (ဒေတာသီးသန့်)", callback_data="cat_data")],
        [InlineKeyboardButton(" Combo & Big Plans (15K-30K)", callback_data="cat_combo")],
        [InlineKeyboardButton(" Minute Plans (ဖုန်းပြောမိနစ်)", callback_data="cat_min")],
        [InlineKeyboardButton(" Mytel Pay & E-Load", callback_data="cat_pay")],
        [InlineKeyboardButton(" Mytel Bill (ဖုန်းဘေလ်)", callback_data="cat_bill")],
        [InlineKeyboardButton(" Admin ထံ စာပို့မည်", callback_data="msg_admin")],
    ]
    if user_id == ADMIN_ID:
        keyboard.append([InlineKeyboardButton(" ဈေးနှုန်းပြင်မည်", callback_data="edit_price_menu")])
    return InlineKeyboardMarkup(keyboard)

def get_quick_menu_keyboard(user_id: int = 0):
    rows = [
        [InlineKeyboardButton(" အမျိုးအစားများ ကြည့်ရန် (Menu)", callback_data="main_menu")],
        [InlineKeyboardButton(" Admin ထံ စာပို့မည်", callback_data="msg_admin")],
    ]
    if user_id == ADMIN_ID:
        rows.append([InlineKeyboardButton(" ဈေးနှုန်းပြင်မည်", callback_data="edit_price_menu")])
    return InlineKeyboardMarkup(rows)

def get_done_buyer_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(" Data မရောက်သေးပါ", callback_data="not_received")],
        [InlineKeyboardButton(" Admin ထံ စာပို့မည်", callback_data="msg_admin")],
        [InlineKeyboardButton(" အမျိုးအစားများ ကြည့်ရန် (Menu)", callback_data="main_menu")],
    ])

def get_admin_order_keyboard(buyer_id: int):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(" ငွေလွှဲ အတည်ပြုမည်", callback_data=f"payok_{buyer_id}"),
            InlineKeyboardButton(" ပယ်ချမည်", callback_data=f"no_{buyer_id}"),
        ],
        [
            InlineKeyboardButton(" ဖုန်းနံပါတ် ထပ်ပို့ခိုင်းမည်", callback_data=f"askph_{buyer_id}"),
            InlineKeyboardButton(" စာပြန်ပို့မည်", callback_data=f"reply_{buyer_id}"),
        ],
        [InlineKeyboardButton(" ဈေးနှုန်းပြင်မည်", callback_data="edit_price_menu")],
    ])

def get_admin_deliver_keyboard(buyer_id: int):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(" ထည့်ပေးပြီးပါပြီ", callback_data=f"done_{buyer_id}")],
        [
            InlineKeyboardButton(" ဖုန်းနံပါတ် ထပ်ပို့ခိုင်းမည်", callback_data=f"askph_{buyer_id}"),
            InlineKeyboardButton(" စာပြန်ပို့မည်", callback_data=f"reply_{buyer_id}"),
        ],
        [InlineKeyboardButton(" ပယ်ချမည်", callback_data=f"no_{buyer_id}")],
        [InlineKeyboardButton(" ဈေးနှုန်းပြင်မည်", callback_data="edit_price_menu")],
    ])

def get_admin_alert_keyboard(buyer_id: int):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(" ထည့်ပေးပြီးပါပြီ", callback_data=f"done_{buyer_id}"),
            InlineKeyboardButton(" စာပြန်ပို့မည်", callback_data=f"reply_{buyer_id}"),
        ],
        [InlineKeyboardButton(" ဈေးနှုန်းပြင်မည်", callback_data="edit_price_menu")],
    ])

async def send_menu_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id if update.effective_user else 0
    context.user_data.clear()
    welcome_text = (
        " မင်္ဂလာပါ Mytel Plan & Bill အရောင်း Bot မှ ကြိုဆိုပါတယ် \n\n"
        "ဝယ်ယူလိုသော အမျိုးအစားကို အောက်ပါခလုတ်များမှ ရွေးချယ်နှိပ်ပါ "
    )
    if update.callback_query:
        await update.callback_query.message.reply_text(
            welcome_text, reply_markup=get_main_menu_keyboard(uid)
        )
    else:
        await update.message.reply_text(
            welcome_text, reply_markup=get_main_menu_keyboard(uid)
        )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_menu_message(update, context)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    uid = query.from_user.id

    if data == "edit_price_menu":
        if uid != ADMIN_ID:
            await query.answer("Admin သာ နှိပ်ခွင့်ရှိပါသည်။", show_alert=True)
            return
        await query.answer()
        kb = []
        for cat_key, cat_data in CATALOG.items():
            kb.append([InlineKeyboardButton(cat_data["title"], callback_data=f"pcat_{cat_key}")])
        kb.append([InlineKeyboardButton(" နောက်သို့ (Main Menu)", callback_data="main_menu")])
        await query.edit_message_text(
            "ဈေးနှုန်းပြင်လိုသော အမျိုးအစားကို ရွေးပါ—",
            reply_markup=InlineKeyboardMarkup(kb),
        )
        return

    if data.startswith("pcat_"):
        if uid != ADMIN_ID:
            await query.answer("Admin သာ နှိပ်ခွင့်ရှိပါသည်။", show_alert=True)
            return
        await query.answer()
        cat_key = data.removeprefix("pcat_")
        category = CATALOG.get(cat_key)
        if not category:
            return
        kb = []
        for item_id, (name, price) in category["items"].items():
            kb.append([
                InlineKeyboardButton(f"{name} ({price})", callback_data=f"pset_{cat_key}_{item_id}")
            ])
        kb.append([InlineKeyboardButton(" နောက်သို့", callback_data="edit_price_menu")])
        await query.edit_message_text(
            f"{category['title']}\n\nဈေးနှုန်းပြင်လိုသော Plan ကို နှိပ်ပါ—",
            reply_markup=InlineKeyboardMarkup(kb),
        )
        return

    if data.startswith("pset_"):
        if uid != ADMIN_ID:
            await query.answer("Admin သာ နှိပ်ခွင့်ရှိပါသည်။", show_alert=True)
            return
        await query.answer("ဈေးနှုန်းအသစ် ရိုက်ပို့ရန် အသင့်ဖြစ်ပါပြီ")
        payload = data.removeprefix("pset_")
        cat_key, item_id = payload.rsplit("_", 1)
        item_name, cur_price = CATALOG[cat_key]["items"][item_id]
        context.user_data["editing_price"] = (cat_key, item_id)
        await query.message.reply_text(
            f"**{item_name}** (လက်ရှိဈေး: {cur_price})\n"
            f"ဈေးနှုန်းအသစ်ကို ရိုက်ပို့ပါ (ဥပမာ— `950 ks`)",
            parse_mode="Markdown",
        )
        return

    if data == "msg_admin":
        context.user_data["sending_to_admin"] = True
        await query.answer("Admin ထံ စာပို့ရန် အသင့်ဖြစ်ပါပြီ")
        await query.message.reply_text(
            " **Admin ထံ ပို့လိုသော စာသား (သို့မဟုတ် ဖုန်းနံပါတ်) ကို ရိုက်ပို့ပေးပါ **",
            parse_mode="Markdown",
        )
        return

    if data == "not_received":
        await query.answer("Admin ထံ အကြောင်းကြားပေးလိုက်ပါပြီ")
        buyer = query.from_user
        username = f"@{buyer.username}" if buyer.username else "Username မရှိပါ"
        last_item = context.user_data.get("selected_item", "မသိရသေးပါ")

        admin_alert = (
            " Data / Package မရောက်သေးကြောင်း အကြောင်းကြားချက်!\n"
            "\n"
            f" ဝယ်သူ : {buyer.full_name} ({username})\n"
            f" User ID : `{buyer.id}`\n"
            f" နောက်ဆုံးရွေးထားမှု : {last_item}\n"
            "\n"
            "ဝယ်သူဘက်မှ Data မရောက်သေးပါဟု နှိပ်ထားပါသည်။"
        )
        try:
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=admin_alert,
                reply_markup=get_admin_alert_keyboard(buyer.id),
                parse_mode="Markdown",
            )
        except Exception as e:
            logging.warning(f"Failed to alert admin: {e}")

        await query.message.reply_text(
            " Data / Package မရောက်သေးကြောင်း Admin ထံ အကြောင်းကြားပေးလိုက်ပါပြီ။\n"
            "Admin မှ ပြန်လည်စစ်ဆေးပေးပါမည် ခင်ဗျာ။",
            reply_markup=get_quick_menu_keyboard(uid),
        )
        return

    if data.startswith("reply_"):
        if query.from_user.id != ADMIN_ID:
            await query.answer("Admin သာ နှိပ်ခွင့်ရှိပါသည်။", show_alert=True)
            return

        buyer_id = int(data.split("_", 1)[1])
        context.user_data["replying_to_buyer_id"] = buyer_id
        await query.answer("စာပြန်ပို့ရန် အသင့်ဖြစ်ပါပြီ")
        await query.message.reply_text(
            f" ဝယ်သူ ID `{buyer_id}` ထံ ပို့လိုသော စာသားကို ရိုက်ပို့ပေးပါ ",
            parse_mode="Markdown",
        )
        return

    if data.startswith("askph_"):
        if query.from_user.id != ADMIN_ID:
            await query.answer("Admin သာ နှိပ်ခွင့်ရှိပါသည်။", show_alert=True)
            return

        buyer_id = int(data.split("_", 1)[1])
        await query.answer("ဖုန်းနံပါတ် ထပ်ပို့ခိုင်းစာ ပို့လိုက်ပါပြီ")
        ask_msg = (
            " Data / Package ထည့်သွင်းပေးရမည့် ဖုန်းနံပါတ် မပါသေးပါ ခင်ဗျာ။\n\n"
            "ကျေးဇူးပြု၍ ထည့်ပေးရမည့် ဖုန်းနံပါတ်ကို ဒီ Chat ထဲမှာ ရိုက်ပို့ပေးပါ "
        )
        try:
            await context.bot.send_message(chat_id=buyer_id, text=ask_msg)
        except Exception as e:
            logging.warning(f"Failed to ask phone from {buyer_id}: {e}")

        is_caption = bool(query.message.caption)
        old_text = query.message.caption if is_caption else (query.message.text or "")
        next_kb = (
            get_admin_deliver_keyboard(buyer_id)
            if " ငွေလွှဲမှန်ကန်ကြောင်း အတည်ပြုပါပြီ။" in old_text
            else get_admin_order_keyboard(buyer_id)
        )
        try:
            if is_caption:
                await query.edit_message_caption(
                    caption=old_text + "\n\n ဖုန်းနံပါတ် ထပ်ပို့ခိုင်းပြီး",
                    reply_markup=next_kb,
                )
            else:
                await query.edit_message_text(
                    text=old_text + "\n\n ဖုန်းနံပါတ် ထပ်ပို့ခိုင်းပြီး",
                    reply_markup=next_kb,
                )
        except Exception as e:
            logging.warning(f"Failed to edit message on askph: {e}")
        return

    if data.startswith("payok_") or data.startswith("done_") or data.startswith("no_"):
        if query.from_user.id != ADMIN_ID:
            await query.answer("Admin သာ နှိပ်ခွင့်ရှိပါသည်။", show_alert=True)
            return

        action, buyer_id_str = data.split("_", 1)
        buyer_id = int(buyer_id_str)
        is_caption = bool(query.message.caption)
        old_text = query.message.caption if is_caption else (query.message.text or "")

        if action == "payok":
            await query.answer("ငွေလွှဲမှန်ကန်ကြောင်း အတည်ပြုပါပြီ။")
            buyer_msg = (
                " ငွေလွှဲမှန်ကန်ကြောင်း အတည်ပြုပါပြီ။ \n\n"
                "သင်မှာယူထားသော Package / Bill ကို ထည့်သွင်းပေးရန် ဆောင်ရွက်နေပါသည်။\n"
                "ခဏစောင့်ပေးပါ ခင်ဗျာ။"
            )
            new_text = old_text + "\n\n ငွေလွှဲမှန်ကန်ကြောင်း အတည်ပြုပါပြီ။"
            try:
                await context.bot.send_message(
                    chat_id=buyer_id,
                    text=buyer_msg,
                    reply_markup=get_quick_menu_keyboard(buyer_id),
                )
            except Exception as e:
                logging.warning(f"Failed to message buyer {buyer_id}: {e}")

            try:
                if is_caption:
                    await query.edit_message_caption(
                        caption=new_text,
                        reply_markup=get_admin_deliver_keyboard(buyer_id),
                    )
                else:
                    await query.edit_message_text(
                        text=new_text,
                        reply_markup=get_admin_deliver_keyboard(buyer_id),
                    )
            except Exception as e:
                logging.warning(f"Failed to edit message on payok: {e}")

        elif action == "done":
            await query.answer("ထည့်ပေးပြီးကြောင်း အတည်ပြုပါပြီ။")
            buyer_msg = (
                " ဝယ်ယူမှုအတွက် အထူးကျေးဇူးတင်ပါတယ် ခင်ဗျာ။ 🙏\n\n"
                "သင်မှာယူထားသော Data / Package / Bill ကို ထည့်သွင်းပေးပြီးပါပြီ။ \n"
                "Data မရောက်သေးပါက အောက်ပါခလုတ်ကို နှိပ်ပြီး အကြောင်းကြားနိုင်ပါတယ် "
            )
            new_text = old_text + "\n\n ထည့်ပေးပြီးပါပြီ"
            try:
                await context.bot.send_message(
                    chat_id=buyer_id,
                    text=buyer_msg,
                    reply_markup=get_done_buyer_keyboard(),
                )
            except Exception as e:
                logging.warning(f"Failed to message buyer {buyer_id}: {e}")

            try:
                if is_caption:
                    await query.edit_message_caption(
                        caption=new_text,
                        reply_markup=InlineKeyboardMarkup([]),
                    )
                else:
                    await query.edit_message_text(
                        text=new_text,
                        reply_markup=InlineKeyboardMarkup([]),
                    )
            except Exception as e:
                logging.warning(f"Failed to edit message on done: {e}")

        else:
            await query.answer("အော်ဒါ ပယ်ချပြီးပါပြီ")
            buyer_msg = (
                " အော်ဒါ ပယ်ချခံရပါသည် (Rejected) 🙏\n\n"
                "ပြေစာ သို့မဟုတ် ငွေပမာဏ/ဖုန်းနံပါတ် ပြန်စစ်ဆေးရန် လိုအပ်နေပါသည်။\n"
                "ပြန်လည်ဝယ်ယူရန် အောက်ပါခလုတ်ကို နှိပ်ပါ ခင်ဗျာ "
            )
            new_text = old_text + "\n\n ပယ်ချပြီး"
            try:
                await context.bot.send_message(
                    chat_id=buyer_id,
                    text=buyer_msg,
                    reply_markup=get_quick_menu_keyboard(buyer_id),
                )
            except Exception as e:
                logging.warning(f"Failed to message buyer {buyer_id}: {e}")

            try:
                if is_caption:
                    await query.edit_message_caption(
                        caption=new_text,
                        reply_markup=InlineKeyboardMarkup([]),
                    )
                else:
                    await query.edit_message_text(
                        text=new_text,
                        reply_markup=InlineKeyboardMarkup([]),
                    )
            except Exception as e:
                logging.warning(f"Failed to edit message on no: {e}")
        return

    await query.answer()

    if data == "main_menu":
        await send_menu_message(update, context)
        return

    if data in CATALOG:
        category = CATALOG[data]
        keyboard = []
        for item_id, (name, price) in category["items"].items():
            btn_text = f" {name}  {price}"
            keyboard.append([InlineKeyboardButton(btn_text, callback_data=f"buy_{data}_{item_id}")])
        keyboard.append([InlineKeyboardButton(" Admin ထံ စာပို့မည်", callback_data="msg_admin")])
        if uid == ADMIN_ID:
            keyboard.append([InlineKeyboardButton(" ဈေးနှုန်းပြင်မည်", callback_data="edit_price_menu")])
        keyboard.append([InlineKeyboardButton(" နောက်သို့ (Main Menu)", callback_data="main_menu")])
        await query.edit_message_text(
            f"{category['title']}\n\nဝယ်ယူလိုသော Package ကို နှိပ်ပါ ",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
        return

    if data.startswith("buy_"):
        payload = data.removeprefix("buy_")
        cat_key, item_id = payload.rsplit("_", 1)
        item_name, item_price = CATALOG[cat_key]["items"][item_id]
        context.user_data["selected_item"] = f"{item_name} ({item_price})"
        keyboard = [
            [InlineKeyboardButton(" အခြား Package ပြောင်းရွေးမည်", callback_data=cat_key)],
            [InlineKeyboardButton(" Admin ထံ စာပို့မည်", callback_data="msg_admin")],
            [InlineKeyboardButton(" ပင်မမီနူးသို့", callback_data="main_menu")],
        ]
        order_text = (
            f" သင်ရွေးချယ်ထားသော အမျိုးအစား\n"
            f" Package : {item_name}\n"
            f" ကျသင့်ငွေ : {item_price}\n\n"
            f"{PAYMENT_TEXT}"
        )
        await query.edit_message_text(
            order_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown"
        )

async def handle_receipt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    selected_item = context.user_data.get("selected_item", "Package မရွေးရသေးပါ (တိုက်ရိုက်ပို့သည်)")
    raw_caption = update.message.caption or ""
    caption_display = raw_caption or "မရေးထားပါ (ဖုန်းနံပါတ် ထပ်ပို့ပေးပါ)"
    username = f"@{user.username}" if user.username else "Username မရှိပါ"
    copy_block = format_phones_for_copy(raw_caption)
    copy_section = f"\n Copy ယူရန် ဖုန်းနံပါတ် :\n{copy_block}" if copy_block else ""

    admin_msg = (
        " အော်ဒါအသစ် ရောက်ရှိပါသည်!\n"
        "\n"
        f" ဝယ်သူ : {user.full_name} ({username})\n"
        f" User ID : `{user.id}`\n"
        f" မှာယူမှု : {selected_item}\n"
        f" ဖုန်းနံပါတ်/မှတ်ချက် : {caption_display}"
        f"{copy_section}\n"
        ""
    )

    photo_file_id = update.message.photo[-1].file_id
    await context.bot.send_photo(
        chat_id=ADMIN_ID,
        photo=photo_file_id,
        caption=admin_msg,
        reply_markup=get_admin_order_keyboard(user.id),
        parse_mode="Markdown",
    )

    await update.message.reply_text(
        " Admin မှ စစ်ဆေးပေးနေပါပြီ။ \n"
        "\n"
        f" မှာယူမှု : {selected_item}\n"
        f" ဖုန်းနံပါတ်/မှတ်ချက် : {caption_display}\n"
        "\n"
        "ဖုန်းနံပါတ် မထည့်ရသေးပါက ဒီ Chat ထဲမှာ ရိုက်ပို့ပေးထားနိုင်ပါတယ်။\n"
        "ထပ်မံ ဝယ်ယူလိုပါက အောက်ပါခလုတ်ကို နှိပ်ပါ ",
        reply_markup=get_quick_menu_keyboard(user.id),
    )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    msg_text = (update.message.text or "").strip()

    if user.id == ADMIN_ID and "editing_price" in context.user_data:
        cat_key, item_id = context.user_data.pop("editing_price")
        item_name, old_price = CATALOG[cat_key]["items"][item_id]
        CATALOG[cat_key]["items"][item_id] = (item_name, msg_text)
        await update.message.reply_text(
            f"**{item_name}**\nအဟောင်း: {old_price} -> အသစ်: **{msg_text}**\nပြင်ပြီးပါပြီ။",
            reply_markup=get_quick_menu_keyboard(user.id),
            parse_mode="Markdown",
        )
        return

    if user.id == ADMIN_ID and "replying_to_buyer_id" in context.user_data:
        target_buyer_id = context.user_data.pop("replying_to_buyer_id")
        try:
            await context.bot.send_message(
                chat_id=target_buyer_id,
                text=f" **Admin ထံမှ စာပြန်ကြားချက်**\n\n{msg_text}",
                reply_markup=get_quick_menu_keyboard(target_buyer_id),
                parse_mode="Markdown",
            )
            await update.message.reply_text(f" ဝယ်သူ `{target_buyer_id}` ထံ စာပို့ပြီးပါပြီ။", parse_mode="Markdown")
        except Exception as e:
            await update.message.reply_text(f" စာပို့မရပါ: {e}")
        return

    context.user_data.pop("sending_to_admin", None)
    username = f"@{user.username}" if user.username else user.full_name
    copy_block = format_phones_for_copy(msg_text)
    copy_line = f"\n Copy: {copy_block}" if copy_block else ""

    if "selected_item" in context.user_data:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f" {username} (`{user.id}`) ထံမှ ဖုန်းနံပါတ်/စာသား :\n{msg_text}{copy_line}",
            reply_markup=get_admin_deliver_keyboard(user.id),
            parse_mode="Markdown",
        )
        await update.message.reply_text(
            " ဖုန်းနံပါတ်/မှတ်ချက်ကို Admin ထံ ပို့ပေးလိုက်ပါပြီ ခင်ဗျာ။\n"
            "ငွေလွှဲပြေစာ (Photo) မပို့ရသေးပါက ပြေစာပုံပါ ထပ်ပို့ပေးပါ။",
            reply_markup=get_quick_menu_keyboard(user.id),
        )
    else:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f" {username} (`{user.id}`) ထံမှ စာသား :\n{msg_text}{copy_line}",
            reply_markup=get_admin_deliver_keyboard(user.id),
            parse_mode="Markdown",
        )
        await update.message.reply_text(
            " သင့်စာသားကို Admin ထံ ပို့ပေးလိုက်ပါပြီ ခင်ဗျာ။\n"
            "ဈေးဝယ်ရန် အောက်ပါခလုတ်ကို နှိပ်ပါ ",
            reply_markup=get_quick_menu_keyboard(user.id),
        )

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logging.error("Exception while handling an update:", exc_info=context.error)

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.PHOTO, handle_receipt))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.add_error_handler(error_handler)
    print("Bot စတင် အလုပ်လုပ်နေပါပြီ...")
    app.run_polling()

if __name__ == "__main__":
    main()
