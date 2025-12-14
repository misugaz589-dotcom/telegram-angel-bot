import telebot
import json
import os

TOKEN = "8296190335:AAENbJ2hsZ0KdvNHPa23-LiVet69o1liXEM"
bot = telebot.TeleBot(TOKEN)

DATA_FILE = "points.json"

# ====== Wczytaj / zapisz punkty ======
def load_points():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_points(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

points = load_points()

# ====== Sprawdzenie admina ======
def is_admin(chat_id, user_id):
    admins = bot.get_chat_administrators(chat_id)
    return any(admin.user.id == user_id for admin in admins)

# ====== +1 +2 +X ======
@bot.message_handler(func=lambda m: m.text and m.text.startswith("+"))
def add_points(message):
    if not message.reply_to_message:
        return

    if not is_admin(message.chat.id, message.from_user.id):
        return

    try:
        value = int(message.text.replace("+", ""))
    except:
        return

    user = message.reply_to_message.from_user
    uid = str(user.id)

    if uid not in points:
        points[uid] = {
            "name": user.first_name,
            "points": 0
        }

    points[uid]["points"] += value
    save_points(points)

    bot.reply_to(
        message,
        f"{user.first_name} ➜ +{value} добра"
    )

# ====== рейтинг (ODPOWIEDŹ NA WIADOMOŚĆ) ======
@bot.message_handler(func=lambda m: m.text and m.text.lower() == "рейтинг")
def rating(message):
    if not message.reply_to_message:
        return

    user = message.reply_to_message.from_user
    uid = str(user.id)

    score = points.get(uid, {}).get("points", 0)

    bot.reply_to(
        message,
        f"{user.first_name}: добра на {score} %"
    )

# ====== ангели групи ======
@bot.message_handler(func=lambda m: m.text and m.text.lower() == "ангели групи")
def angels(message):
    if not is_admin(message.chat.id, message.from_user.id):
        return

    result = []
    for user in points.values():
        if user["points"] > 0:
            result.append(f"{user['name']} — {user['points']} %")

    if not result:
        bot.reply_to(message, "Немає ангелів 😈")
    else:
        bot.reply_to(
            message,
            "😇 Ангели групи:\n" + "\n".join(result)
        )

# ====== START ======
bot.infinity_polling()
