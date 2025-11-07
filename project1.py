from flask import Flask
import telebot
import csv
from datetime import datetime 


TOKEN = "7974575715:AAF0N-Kmd_JZCIJuebvGFU1mIW6JXnHyWfk"
bot = telebot.TeleBot(TOKEN)

BOOK_FILE = "book.csv"



with open(BOOK_FILE, "x", encoding="utf-8-sig", newline='') as f:
    writer = csv.writer(f)
    writer.writerow(["user_id", "username", "film", "time", "date"])
  


movies = [
    {"id": 1, "name": "فیلم 1: انتقام جویان", "times": [
        {"t": "1404/08/10 - 18:00", "max": 5, "booked": 0},
        {"t": "1404/08/10 - 20:30", "max": 5, "booked": 0}
    ]},
    {"id": 2, "name": "فیلم 2: ماتریکس", "times": [
        {"t": "1404/08/11 - 17:00", "max": 5, "booked": 0},
        {"t": "1404/08/10 - 20:30", "max": 5, "booked": 0}
        
    ]},
    {"id": 3, "name": "فیلم 3: فسیل", "times": [
        {"t": "1404/08/10 - 16:30", "max": 5, "booked": 0},
        {"t": "1404/08/10 - 20:30", "max": 5, "booked": 0}
    ]},
    {"id": 4, "name": "فیلم 4: هتل", "times": [
        {"t": "1404/08/11 - 18:00", "max": 5, "booked": 0},
        {"t": "1404/08/10 - 20:30", "max": 5, "booked": 0}
    ]}
]


def save_book(user_id, username, film, time_str):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(BOOK_FILE, "a", encoding="utf-8-sig", newline='') as f:
        writer = csv.writer(f)
        writer.writerow([user_id, username, film, time_str, now])
    print(f"✅ ذخیره شد: {username} - {film} ({time_str})")


@bot.message_handler(commands=['start'])
def start(m):
    btn = telebot.types.KeyboardButton("🎞 فیلم‌ها")
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(btn)
    bot.send_message(m.chat.id, "سلام 🎬 به سینما خوش اومدی!\nبرای دیدن فیلم‌ها دکمه زیر رو بزن 👇", reply_markup=markup)


@bot.message_handler(func=lambda m: m.text == "🎞 فیلم‌ها" or m.text == "فیلم‌ها")
def show_movies(m):
    markup = telebot.types.InlineKeyboardMarkup()
    for mov in movies:
        btn = telebot.types.InlineKeyboardButton(mov["name"], callback_data=f"film_{mov['id']}")
        markup.add(btn)
    bot.send_message(m.chat.id, "لیست فیلم‌ها:", reply_markup=markup)


@bot.callback_query_handler(func=lambda c: c.data.startswith("film_"))
def show_times(c):
    fid = int(c.data.split("_")[1])
    mov = next((m for m in movies if m["id"] == fid), None)
    if not mov:
        return
    
    markup = telebot.types.InlineKeyboardMarkup()
    for i, t in enumerate(mov["times"]):
        left = t["max"] - t["booked"]
        txt = f"{t['t']} ({left} جا)"
        if left == 0:
            btn = telebot.types.InlineKeyboardButton(txt + " (پر)", callback_data="full")
        else:
            btn = telebot.types.InlineKeyboardButton(txt, callback_data=f"book_{fid}_{i}")
        markup.add(btn)
    
  
    back_btn = telebot.types.InlineKeyboardButton("🔙 بازگشت", callback_data="back_to_movies")
    markup.add(back_btn)

    bot.edit_message_text(
        chat_id=c.message.chat.id,
        message_id=c.message.message_id,
        text=f"سانس‌های {mov['name']}:",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda c: c.data == "back_to_movies")
def back_to_movies(c):
    markup = telebot.types.InlineKeyboardMarkup()
    for mov in movies:
        btn = telebot.types.InlineKeyboardButton(mov["name"], callback_data=f"film_{mov['id']}")
        markup.add(btn)
    bot.edit_message_text(
        chat_id=c.message.chat.id,
        message_id=c.message.message_id,
        text="🎞 لیست فیلم‌ها:",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda c: c.data.startswith("book_"))
