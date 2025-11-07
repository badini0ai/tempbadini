from flask import Flask
from threading import Thread
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import requests
import json
import os

app = Flask(__name__)
# --- ل ڤێرە دەستکاریێ بکە ---
CHANNEL_USERNAME = "peivak"  # یوزەرنەیمێ کەنالێ خوە ل ڤێرە بنڤیسە بێی @
CHANNEL_URL = f"https://t.me/{CHANNEL_USERNAME}" 
# --- dawî ya destkarî kirinê ---

bot = telebot.TeleBot('8125908309:AAFffjm7mKzyeQY3rOEexnLCj8AED6c5IfU')
admin = "5041489551"

#=========== فەنکشنێن پشکنینا کەنالی ===========
def check_channel_membership(user_id):
    try:
        member = bot.get_chat_member(f"@{CHANNEL_USERNAME}", user_id)
        if member.status in ['left', 'kicked']:
            return False
        return True
    except Exception as e:
        print(f"Error checking membership for {user_id}: {e}")
        return False

def gen_join_channel_markup():
    markup = InlineKeyboardMarkup()
    markup.row_width = 1
    markup.add(InlineKeyboardButton("جۆینی کەنالی ببە", url=CHANNEL_URL))
    return markup
#================================================

def file_exists(file_path):
    return os.path.exists(file_path)

if not os.path.exists("admin"):
    os.makedirs("admin")

files_to_create = ["admin/mail.txt", "admin/total.txt"]
for file_path in files_to_create:
    if not os.path.exists(file_path):
        with open(file_path, 'w') as f:
            f.write("0")


@bot.message_handler(commands=['start'])
def handle_start(message):
    user_id = message.from_user.id
    
    if not check_channel_membership(user_id):
        bot.send_message(user_id, "بۆ بکارئینانا ڤی بوتی، هیڤی دکەم سەرەتا جۆینی کەنالێ مە ببە.", reply_markup=gen_join_channel_markup())
        return

    fname = message.from_user.first_name
    lname = message.from_user.last_name

    users_directory = "admin/users/"
    if not os.path.exists(users_directory):
        os.makedirs(users_directory)

    if not file_exists(f"{users_directory}{user_id}.json"):
        bot.send_message(admin, f"<b>🆕 بەکارهێنەرەکێ نوی ل بوتێ تە\n\nID یا بەکارهێنەری : {user_id}\n\nناڤێ ئێکێ: {fname}\n\nناڤێ دویێ: {lname}</b>", parse_mode='HTML')
        open(f"{users_directory}{user_id}.json", "w").close()

    mess = f"<b>👋 سلاڤ {fname} بخێرهاتی بۆ بوتێ @{bot.get_me().username}\n\nژلایێ: @ashte_barwari</b>"
    keyboard_markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, selective=True)
    keyboard_markup.row("📧 ئیمەیلێ من")
    keyboard_markup.row("📧 دروستکرنا ئیمەیلەکێ نوی", "📨 سندوقا نامەیان")
    keyboard_markup.row("📊 ئامار")
    bot.send_message(user_id, mess, reply_markup=keyboard_markup, parse_mode='HTML')

@bot.message_handler(func=lambda message: message.text in ['📧 دروستکرنا ئیمەیلەکێ نوی', '📧 ئیمەیلێ من', '📨 سندوقا نامەیان', '📊 ئامار'])
def handle_all_buttons(message):
    user_id = message.from_user.id

    if not check_channel_membership(user_id):
        bot.send_message(user_id, "بۆ بکارئینانا ڤی بوتی، هیڤی دکەم سەرەتا جۆینی کەنالێ مە ببە.", reply_markup=gen_join_channel_markup())
        return

    if message.text == '📧 دروستکرنا ئیمەیلەکێ نوی':
        generate_email(message)
    elif message.text == '📧 ئیمەیلێ من':
        get_user_email(message)
    elif message.text == '📨 سندوقا نامەیان':
        check_inbox(message)
    elif message.text == '📊 ئامار':
        bot_status(message)

