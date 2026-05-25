import telebot

# === GANTI TOKEN KAMU ===
TOKEN = "8763030894:AAHb8RFqhPkgdW3pgwA_tJOoy4ApF2ly5Mg"
# =========================

bot = telebot.TeleBot(TOKEN)

# Database sederhana
data = {}

# Menu
def menu():
    return telebot.types.InlineKeyboardMarkup([
        [telebot.types.InlineKeyboardButton("💰 Pemasukan", callback_data="in")],
        [telebot.types.InlineKeyboardButton("💸 Pengeluaran", callback_data="out")],
        [telebot.types.InlineKeyboardButton("📊 Laporan", callback_data="report")]
    ])

# /start
@bot.message_handler(commands=['start'])
def cmd_start(m):
    uid = m.from_user.id
    if uid not in data:
        data[uid] = []
    bot.reply_to(m, f"Halo {m.from_user.first_name}!", reply_markup=menu())

# Tombol
@bot.callback_query_handler(func=lambda x: True)
def btn(x):
    uid = x.from_user.id
    bot.answer_callback_query(x.id)
    
    if uid not in data:
        data[uid] = []
    
    if x.data == "in":
        t = bot.send_message(x.message.chat.id, "Nominal:")
        bot.register_next_step_handler(t, ngecek, "IN")
    elif x.data == "out":
        t = bot.send_message(x.message.chat.id, "Nominal:")
        bot.register_next_step_handler(t, ngecek, "OUT")
    elif x.data == "report":
        laporkan(x.message, uid)

# Input angka
def ngecek(m, jns):
    try:
        num = int(m.text)
        data[m.from_user.id].append({'jenis': jns, 'uang': num, 'ket': ''})
        t = bot.send_message(m.chat.id, "Keterangan:")
        bot.register_next_step_handler(t, ngecek2, len(data[m.from_user.id]) - 1)
    except:
        bot.reply_to(m, "Salah! Angka aja.")
        bot.register_next_step_handler(m, ngecek, jns)

# Input ket
def ngecek2(m, idx):
    data[m.from_user.id][idx]['ket'] = m.text
    d = data[m.from_user.id][idx]
    bot.reply_to(m, f"OK! {d['jenis']} {d['uang']} - {d['ket']}")
    laporkan(m, m.from_user.id)

# Laporan
def laporkan(m, uid):
    if not data[uid]:
        bot.reply_to(m, "Kosong!", reply_markup=menu())
        return
    
    masuk = 0
    keluar = 0
    txt = "📊 LAPORAN\n\n"
    
    for i, x in enumerate(data[uid], 1):
        j = x['jenis']
        u = x['uang']
        k = x['ket']
        
        if j == "IN":
            masuk += u
            icon = "💰"
        else:
            keluar += u
            icon = "💸"
        
        txt += f"{i}. {icon} {j}: {u} - {k}\n"
    
    txt += f"\nMasuk: {masuk}\nKeluar: {keluar}\nSALDO: {masuk - keluar}"
    bot.reply_to(m, txt, reply_markup=menu())

# Jalankan
print("Jalan...")
bot.infinity_polling(skip_pending=True)