import telebot, sqlite3, threading, time, pytz, os, io, re, datetime, requests, subprocess
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardRemove

# Bot created by: https://github.com/HamidYaraliOfficial

TOKEN = "token" #توکن ربات ساز
OWNER_ID = 123456789 #ایدی عددی مالک
REPORT_CHANNEL = None

bot = telebot.TeleBot(TOKEN)
db_lock = threading.Lock()
conn = sqlite3.connect("data.db", check_same_thread=False)
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS settings (k TEXT PRIMARY KEY, v TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, coins INTEGER DEFAULT 0, blocked INTEGER DEFAULT 0, referrer INTEGER, joined_ts INTEGER, last_daily TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS templates (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE, code TEXT, created_ts INTEGER)")
cur.execute("CREATE TABLE IF NOT EXISTS variables (id INTEGER PRIMARY KEY AUTOINCREMENT, vkey TEXT UNIQUE, display TEXT, ask TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS user_bots (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, template_name TEXT, filename TEXT, created_ts INTEGER, token TEXT, username TEXT)")
conn.commit()
with db_lock:
    cur.execute("INSERT OR IGNORE INTO settings(k,v) VALUES('bot_on','1')")
    conn.commit()

def tz_tehran_now():
    return int(datetime.datetime.now(pytz.timezone("Asia/Tehran")).timestamp())

def gregorian_to_jalali(y, m, d):
    g_d_m = [0,31,59,90,120,151,181,212,243,273,304,334]
    if y>1600:
        jy=979
        y-=1600
    else:
        jy=0
        y-=621
    gy=y+1600
    gm=m
    gd=d
    g_day_no=365*y+(y+3)//4-(y+99)//100+(y+399)//400
    g_day_no+=g_d_m[gm-1]+gd-1
    if (gm>2 and ((gy%4==0 and gy%100!=0) or (gy%400==0))):
        g_day_no+=1
    j_day_no=g_day_no-79
    j_np=j_day_no//12053
    j_day_no%=12053
    jy+=33*j_np+4*(j_day_no//1461)
    j_day_no%=1461
    if j_day_no>=366:
        jy+=(j_day_no-366)//365
        j_day_no=(j_day_no-366)%365
    if j_day_no<186:
        jm=1+j_day_no//31
        jd=1+(j_day_no%31)
    else:
        jm=7+(j_day_no-186)//30
        jd=1+((j_day_no-186)%30)
    return jy, jm, jd

def ts_to_iran_date_time(ts):
    dt = datetime.datetime.fromtimestamp(ts, pytz.timezone("Asia/Tehran"))
    y, m, d = dt.year, dt.month, dt.day
    jy, jm, jd = gregorian_to_jalali(y, m, d)
    date_str = f"{jy}/{jm}/{jd}"
    time_str = dt.strftime("%H:%M")
    return date_str, time_str

def is_bot_on():
    with db_lock:
        cur.execute("SELECT v FROM settings WHERE k='bot_on'")
        r = cur.fetchone()
        return r and r[0]=='1'

def set_bot_on(v):
    with db_lock:
        cur.execute("REPLACE INTO settings(k,v) VALUES('bot_on',?)",( '1' if v else '0',))
        conn.commit()

def get_user(uid, name):
    with db_lock:
        cur.execute("SELECT id,name,coins,blocked,referrer,joined_ts,last_daily FROM users WHERE id=?",(uid,))
        r = cur.fetchone()
        if r: 
            if r[1]!=name:
                cur.execute("UPDATE users SET name=? WHERE id=?",(name,uid))
                conn.commit()
            return r
        ts = tz_tehran_now()
        cur.execute("INSERT INTO users(id,name,coins,blocked,referrer,joined_ts,last_daily) VALUES(?,?,?,?,?,?,?)",(uid,name,0,0,None,ts,None))
        conn.commit()
        return (uid,name,0,0,None,ts,None)

def add_coins(uid, amount):
    with db_lock:
        cur.execute("UPDATE users SET coins=COALESCE(coins,0)+? WHERE id=?",(amount,uid))
        conn.commit()

def get_coins(uid):
    with db_lock:
        cur.execute("SELECT coins FROM users WHERE id=?",(uid,))
        r = cur.fetchone()
        return r[0] if r else 0

def get_ref_count(uid):
    with db_lock:
        cur.execute("SELECT COUNT(*) FROM users WHERE referrer=?",(uid,))
        return cur.fetchone()[0]

def is_blocked(uid):
    with db_lock:
        cur.execute("SELECT blocked FROM users WHERE id=?",(uid,))
        r=cur.fetchone()
        return r and r[0]==1

def set_block(uid, val):
    with db_lock:
        cur.execute("UPDATE users SET blocked=? WHERE id=?",(1 if val else 0, uid))
        conn.commit()

def users_count():
    with db_lock:
        cur.execute("SELECT COUNT(*) FROM users")
        return cur.fetchone()[0]

def list_templates():
    with db_lock:
        cur.execute("SELECT name FROM templates ORDER BY id DESC")
        return [x[0] for x in cur.fetchall()]

def get_template_by_name(name):
    with db_lock:
        cur.execute("SELECT id,name,code FROM templates WHERE name=?",(name,))
        return cur.fetchone()

def insert_template(name, code):
    with db_lock:
        cur.execute("INSERT INTO templates(name,code,created_ts) VALUES(?,?,?)",(name,code,tz_tehran_now()))
        conn.commit()

def delete_template(name):
    with db_lock:
        cur.execute("DELETE FROM templates WHERE name=?", (name,))
        conn.commit()

def list_variables():
    with db_lock:
        cur.execute("SELECT vkey,display,ask FROM variables ORDER BY id DESC")
        return cur.fetchall()

def insert_variable(vkey, display, ask):
    with db_lock:
        cur.execute("INSERT OR REPLACE INTO variables(vkey,display,ask) VALUES(?,?,?)",(vkey,display,ask))
        conn.commit()

def record_user_bot(uid, tname, filename, token, username):
    with db_lock:
        cur.execute("INSERT INTO user_bots(user_id,template_name,filename,created_ts,token,username) VALUES(?,?,?,?,?,?)",(uid,tname,filename,tz_tehran_now(),token,username))
        conn.commit()

def get_user_bots(uid):
    with db_lock:
        cur.execute("SELECT id, template_name, filename, created_ts, token, username FROM user_bots WHERE user_id=? ORDER BY id DESC",(uid,))
        return cur.fetchall()

def delete_user_bot(bot_id):
    with db_lock:
        cur.execute("SELECT user_id, filename FROM user_bots WHERE id=?", (bot_id,))
        bot = cur.fetchone()
        if bot:
            user_id, filename = bot
            file_path = os.path.join("generated", str(user_id), filename)
            if os.path.exists(file_path):
                os.remove(file_path)
            try:
                subprocess.call(["pkill", "-f", filename])
            except:
                pass
        cur.execute("DELETE FROM user_bots WHERE id=?", (bot_id,))
        conn.commit()

def delete_all_user_bots(uid):
    with db_lock:
        cur.execute("SELECT filename FROM user_bots WHERE user_id=?", (uid,))
        bots = cur.fetchall()
        for bot in bots:
            filename = bot[0]
            file_path = os.path.join("generated", str(uid), filename)
            if os.path.exists(file_path):
                os.remove(file_path)
            try:
                subprocess.call(["pkill", "-f", filename])
            except:
                pass
        cur.execute("DELETE FROM user_bots WHERE user_id=?", (uid,))
        conn.commit()

def get_bot_username(token):
    try:
        url = f"https://api.telegram.org/bot{token}/getMe"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return response.json()['result']['username']
        else:
            return None
    except:
        return None

def report_to_channel(message):
    if REPORT_CHANNEL:
        try:
            bot.send_message(REPORT_CHANNEL, message)
        except:
            pass

admin_state = {}
user_state = {}
build_sessions = {}

def kb_main():
    kb = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    kb.add(KeyboardButton("🤖 ساخت ربات"), KeyboardButton("🤖 Build a Bot"), KeyboardButton("🤖 创建机器人"), KeyboardButton("🤖 Создать бота"))
    kb.add(KeyboardButton("ربات های من 🗃️"), KeyboardButton("My Bots 🗃️"), KeyboardButton("我的机器人 🗃️"), KeyboardButton("Мои боты 🗃️"))
    kb.add(KeyboardButton("حساب کاربری 👤"), KeyboardButton("Account 👤"), KeyboardButton("账户 👤"), KeyboardButton("Аккаунт 👤"))
    kb.add(KeyboardButton("سکه روزانه ⏰"), KeyboardButton("Daily Coin ⏰"), KeyboardButton("每日金币 ⏰"), KeyboardButton("Ежедневная монета ⏰"))
    return kb

def kb_account():
    kb = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    kb.add(KeyboardButton("حساب من 🔐"), KeyboardButton("My Account 🔐"), KeyboardButton("我的账户 🔐"), KeyboardButton("Мой аккаунт 🔐"))
    kb.add(KeyboardButton("زیرمجموعه 👥"), KeyboardButton("Referrals 👥"), KeyboardButton("推荐 👥"), KeyboardButton("Рефералы 👥"))
    kb.add(KeyboardButton("بازگشت ⬅️"), KeyboardButton("Back ⬅️"), KeyboardButton("返回 ⬅️"), KeyboardButton("Назад ⬅️"))
    return kb

def kb_admin_panel():
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(KeyboardButton("➕ افزودن ربات"), KeyboardButton("➕ Add Bot"), KeyboardButton("➕ 添加机器人"), KeyboardButton("➕ Добавить бота"))
    kb.row(KeyboardButton("➕ افزودن متغیر دیگر"), KeyboardButton("➕ Add Another Variable"), KeyboardButton("➕ 添加另一个变量"), KeyboardButton("➕ Добавить другую переменную"))
    kb.row(KeyboardButton("📢 پیام همگانی"), KeyboardButton("📢 Broadcast Message"), KeyboardButton("📢 广播消息"), KeyboardButton("📢 Широковещательное сообщение"))
    kb.row(KeyboardButton("📊 آمار کاربران"), KeyboardButton("📊 User Statistics"), KeyboardButton("📊 用户统计"), KeyboardButton("📊 Статистика пользователей"))
    kb.row(KeyboardButton("🔄 روشن/خاموش"), KeyboardButton("🔄 On/Off"), KeyboardButton("🔄 开/关"), KeyboardButton("🔄 Вкл/Выкл"))
    kb.row(KeyboardButton("🚫 بلاک کاربر"), KeyboardButton("🚫 Block User"), KeyboardButton("🚫 屏蔽用户"), KeyboardButton("🚫 Заблокировать пользователя"))
    kb.row(KeyboardButton("✅ آنبلاک کاربر"), KeyboardButton("✅ Unblock User"), KeyboardButton("✅ 取消屏蔽用户"), KeyboardButton("✅ Разблокировать пользователя"))
    kb.row(KeyboardButton("➕ افزودن امتیاز"), KeyboardButton("➕ Add Points"), KeyboardButton("➕ 添加积分"), KeyboardButton("➕ Добавить очки"))
    kb.row(KeyboardButton("➕ تنظیم کانال گزارشات"), KeyboardButton("➕ Set Report Channel"), KeyboardButton("➕ 设置报告频道"), KeyboardButton("➕ Настроить канал отчетов"))
    kb.row(KeyboardButton("🗑️ حذف قالب"), KeyboardButton("🗑️ Delete Template"), KeyboardButton("🗑️ 删除模板"), KeyboardButton("🗑️ Удалить шаблон"))
    kb.row(KeyboardButton("🗑️ حذف همه ربات‌های یک کاربر"), KeyboardButton("🗑️ Delete All User Bots"), KeyboardButton("🗑️ 删除所有用户机器人"), KeyboardButton("🗑️ Удалить все боты пользователя"))
    kb.row(KeyboardButton("بازگشت به منو ⬅️"), KeyboardButton("Back to Menu ⬅️"), KeyboardButton("返回菜单 ⬅️"), KeyboardButton("Назад в меню ⬅️"))
    return kb

def kb_templates():
    names = list_templates()
    kb = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    if names:
        for n in names:
            kb.add(KeyboardButton(n))
    kb.add(KeyboardButton("بازگشت ⬅️"), KeyboardButton("Back ⬅️"), KeyboardButton("返回 ⬅️"), KeyboardButton("Назад ⬅️"))
    return kb

def guard(message, allow_owner=False):
    uid = message.from_user.id
    if is_blocked(uid):
        return False
    if not is_bot_on() and uid!=OWNER_ID and not allow_owner:
        bot.reply_to(message, "🚫 ربات توسط مدیر خاموش شده است لطفاً بعدا به ربات سر بزنید.\n" \
                              "🚫 The bot has been turned off by the admin. Please check back later.\n" \
                              "🚫 机器人已被管理员关闭，请稍后再试。\n" \
                              "🚫 Бот отключен администратором. Пожалуйста, зайдите позже.")
        return False
    return True

@bot.message_handler(commands=['start'])
def cmd_start(m):
    name = (m.from_user.first_name or "").strip()
    u = get_user(m.from_user.id, name)
    txt = m.text or ""
    parts = txt.split(" ",1)
    if len(parts)==2:
        arg = parts[1].strip()
        if arg.startswith("ref_"):
            try:
                inviter = int(arg.replace("ref_",""))
                if inviter!=m.from_user.id:
                    with db_lock:
                        cur.execute("SELECT referrer FROM users WHERE id=?",(m.from_user.id,))
                        r=cur.fetchone()
                        if r and r[0] is None:
                            cur.execute("UPDATE users SET referrer=? WHERE id=?",(inviter,m.from_user.id))
                            conn.commit()
                            add_coins(inviter,5)
            except:
                pass
    if not guard(m):
        return
    bot_name = bot.get_me().first_name
    welcome_text = f"🌹 سلام کاربرگرامی عزیز به ربات ‹ {bot_name} › خوش آمدید.\n\n" \
                   f"🔥 با رباتساز ‹ {bot_name} › شما می‌توانید ربات های مختلفی بسازید\n\n" \
                   f"🌹 Hello dear user, welcome to the ‹ {bot_name} › bot.\n\n" \
                   f"🔥 With the ‹ {bot_name} › bot builder, you can create a variety of different bots easily.\n\n" \
                   f"🌹 亲爱的用户，欢迎使用‹ {bot_name} ›机器人。\n\n" \
                   f"🔥 使用‹ {bot_name} ›机器人构建器，您可以轻松创建各种不同的机器人。\n\n" \
                   f"🌹 Уважаемый пользователь, добро пожаловать в бот ‹ {bot_name} ›.\n\n" \
                   f"🔥 С помощью конструктора ботов ‹ {bot_name} › вы можете легко создавать различные боты."
    bot.send_message(m.chat.id, welcome_text, reply_markup=kb_main())
    report_to_channel(f"کاربر جدید:\nآیدی: {m.from_user.id}\nنام: {name}\n" \
                      f"New user:\nID: {m.from_user.id}\nName: {name}\n" \
                      f"新用户：\nID: {m.from_user.id}\n姓名: {name}\n" \
                      f"Новый пользователь:\nID: {m.from_user.id}\nИмя: {name}")

@bot.message_handler(commands=['panel'])
def cmd_panel(m):
    if m.from_user.id!=OWNER_ID:
        return
    bot.send_message(m.chat.id, "پنل مدیریت\nAdmin Panel\n管理面板\nПанель администратора", reply_markup=kb_admin_panel())

@bot.message_handler(commands=['hazf'])
def cmd_hazf(m):
    if m.from_user.id != OWNER_ID:
        return
    parts = m.text.split()
    if len(parts) != 2:
        bot.reply_to(m, "استفاده: /hazf آیدی_عددی_کاربر\nUsage: /hazf user_numeric_id\n使用方法: /hazf 用户数字ID\nИспользование: /hazf числовой_ID_пользователя")
        return
    try:
        uid = int(parts[1])
        delete_all_user_bots(uid)
        bot.reply_to(m, "تمام ربات های کاربر حذف شدند.\nAll user bots have been deleted.\n所有用户机器人已被删除。\nВсе боты пользователя удалены.")
    except:
        bot.reply_to(m, "خطا در پردازش\nError in processing\n处理错误\nОшибка в обработке")

@bot.message_handler(func=lambda m: m.from_user.id == OWNER_ID and admin_state.get(m.from_user.id, {}).get("mode") == "add_bot_wait_name")
def handle_template_name(m):
    st = admin_state[m.from_user.id]
    name = m.text.strip()
    code = st["code"]
    try:
        insert_template(name, code)
        bot.send_message(m.chat.id, "قالب ربات با موفقیت اضافه شد\nTemplate added successfully\n模板添加成功\nШаблон успешно добавлен", reply_markup=kb_admin_panel())
    except Exception as e:
        bot.send_message(m.chat.id, f"خطا: {str(e)}\nError: {str(e)}\n错误: {str(e)}\nОшибка: {str(e)}")
    admin_state.pop(m.from_user.id, None)

@bot.message_handler(content_types=['text'])
def on_text(m):
    if m.text=="/panel" and m.from_user.id!=OWNER_ID:
        return
    name = (m.from_user.first_name or "").strip()
    get_user(m.from_user.id, name)
    if m.from_user.id==OWNER_ID:
        if m.text in ["➕ افزودن ربات", "➕ Add Bot", "➕ 添加机器人", "➕ Добавить бота"]:
            admin_state[m.from_user.id] = {"mode":"add_bot_wait_file"}
            info = ["برای قالب ربات در کد به جای توکن عبارت cyber قرار دهید","اگر نیاز به آیدی عددی مالک است عبارت cyber43 قرار دهید",
                    "For the bot template, use the word 'cyber' instead of the token in the code","If the owner's numeric ID is needed, use 'cyber43'",
                    "在机器人模板中，使用'cyber'代替代码中的令牌","如果需要所有者的数字ID，请使用'cyber43'",
                    "Для шаблона бота используйте слово 'cyber' вместо токена в коде","Если требуется числовой ID владельца, используйте 'cyber43'"]
            vars_list = list_variables()
            if vars_list:
                for v in vars_list:
                    info.append(f"به جای {v[1]} {v[0]} بزارید\nInstead of {v[1]}, use {v[0]}\n代替{v[1]}，使用{v[0]}\nВместо {v[1]} используйте {v[0]}")
            bot.send_message(m.chat.id, "\n".join(info))
            bot.send_message(m.chat.id, "فایل پایتونی قالب را ارسال کنید (پسوند .py)\nSend the Python template file (.py extension)\n发送Python模板文件（.py扩展名）\nОтправьте файл шаблона Python (с расширением .py)")
            return
        if m.text in ["➕ افزودن متغیر دیگر", "➕ Add Another Variable", "➕ 添加另一个变量", "➕ Добавить другую переменную"]:
            admin_state[m.from_user.id] = {"mode":"add_var_wait_key"}
            bot.send_message(m.chat.id, "متغیر انگلیسی را وارد کنید\nEnter the variable in English\n输入英文变量\nВведите переменную на английском")
            return
        if m.text in ["📢 پیام همگانی", "📢 Broadcast Message", "📢 广播消息", "📢 Широковещательное сообщение"]:
            admin_state[m.from_user.id] = {"mode":"broadcast_wait"}
            bot.send_message(m.chat.id, "پیام خود را ارسال کنید\nSend your message\n发送您的消息\nОтправьте ваше сообщение")
            return
        if m.text in ["🔄 روشن/خاموش", "🔄 On/Off", "🔄 开/关", "🔄 Вкл/Выкл"]:
            v = not is_bot_on()
            set_bot_on(v)
            bot.send_message(m.chat.id, "ربات روشن شد✅\nBot turned on✅\n机器人已开启✅\nБот включен✅" if v else 
                            "ربات خاموش شد🚫\nBot turned off🚫\n机器人已关闭🚫\nБот выключен🚫")
            return
        if m.text in ["📊 آمار کاربران", "📊 User Statistics", "📊 用户统计", "📊 Статистика пользователей"]:
            bot.send_message(m.chat.id, f"تعداد کل کاربران: {users_count()}\nTotal users: {users_count()}\n总用户数: {users_count()}\nВсего пользователей: {users_count()}")
            return
        if m.text in ["🚫 بلاک کاربر", "🚫 Block User", "🚫 屏蔽用户", "🚫 Заблокировать пользователя"]:
            admin_state[m.from_user.id] = {"mode":"block_wait"}
            bot.send_message(m.chat.id, "آیدی عددی کاربر را وارد کنید\nEnter the user's numeric ID\n输入用户的数字ID\nВведите числовой ID пользователя")
            return
        if m.text in ["✅ آنبلاک کاربر", "✅ Unblock User", "✅ 取消屏蔽用户", "✅ Разблокировать пользователя"]:
            admin_state[m.from_user.id] = {"mode":"unblock_wait"}
            bot.send_message(m.chat.id, "آیدی عددی کاربر را وارد کنید\nEnter the user's numeric ID\n输入用户的数字ID\nВведите числовой ID пользователя")
            return
        if m.text in ["➕ افزودن امتیاز", "➕ Add Points", "➕ 添加积分", "➕ Добавить очки"]:
            admin_state[m.from_user.id] = {"mode":"add_points_wait_id"}
            bot.send_message(m.chat.id, "آیدی عددی کاربر را وارد کنید\nEnter the user's numeric ID\n输入用户的数字ID\nВведите числовой ID пользователя")
            return
        if m.text in ["➕ تنظیم کانال گزارشات", "➕ Set Report Channel", "➕ 设置报告频道", "➕ Настроить канал отчетов"]:
            admin_state[m.from_user.id] = {"mode":"set_report_channel"}
            bot.send_message(m.chat.id, "آیدی کانال را وارد کنید (مثال: -1001234567890)\nEnter the channel ID (e.g., -1001234567890)\n输入频道ID（例如：-1001234567890）\nВведите ID канала (например, -1001234567890)")
            return
        if m.text in ["🗑️ حذف قالب", "🗑️ Delete Template", "🗑️ 删除模板", "🗑️ Удалить шаблон"]:
            admin_state[m.from_user.id] = {"mode":"delete_template"}
            bot.send_message(m.chat.id, "نام قالب را برای حذف وارد کنید:\nEnter the template name to delete:\n输入要删除的模板名称：\nВведите имя шаблона для удаления:")
            return
        if m.text in ["🗑️ حذف همه ربات‌های یک کاربر", "🗑️ Delete All User Bots", "🗑️ 删除所有用户机器人", "🗑️ Удалить все боты пользователя"]:
            admin_state[m.from_user.id] = {"mode":"await_delete_user_bots"}
            bot.send_message(m.chat.id, "لطفاً آیدی عددی کاربر را وارد کنید:\nPlease enter the user's numeric ID:\n请输入用户的数字ID：\nПожалуйста, введите числовой ID пользователя:")
            return
        if m.text in ["بازگشت به منو ⬅️", "Back to Menu ⬅️", "返回菜单 ⬅️", "Назад в меню ⬅️"]:
            bot.send_message(m.chat.id, "بازگشت\nBack\n返回\nНазад", reply_markup=kb_main())
            return
    if not guard(m):
        return
    if m.text in ["🤖 ساخت ربات", "🤖 Build a Bot", "🤖 创建机器人", "🤖 Создать бота"]:
        names = list_templates()
        if not names:
            bot.send_message(m.chat.id, "هنوز قالبی موجود نیست\nNo templates available yet\n尚无可用模板\nПока нет доступных шаблонов")
            return
        user_state[m.from_user.id] = {"mode":"build_select"}
        bot.send_message(m.chat.id, "یکی از قالب‌های موجود را انتخاب کنید\nSelect one of the available templates\n选择一个可用模板\nВыберите один из доступных шаблонов", reply_markup=kb_templates())
        return
    if m.text in list_templates() and m.from_user.id in user_state and user_state[m.from_user.id].get("mode")=="build_select":
        tpl = get_template_by_name(m.text)
        if not tpl:
            bot.send_message(m.chat.id, "قالب یافت نشد\nTemplate not found\n模板未找到\nШаблон не найден", reply_markup=kb_main())
            user_state.pop(m.from_user.id, None)
            return
        code = tpl[2]
        session = {"template_name":tpl[1], "code":code, "vars_queue":[], "repls":{}}
        if "cyber" in code:
            session["vars_queue"].append(("cyber","توکن ربات را ارسال کنید\nSend the bot token\n发送机器人令牌\nОтправьте токен бота"))
        if "cyber43" in code:
            session["vars_queue"].append(("cyber43","آیدی عددی مالک را وارد کنید\nEnter the owner's numeric ID\n输入所有者的数字ID\nВведите числовой ID владельца"))
        for v in list_variables():
            if v[0] in code:
                session["vars_queue"].append((v[0],v[2]))
        build_sessions[m.from_user.id] = session
        user_state[m.from_user.id] = {"mode":"build_waiting"}
        bot.send_message(m.chat.id, session["vars_queue"][0][1])
        return
    if m.text in ["ربات های من 🗃️", "My Bots 🗃️", "我的机器人 🗃️", "Мои боты 🗃️"]:
        bots = get_user_bots(m.from_user.id)
        if not bots:
            bot.send_message(m.chat.id, "شما هنوز رباتی نساخته‌اید\nYou haven't created any bots yet\n您还没有创建任何机器人\nВы еще не создали ни одного бота", reply_markup=kb_main())
            return
        kb = InlineKeyboardMarkup()
        for bot_data in bots:
            btn = InlineKeyboardButton(f"حذف {bot_data[1]}\nDelete {bot_data[1]}\n删除 {bot_data[1]}\nУдалить {bot_data[1]}", callback_data=f"delete_{bot_data[0]}")
            kb.add(btn)
        kb.add(InlineKeyboardButton("حذف همه ربات ها\nDelete All Bots\n删除所有机器人\nУдалить все боты", callback_data="delete_all"))
        bot.send_message(m.chat.id, "ربات های شما:\nYour bots:\n您的机器人：\nВаши боты:", reply_markup=kb)
        return
    if m.text in ["حساب کاربری 👤", "Account 👤", "账户 👤", "Аккаунт 👤"]:
        bot.send_message(m.chat.id, "انتخاب کنید\nSelect an option\n选择一个选项\nВыберите опцию", reply_markup=kb_account())
        return
    if m.text in ["حساب من 🔐", "My Account 🔐", "我的账户 🔐", "Мой аккаунт 🔐"]:
        with db_lock:
            cur.execute("SELECT name,coins,joined_ts FROM users WHERE id=?",(m.from_user.id,))
            r = cur.fetchone()
        d,t = ts_to_iran_date_time(r[2])
        refc = get_ref_count(m.from_user.id)
        txt = "🔓 ┅┅┅┅‌┅┅┅‌┅┅ 👇\n"
        txt+=f"👤 نام شما : {r[0]}\n👤 Your name: {r[0]}\n👤 您的姓名: {r[0]}\n👤 Ваше имя: {r[0]}\n"
        txt+=f"🔢 آیدی عددی : {m.from_user.id}\n🔢 Numeric ID: {m.from_user.id}\n🔢 数字ID: {m.from_user.id}\n🔢 Числовой ID: {m.from_user.id}\n"
        txt+="🔐 ┅┅┅┅‌┅┅┅‌┅┅ 👇\n"
        txt+=f"💰 تعداد سکه های شما : {r[1]}\n💰 Your coins: {r[1]}\n💰 您的金币: {r[1]}\n💰 Ваши монеты: {r[1]}\n"
        txt+=f"👥 تعداد زیرمجموعه های شما : {refc}\n👥 Your referrals: {refc}\n👥 您的推荐人数: {refc}\n👥 Ваши рефералы: {refc}\n"
        txt+="📆 ┅┅┅┅‌┅┅┅‌┅┅ 👇\n"
        txt+=f"📅 تاریخ عضویت : {d}\n📅 Join date: {d}\n📅 加入日期: {d}\n📅 Дата регистрации: {d}\n"
        txt+=f"⏰ ساعت عضویت : {t}\n⏰ Join time: {t}\n⏰ 加入时间: {t}\n⏰ Время регистрации: {t}"
        bot.send_message(m.chat.id, txt)
        return
    if m.text in ["زیرمجموعه 👥", "Referrals 👥", "推荐 👥", "Рефералы 👥"]:
        me = bot.get_me()
        link = f"https://t.me/{me.username}?start=ref_{m.from_user.id}"
        bot.send_message(m.chat.id, f"لینک دعوت شما:\n{link}\nبه ازای هر دعوت موفق ۵ سکه دریافت می‌کنید\n" \
                                    f"Your referral link:\n{link}\nEarn 5 coins for each successful referral\n" \
                                    f"您的推荐链接：\n{link}\n每成功推荐一次可获得5个金币\n" \
                                    f"Ваша реферальная ссылка:\n{link}\nПолучайте 5 монет за каждого успешного реферала")
        return
    if m.text in ["سکه روزانه ⏰", "Daily Coin ⏰", "每日金币 ⏰", "Ежедневная монета ⏰"]:
        today = ts_to_iran_date_time(tz_tehran_now())[0]
        with db_lock:
            cur.execute("SELECT last_daily FROM users WHERE id=?",(m.from_user.id,))
            r = cur.fetchone()
            if r and r[0]==today:
                bot.send_message(m.chat.id, "امروز سکه روزانه خود را دریافت کرده‌اید\nYou have already claimed your daily coin today\n您今天已经领取了每日金币\nВы уже получили ежедневную монету сегодня")
                return
            cur.execute("UPDATE users SET coins=coins+2,last_daily=? WHERE id=?",(today,m.from_user.id))
            conn.commit()
        bot.send_message(m.chat.id, "۲ سکه به حساب شما افزوده شد\n2 coins added to your account\n2个金币已添加到您的账户\n2 монеты добавлены на ваш счет")
        return
    if m.text in ["بازگشت ⬅️", "Back ⬅️", "返回 ⬅️", "Назад ⬅️"]:
        bot.send_message(m.chat.id, "بازگشت\nBack\n返回\nНазад", reply_markup=kb_main())
        return
    if m.from_user.id in admin_state:
        st = admin_state[m.from_user.id]
        if st.get("mode")=="add_bot_wait_libs":
            libs = [line.strip() for line in m.text.splitlines() if line.strip()]
            if not libs:
                bot.send_message(m.chat.id, "هیچ کتابخانه‌ای وارد نشد. لطفاً دوباره تلاش کنید.\nNo libraries entered. Please try again.\n未输入任何库。请重试。\nНе введено ни одной библиотеки. Попробуйте снова.")
                return
            bot.send_message(m.chat.id, f"در حال نصب {len(libs)} کتابخانه ... کمی صبر کنید.\nInstalling {len(libs)} libraries... Please wait.\n正在安装{len(libs)}个库...请稍等。\nУстановка {len(libs)} библиотек... Пожалуйста, подождите.")
            results = []
            for lib in libs:
                try:
                    res = subprocess.run(
                        ["pip", "install", lib],
                        capture_output=True,
                        text=True,
                        timeout=120
                    )
                    if res.returncode == 0:
                        results.append(f"✅ {lib} نصب شد\n✅ {lib} installed\n✅ {lib} 已安装\n✅ {lib} установлен")
                    else:
                        results.append(f"❌ {lib} خطا:\n{res.stderr.strip()[:200]}\n❌ {lib} error:\n{res.stderr.strip()[:200]}\n❌ {lib} 错误:\n{res.stderr.strip()[:200]}\n❌ {lib} ошибка:\n{res.stderr.strip()[:200]}")
                except Exception as e:
                    results.append(f"❌ {lib} خطای داخلی: {str(e)}\n❌ {lib} internal error: {str(e)}\n❌ {lib} 内部错误: {str(e)}\n❌ {lib} внутренняя ошибка: {str(e)}")
            report_path = f"install_report_{m.from_user.id}.txt"
            with open(report_path, "w", encoding="utf-8") as f:
                f.write("\n".join(results))
            with open(report_path, "rb") as f:
                bot.send_document(m.chat.id, f)
            admin_state[m.from_user.id] = {"mode": "add_bot_wait_name", "code": st["code"]}
            bot.send_message(m.chat.id, "✅ نصب کتابخانه‌ها تمام شد. حالا نام ربات را وارد کنید:\n✅ Library installation completed. Now enter the bot name:\n✅ 库安装完成。现在输入机器人名称：\n✅ Установка библиотек завершена. Теперь введите имя бота:", reply_markup=ReplyKeyboardRemove())
            return
        if st.get("mode")=="add_var_wait_key":
            key = re.sub(r"\s+","",m.text)
            admin_state[m.from_user.id] = {"mode":"add_var_wait_ask","key":key}
            bot.send_message(m.chat.id, "متنی که به کاربر نمایش داده شود را وارد کنید\nEnter the text to be displayed to the user\n输入要显示给用户的文本\nВведите текст, который будет отображаться пользователю")
            return
        if st.get("mode")=="add_var_wait_ask":
            st["ask"]=m.text
            admin_state[m.from_user.id] = {"mode":"add_var_wait_display","key":st["key"],"ask":st["ask"]}
            bot.send_message(m.chat.id, "این متغیر چیست؟ مثلا ادمین، اپی آیدی، اپی هش و ...\nWhat is this variable? For example, admin, API ID, API hash, etc.\n这个变量是什么？例如，管理员、API ID、API哈希等\nЧто такое эта переменная? Например, админ, API ID, API хэш и т.д.")
            return
        if st.get("mode")=="add_var_wait_display":
            insert_variable(st["key"], m.text, st["ask"])
            admin_state.pop(m.from_user.id, None)
            bot.send_message(m.chat.id, "متغیر اضافه شد\nVariable added\n变量已添加\nПеременная добавлена", reply_markup=kb_admin_panel())
            return
        if st.get("mode")=="broadcast_wait":
            success=0
            fail=0
            with db_lock:
                cur.execute("SELECT id FROM users")
                ids = [x[0] for x in cur.fetchall()]
            for uid in ids:
                try:
                    bot.copy_message(uid, m.chat.id, m.message_id)
                    success+=1
                except:
                    fail+=1
                time.sleep(0.02)
            bot.send_message(m.chat.id, f"✅ تعداد کسانی که ارسال شد : {success}\n🔴 تعداد کسانی که ارسال نشد : {fail}\n" \
                                       f"✅ Number of successful sends: {success}\n🔴 Number of failed sends: {fail}\n" \
                                       f"✅ 成功发送人数: {success}\n🔴 失败发送人数: {fail}\n" \
                                       f"✅ Количество успешных отправок: {success}\n🔴 Количество неудачных отправок: {fail}")
            admin_state.pop(m.from_user.id, None)
            return
        if st.get("mode")=="block_wait":
            try:
                uid=int(m.text)
                set_block(uid,True)
                bot.send_message(m.chat.id, "کاربر بلاک شد\nUser blocked\n用户已屏蔽\nПользователь заблокирован")
            except:
                bot.send_message(m.chat.id, "آیدی نامعتبر\nInvalid ID\n无效ID\nНедействительный ID")
            admin_state.pop(m.from_user.id, None)
            return
        if st.get("mode")=="unblock_wait":
            try:
                uid=int(m.text)
                set_block(uid,False)
                bot.send_message(m.chat.id, "کاربر آنبلاک شد\nUser unblocked\n用户已取消屏蔽\nПользователь разблокирован")
            except:
                bot.send_message(m.chat.id, "آیدی نامعتبر\nInvalid ID\n无效ID\nНедействительный ID")
            admin_state.pop(m.from_user.id, None)
            return
        if st.get("mode")=="add_points_wait_id":
            try:
                uid=int(m.text)
                admin_state[m.from_user.id] = {"mode":"add_points_wait_amount","uid":uid}
                bot.send_message(m.chat.id, "مقدار امتیاز را وارد کنید\nEnter the number of points\n输入积分数量\nВведите количество очков")
            except:
                bot.send_message(m.chat.id, "آیدی نامعتبر\nInvalid ID\n无效ID\nНедействительный ID")
            return
        if st.get("mode")=="add_points_wait_amount":
            try:
                amt = int(m.text)
                add_coins(st["uid"], amt)
                bot.send_message(m.chat.id, "امتیاز افزوده شد\nPoints added\n积分已添加\nОчки добавлены")
            except:
                bot.send_message(m.chat.id, "عدد نامعتبر\nInvalid number\n无效数字\nНедействительное число")
            admin_state.pop(m.from_user.id, None)
            return
        if st.get("mode")=="set_report_channel":
            try:
                global REPORT_CHANNEL
                REPORT_CHANNEL = int(m.text)
                bot.send_message(m.chat.id, "کانال گزارشات تنظیم شد\nReport channel set\n报告频道已设置\nКанал отчетов установлен")
            except:
                bot.send_message(m.chat.id, "آیدی نامعتبر\nInvalid ID\n无效ID\nНедействительный ID")
            admin_state.pop(m.from_user.id, None)
            return
        if st.get("mode")=="delete_template":
            name = m.text.strip()
            delete_template(name)
            admin_state.pop(m.from_user.id, None)
            bot.send_message(m.chat.id, "قالب حذف شد\nTemplate deleted\n模板已删除\nШаблон удален", reply_markup=kb_admin_panel())
            return
        if st.get("mode")=="await_delete_user_bots":
            uid = m.text.strip()
            if not uid.isdigit():
                bot.send_message(m.chat.id, "آیدی معتبر وارد کنید (فقط عدد).\nEnter a valid ID (numbers only).\n请输入有效ID（仅限数字）。\nВведите действительный ID (только цифры).")
                return
            uid = int(uid)
            bots = get_user_bots(uid)
            if not bots:
                bot.send_message(m.chat.id, f"کاربر {uid} هیچ رباتی ندارد.\nUser {uid} has no bots.\n用户 {uid} 没有任何机器人。\nПользователь {uid} не имеет ботов.", reply_markup=kb_admin_panel())
                admin_state.pop(m.from_user.id, None)
                return
            with db_lock:
                cur.execute("DELETE FROM user_bots WHERE user_id=?", (uid,))
                conn.commit()
            for b in bots:
                fname = b[0]
                file_path = os.path.join("generated", str(uid), fname)
                if os.path.exists(file_path):
                    try:
                        os.remove(file_path)
                    except:
                        pass
                try:
                    subprocess.call(["pkill", "-f", fname])
                except:
                    pass
            bot.send_message(m.chat.id, f"تمام ربات‌های کاربر {uid} حذف شدند.\nAll bots of user {uid} have been deleted.\n用户 {uid} 的所有机器人已被删除。\nВсе боты пользователя {uid} удалены.", reply_markup=kb_admin_panel())
            admin_state.pop(m.from_user.id, None)
            return
    if m.from_user.id in user_state and user_state[m.from_user.id].get("mode")=="build_waiting":
        sess = build_sessions.get(m.from_user.id)
        if not sess:
            user_state.pop(m.from_user.id, None)
            bot.send_message(m.chat.id, "جلسه ساخت ربات پایان یافته است\nBot creation session has ended\n机器人创建会话已结束\nСеанс создания бота завершен", reply_markup=kb_main())
            return
        if not sess["vars_queue"]:
            user_state.pop(m.from_user.id, None)
            build_sessions.pop(m.from_user.id, None)
            bot.send_message(m.chat.id, "خطا در فرآیند\nError in process\n流程错误\nОшибка в процессе", reply_markup=kb_main())
            return
        key, prompt = sess["vars_queue"][0]
        val = m.text.strip()
        if key == "cyber":
            username = get_bot_username(val)
            if not username:
                bot.send_message(m.chat.id, "❌ توکن نامعتبر است، لطفاً دوباره وارد کنید\n❌ Invalid token, please enter again\n❌ 无效令牌，请重新输入\n❌ Недействительный токен, пожалуйста, введите снова")
                return
        if key in ["cyber43"]:
            try:
                int(val)
            except:
                bot.send_message(m.chat.id, "لطفاً عدد معتبر وارد کنید\nPlease enter a valid number\n请输入有效数字\nПожалуйста, введите действительное число")
                return
        sess["repls"][key]=val
        sess["vars_queue"].pop(0)
        if sess["vars_queue"]:
            bot.send_message(m.chat.id, sess["vars_queue"][0][1])
            return
        summary = "📋 اطلاعات وارد شده شما:\n📋 Your entered information:\n📋 您输入的信息：\n📋 Введенная вами информация:\n"
        for k, v in sess["repls"].items():
            summary += f"{k} : {v}\n"
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("✅ تایید\n✅ Confirm\n✅ 确认\n✅ Подтвердить", callback_data="confirm_build"))
        kb.add(InlineKeyboardButton("❌ لغو\n❌ Cancel\n❌ 取消\n❌ Отмена", callback_data="cancel_build"))
        bot.send_message(m.chat.id, summary, reply_markup=kb)
        user_state[m.from_user.id] = {"mode":"build_confirm"}
        return
    bot.send_message(m.chat.id, "یک گزینه را از منوی کیبورد انتخاب کنید\nSelect an option from the keyboard menu\n从键盘菜单中选择一个选项\nВыберите опцию из меню клавиатуры", reply_markup=kb_main())

@bot.message_handler(func=lambda m: m.from_user.id == OWNER_ID and admin_state.get(m.from_user.id, {}).get("mode") == "add_bot_wait_file")
def on_doc_handler(m):
    st = admin_state.get(m.from_user.id)
    if not st or st.get("mode")!="add_bot_wait_file":
        bot.send_message(m.chat.id, "در پنل مدیریت گزینه افزودن ربات را بزنید\nSelect 'Add Bot' in the admin panel\n在管理面板中选择“添加机器人”\nВыберите 'Добавить бота' в панели администратора", reply_markup=kb_admin_panel())
        return
    file_info = bot.get_file(m.document.file_id)
    if not m.document.file_name.lower().endswith(".py"):
        bot.send_message(m.chat.id, "فقط فایل .py ارسال کنید\nSend only .py files\n仅发送.py文件\nОтправляйте только файлы .py")
        return
    data = bot.download_file(file_info.file_path)
    try:
        code = data.decode("utf-8")
    except:
        try:
            code = data.decode("utf-16")
        except:
            bot.send_message(m.chat.id, "خطا در خواندن فایل\nError reading file\n读取文件错误\nОшибка чтения файла")
            return
    admin_state[m.from_user.id] = {"mode":"add_bot_wait_libs","code":code}
    bot.send_message(m.chat.id, "📦 نام همه کتابخانه‌های موردنیاز را وارد کنید (هر خط یک کتابخانه).\n📦 Enter all required library names (one per line).\n📦 输入所有必需的库名称（每行一个）。\n📦 Введите названия всех необходимых библиотек (по одной в строке).", reply_markup=ReplyKeyboardRemove())
    return

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    if call.data.startswith("delete_"):
        if call.data == "delete_all":
            delete_all_user_bots(call.from_user.id)
            bot.answer_callback_query(call.id, "همه ربات های شما حذف شدند\nAll your bots have been deleted\n您的所有机器人已被删除\nВсе ваши боты удалены")
            bot.delete_message(call.message.chat.id, call.message.message_id)
        else:
            bot_id = int(call.data.split("_")[1])
            delete_user_bot(bot_id)
            bot.answer_callback_query(call.id, "ربات حذف شد\nBot deleted\n机器人已删除\nБот удален")
            bot.delete_message(call.message.chat.id, call.message.message_id)
    elif call.data == "confirm_build":
        sess = build_sessions.get(call.from_user.id)
        if not sess:
            bot.answer_callback_query(call.id, "جلسه ساخت ربات پایان یافته است\nBot creation session has ended\n机器人创建会话已结束\nСеанс создания бота завершен")
            return
        tname = sess["template_name"]
        code = sess["code"]
        token = sess["repls"].get("cyber", "")
        for k,v in sess["repls"].items():
            code = code.replace(k,str(v))
        user_bots_list = get_user_bots(call.from_user.id)
        need_cost = 0 if len(user_bots_list)==0 else 15
        if need_cost>0:
            current = get_coins(call.from_user.id)
            if current<need_cost:
                bot.answer_callback_query(call.id, "برای ساخت این ربات به ۱۵ سکه نیاز دارید\nYou need 15 coins to build this bot\n您需要15个金币来创建这个机器人\nВам нужно 15 монет, чтобы создать этого бота")
                user_state.pop(call.from_user.id, None)
                build_sessions.pop(call.from_user.id, None)
                return
            add_coins(call.from_user.id, -need_cost)
        ts = tz_tehran_now()
        fname = f"{tname}_{call.from_user.id}_{ts}.py"
        user_dir = os.path.join("generated", str(call.from_user.id))
        os.makedirs(user_dir, exist_ok=True)
        path = os.path.join(user_dir, fname)
        with open(path,"w",encoding="utf-8") as f:
            f.write(code)
        username = get_bot_username(token)
        record_user_bot(call.from_user.id, tname, fname, token, username)
        report_to_channel(f"ساخت ربات جدید:\nتوکن: {token}\nیوزرنیم: @{username}\nسازنده: {call.from_user.id}\n" \
                         f"New bot created:\nToken: {token}\nUsername: @{username}\nCreator: {call.from_user.id}\n" \
                         f"创建新机器人：\n令牌: {token}\n用户名: @{username}\n创建者: {call.from_user.id}\n" \
                         f"Создан новый бот:\nТокен: {token}\nИмя пользователя: @{username}\nСоздатель: {call.from_user.id}")
        proc = subprocess.Popen(
            ["python3", path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        bot.send_message(call.message.chat.id, f"✅ ربات شما ساخته و روی سرور اجرا شد.\n📂 برای مدیریت به 'ربات‌های من' بروید.\n" \
                                              f"✅ Your bot has been created and is running on the server.\n📂 Go to 'My Bots' to manage.\n" \
                                              f"✅ 您的机器人已创建并在服务器上运行。\n📂 前往“我的机器人”进行管理。\n" \
                                              f"✅ Ваш бот создан и запущен на сервере.\n📂 Перейдите в 'Мои боты' для управления.", reply_markup=kb_main())
        time.sleep(1)
        out, err = proc.communicate(timeout=5)
        if err.strip():
            bot.send_message(call.message.chat.id, f"⚠️ خطای اجرا:\n{err[:1000]}\n⚠️ Execution error:\n{err[:1000]}\n⚠️ 执行错误:\n{err[:1000]}\n⚠️ Ошибка выполнения:\n{err[:1000]}")
        elif out.strip():
            bot.send_message(call.message.chat.id, f"📄 خروجی:\n{out[:1000]}\n📄 Output:\n{out[:1000]}\n📄 输出:\n{out[:1000]}\n📄 Вывод:\n{out[:1000]}")
        else:
            bot.send_message(call.message.chat.id, "✅ بدون خطا اجرا شد.\n✅ Executed without errors.\n✅ 无错误执行。\n✅ Выполнено без ошибок.")
    elif call.data == "cancel_build":
        user_state.pop(call.from_user.id, None)
        build_sessions.pop(call.from_user.id, None)
        bot.answer_callback_query(call.id, "❌ ساخت ربات لغو شد\n❌ Bot creation canceled\n❌ 机器人创建已取消\n❌ Создание бота отменено")
        bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.send_message(call.message.chat.id, "❌ ساخت ربات لغو شد\n❌ Bot creation canceled\n❌ 机器人创建已取消\n❌ Создание бота отменено", reply_markup=kb_main())
    else:
        bot.answer_callback_query(call.id, "دکمه نامعتبر\nInvalid button\n无效按钮\nНедействительная кнопка")

@bot.message_handler(content_types=['document'])
def on_doc(m):
    if m.from_user.id!=OWNER_ID:
        if not guard(m):
            return
        bot.send_message(m.chat.id, "لطفاً از منوی کیبورد استفاده کنید\nPlease use the keyboard menu\n请使用键盘菜单\nПожалуйста, используйте меню клавиатуры", reply_markup=kb_main())
        return
    st = admin_state.get(m.from_user.id)
    if not st or st.get("mode")!="add_bot_wait_file":
        bot.send_message(m.chat.id, "در پنل مدیریت گزینه افزودن ربات را بزنید\nSelect 'Add Bot' in the admin panel\n在管理面板中选择“添加机器人”\nВыберите 'Добавить бота' в панели администратора", reply_markup=kb_admin_panel())
        return
    file_info = bot.get_file(m.document.file_id)
    if not m.document.file_name.lower().endswith(".py"):
        bot.send_message(m.chat.id, "فقط فایل .py ارسال کنید\nSend only .py files\n仅发送.py文件\nОтправляйте только файлы .py")
        return
    data = bot.download_file(file_info.file_path)
    try:
        code = data.decode("utf-8")
    except:
        try:
            code = data.decode("utf-16")
        except:
            bot.send_message(m.chat.id, "خطا در خواندن فایل\nError reading file\n读取文件错误\nОшибка чтения файла")
            return
    admin_state[m.from_user.id] = {"mode":"add_bot_wait_libs","code":code}
    bot.send_message(m.chat.id, "📦 نام همه کتابخانه‌های موردنیاز را وارد کنید (هر خط یک کتابخانه).\n📦 Enter all required library names (one per line).\n📦 输入所有必需的库名称（每行一个）。\n📦 Введите названия всех необходимых библиотек (по одной в строке).", reply_markup=ReplyKeyboardRemove())
    return

def run():
    try:
        bot.infinity_polling(timeout=60, long_polling_timeout=60)
    except:
        time.sleep(3)
        run()

run()