def generate_email(message):
    user_id = message.from_user.id
    url = "https://api.internal.temp-mail.io/api/v3/email/new"
    headers = {"Content-Type": "application/json"}
    data = {"min_name_length": 10, "max_name_length": 10}

    response = requests.post(url, headers=headers, data=json.dumps(data))
    if response.status_code == 200:
        email = response.json()['email']
        bot.send_message(user_id, f"<b>ئیمەیلێ تە ب سەرکەفتیانە هاتە دروستکرن\n{email}</b>", parse_mode='HTML')
        with open(f"admin/mail{user_id}.json", "w") as mail_file:
            mail_file.write(json.dumps({"email": email}))
        h = int(open("admin/mail.txt").read()) + 1
        with open("admin/mail.txt", "w") as mail_count_file:
            mail_count_file.write(str(h))
    else:
        bot.send_message(user_id, "<b>کێشەیەک د دروستکرنا ئیمەیلیدا رویدا</b>", parse_mode='HTML')

def get_user_email(message):
    user_id = message.from_user.id
    file_path = f"admin/mail{user_id}.json"
    if file_exists(file_path):
        email = json.load(open(file_path))['email']
        bot.send_message(user_id, f"<b>ئیمەیلێ تە☞\n\n{email}</b>", parse_mode='HTML')
    else:
        bot.send_message(user_id, "<b>❌️ چ ئیمەیل نەهاتینە دروستکرن</b>", parse_mode='HTML')

def check_inbox(message):
    user_id = message.from_user.id
    file_path = f"admin/mail{user_id}.json"
    if file_exists(file_path):
        email = json.load(open(file_path))['email']
        response = requests.get(f"https://api.internal.temp-mail.io/api/v3/email/{email}/messages")
        if len(response.text) < 8:
            bot.send_message(user_id, "❌️ چ نامە نەهاتینە")
        else:
            emails = json.loads(response.text)
            for data in emails:
                msg = f"<b>نامەیەکا نوی\n\nID: {data['id']}\n\nبابەت: {data['subject']}\n\nتێکست: {data['body_text']}</b>"
                bot.send_message(user_id, msg, parse_mode='HTML')
    else:
        bot.send_message(user_id, "<b>⛔️ هیڤی دکەم، سەرەتا ئیمەیلەکێ دروست بکە</b>", parse_mode='HTML')

def bot_status(message):
    user_id = message.from_user.id
    tmail = int(open("admin/mail.txt").read())
    usr = int(open("admin/total.txt").read())
    img_url = "https://quickchart.io/chart?bkg=white&c={'type':'bar','data':{'labels':[''],'datasets':[{'label':'Total-Users','data':[" + str(usr) + "]},{'label':'Total-Mail Created','data':[" + str(tmail) + "]}]}}"

    caption = f"📊 ئامارێن بوتی\n\n📟 کۆما گشتی یا ئیمەیلێن هاتینە دروستکرن : {tmail}\n✅️ کۆما گشتی یا بەکارهێنەران : {usr}\n\nژلایێ: @ashte_barwari"
    bot.send_photo(user_id, img_url, caption=caption)

@bot.message_handler(commands=['broadcast'])
def broadcast_command(message):
    if str(message.from_user.id) == admin:
        bot.send_message(message.chat.id, "وێ نامێ بنڤیسە یا تە دڤێت بۆ هەمی بەکارهێنەران فرێکەی. 🗣️")
        bot.register_next_step_handler(message, send_broadcast)
    else:
        bot.send_message(message.chat.id, "تۆ دەستهەلاتا بکارئینانا ڤێ فەرمانێ نینە. ⛔️")

def send_broadcast(message):
    broadcast_text = message.text
    users_directory = "admin/users/"
    user_ids = [file.split('.')[0] for file in os.listdir(users_directory)]

    for user_id in user_ids:
        try:
            bot.send_message(user_id, broadcast_text)
        except Exception as e:
            print(f"❌فرێکرنا نامێ بۆ بەکارهێنەرێ {user_id} سەرنەکەفت: {e}")

    bot.send_message(admin, "نامە بۆ هەمی بەکارهێنەرێن بوتی هاتە فرێکرن! 📣")

@app.route('/')
def index():
    return "Alive"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

keep_alive()
bot.polling()