def book(c):
    parts = c.data.split("_")
    fid = int(parts[1])
    tid = int(parts[2])

    mov = next((m for m in movies if m["id"] == fid), None)
    if not mov:
        return
    
    time_obj = mov["times"][tid]
    if time_obj["booked"] >= time_obj["max"]:
        bot.answer_callback_query(c.id, "سانس پر شده!", show_alert=True)
        return

    time_obj["booked"] += 1
    username = c.from_user.username or "بدون‌نام"
    save_book(c.from_user.id, username, mov["name"], time_obj["t"])

    bot.answer_callback_query(c.id, "رزرو انجام شد ✅" , show_alert=True)
    bot.send_message(c.message.chat.id, f"🎫 بلیط شما رزرو شد!\n\n🎥 {mov['name']}\n🕓 {time_obj['t']}")


@bot.callback_query_handler(func=lambda c: c.data == "full")
def full(c):
    bot.answer_callback_query(c.id, "این سانس پر شده ❌", show_alert=True)


if __name__ == "__main__":
    print("ربات در حال اجراست ...")
    bot.infinity_polling()



app = Flask(__name__)


movies = [
    {"id": 1, "name": "فیلم 1: انتقام جویان", "times": [
        {"t": "1404/08/10 - 18:00", "max": 5, "booked": 0},
        {"t": "1404/08/10 - 20:30", "max": 5, "booked": 0}
    ]},
    {"id": 2, "name": "فیلم 2: ماتریکس", "times": [
        {"t": "1404/08/11 - 17:00", "max": 5, "booked": 0}
    ]},
    {"id": 3, "name": "فیلم 3: فسیل", "times": [
        {"t": "1404/08/10 - 16:30", "max": 5, "booked": 0}
    ]},
    {"id": 4, "name": "فیلم 4: هتل", "times": [
        {"t": "1404/08/11 - 18:00", "max": 5, "booked": 0}
    ]}
]


BOOK_FILE = "book.csv"


def get_books():
    books = []
    try:
        with open(BOOK_FILE, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader)  
            for row in reader:
                if len(row) >= 5:
                    books.append({
                        "user_id": row[0],
                        "username": row[1],
                        "film": row[2],
                        "time": row[3],
                        "date": row[4]
                    })
    except:
        pass
    return books


@app.route("/")
def home():
    books = get_books()
    
    html = "<h2>لیست رزروها</h2>"
    html += "<table border='1' style='width:100%; text-align:center;'>"
    html += "<tr><th>کاربر</th><th>فیلم</th><th>سانس</th><th>زمان رزرو</th><th>حذف</th></tr>"
    for i, b in enumerate(books):
        html += f"<tr>"
        html += f"<td>@{b['username']} ({b['user_id']})</td>"
        html += f"<td>{b['film']}</td>"
        html += f"<td>{b['time']}</td>"
        html += f"<td>{b['date']}</td>"
        html += f"<td><a href='/del/{i}' style='color:red;'>حذف</a></td>"
        html += f"</tr>"
    html += "</table>"

    html += "<h2>وضعیت صندلی‌ها</h2>"
    for m in movies:
        html += f"<p><b>{m['name']}</b>:</p><ul>"
        for t in m["times"]:
            left = t["max"] - t["booked"]
            html += f"<li>{t['t']} → {t['booked']} رزرو شده ({left} جا خالی)</li>"
        html += "</ul>"

    return html


@app.route("/del/<int:i>")
def delete(i):
    books = get_books()
    if i < len(books):
        del_book = books[i]
       
        with open(BOOK_FILE, "w", encoding="utf-8") as f:
            f.write("user_id,username,film,time,date\n")
            for j, b in enumerate(books):
                if j != i:
                    f.write(f"{b['user_id']},{b['username']},{b['film']},{b['time']},{b['date']}\n")
        
        for m in movies:
            if m["name"] == del_book["film"]:
                for t in m["times"]:
                    if t["t"] == del_book["time"]:
                        t["booked"] -= 1
    return home()


if __name__ == "main":
    print("وب شروع شد!")
    print("برو به: http://127.0.0.1:5000")
    app.run(debug=True)