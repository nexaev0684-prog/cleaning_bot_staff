import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import json
import os
from datetime import datetime
import time
import threading
import random

# ТОКЕН ВТОРОГО БОТА (ДЛЯ ПЕРСОНАЛА)
TOKEN = "8627698705:AAFOFLtsWYf_DqbdUyYdpIX0uci5cwNGuPU"
bot = telebot.TeleBot(TOKEN)

MANAGER_PASSWORD = "manager2026"
STAFF_PASSWORD = "staff2026"

# Общая папка для обмена данными (должна быть одинаковой с клиентским ботом)
SHARED_FOLDER = "/home/container/shared_data"
NEW_ORDERS_FILE = os.path.join(SHARED_FOLDER, "new_orders.json")
ACTIVE_ORDERS_FILE = os.path.join(SHARED_FOLDER, "active_orders.json")
ARCHIVE_FILE = os.path.join(SHARED_FOLDER, "archive.json")
STAFF_FILE = os.path.join(SHARED_FOLDER, "staff.json")

# Создаем папку если её нет
if not os.path.exists(SHARED_FOLDER):
    os.makedirs(SHARED_FOLDER)

USERS_DATA = {}

# ============ РАБОТА С ФАЙЛАМИ ============
def load_new_orders():
    """Загружает новые заказы от клиентов"""
    if os.path.exists(NEW_ORDERS_FILE):
        with open(NEW_ORDERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_new_orders(orders):
    with open(NEW_ORDERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)

def load_active_orders():
    if os.path.exists(ACTIVE_ORDERS_FILE):
        with open(ACTIVE_ORDERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_active_orders(orders):
    with open(ACTIVE_ORDERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)

def load_archive():
    if os.path.exists(ARCHIVE_FILE):
        with open(ARCHIVE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_archive(archive):
    with open(ARCHIVE_FILE, 'w', encoding='utf-8') as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)

def load_staff():
    if os.path.exists(STAFF_FILE):
        with open(STAFF_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_staff(staff):
    with open(STAFF_FILE, 'w', encoding='utf-8') as f:
        json.dump(staff, f, ensure_ascii=False, indent=2)

def format_price(price):
    """Форматирует цену"""
    return f"{int(price)}₽"

# ============ ФУНКЦИЯ ПРОВЕРКИ НОВЫХ ЗАКАЗОВ ============
def check_new_orders():
    """Функция для периодической проверки новых заказов"""
    last_checked_count = 0
    
    while True:
        try:
            new_orders = load_new_orders()
            current_count = len(new_orders)
            
            # Если появились новые заказы
            if current_count > last_checked_count:
                managers = load_staff()
                for manager_id, manager in managers.items():
                    if manager.get('role') == 'manager':
                        for order in new_orders[last_checked_count:]:
                            text = f"""🔔 *НОВЫЙ ЗАКАЗ #{order.get('order_id')}!*

👤 Клиент: {order.get('name')}
📞 Телефон: {order.get('phone')}
🏠 Адрес: {order.get('address')}
📝 Услуга: {order.get('service_name')}
💰 Сумма: {format_price(order.get('total'))}

📊 Детали: {order.get('details')}

📌 Зайдите в раздел "Новые заявки" для распределения"""
                            try:
                                bot.send_message(manager_id, text, parse_mode="Markdown")
                            except:
                                pass
                
                last_checked_count = current_count
            
            time.sleep(5)  # Проверяем каждые 5 секунд
        except Exception as e:
            print(f"Ошибка при проверке заказов: {e}")
            time.sleep(5)

# Запускаем поток для проверки новых заказов
threading.Thread(target=check_new_orders, daemon=True).start()

# ============ КЛАВИАТУРЫ ============
def main_keyboard():
    keyboard = InlineKeyboardMarkup(row_width=2)
    btn_staff = InlineKeyboardButton("🧹 СОТРУДНИК", callback_data="mode_staff")
    btn_manager = InlineKeyboardButton("📊 МЕНЕДЖЕР", callback_data="mode_manager")
    keyboard.add(btn_staff, btn_manager)
    return keyboard

def staff_menu_keyboard():
    keyboard = InlineKeyboardMarkup(row_width=1)
    btn1 = InlineKeyboardButton("📋 Мои заказы", callback_data="staff_my_orders")
    btn2 = InlineKeyboardButton("✅ Завершенные", callback_data="staff_completed")
    btn3 = InlineKeyboardButton("💰 Моя статистика", callback_data="staff_stats")
    btn4 = InlineKeyboardButton("🔙 Выход", callback_data="back_to_main")
    keyboard.add(btn1, btn2, btn3, btn4)
    return keyboard

def manager_menu_keyboard():
    keyboard = InlineKeyboardMarkup(row_width=2)
    btn1 = InlineKeyboardButton("📋 Новые заявки", callback_data="manager_new_orders")
    btn2 = InlineKeyboardButton("👥 Распределить", callback_data="manager_distribute")
    btn3 = InlineKeyboardButton("📦 Активные заказы", callback_data="manager_active_orders")
    btn4 = InlineKeyboardButton("🗄️ Архив", callback_data="manager_archive")
    btn5 = InlineKeyboardButton("💰 Финансовая статистика", callback_data="manager_finance_stats")
    btn6 = InlineKeyboardButton("📊 Статистика сотрудников", callback_data="manager_staff_stats")
    btn7 = InlineKeyboardButton("👥 Сотрудники", callback_data="manager_staff_list")
    btn8 = InlineKeyboardButton("➕ Добавить сотрудника", callback_data="manager_add_staff")
    btn9 = InlineKeyboardButton("🔙 Выход", callback_data="back_to_main")
    keyboard.add(btn1, btn2, btn3, btn4, btn5, btn6, btn7, btn8, btn9)
    return keyboard

def staff_order_keyboard(order_id):
    keyboard = InlineKeyboardMarkup(row_width=2)
    btn_start = InlineKeyboardButton("🚀 Начать выполнение", callback_data=f"staff_start_{order_id}")
    btn_complete = InlineKeyboardButton("✅ Завершить", callback_data=f"staff_complete_{order_id}")
    keyboard.add(btn_start, btn_complete)
    return keyboard

def assign_staff_keyboard(order_id):
    staff_list = load_staff()
    keyboard = InlineKeyboardMarkup(row_width=1)
    has_staff = False
    for staff_id, staff in staff_list.items():
        if staff.get('role') == 'staff':
            btn = InlineKeyboardButton(f"🧹 {staff.get('name')}", callback_data=f"assign_to_{staff_id}_{order_id}")
            keyboard.add(btn)
            has_staff = True
    if not has_staff:
        btn = InlineKeyboardButton("❌ Нет сотрудников", callback_data="no_action")
        keyboard.add(btn)
    btn_back = InlineKeyboardButton("🔙 Назад", callback_data="manager_new_orders")
    keyboard.add(btn_back)
    return keyboard

def archive_actions_keyboard(order_id):
    keyboard = InlineKeyboardMarkup(row_width=2)
    btn_return = InlineKeyboardButton("🔄 Вернуть в работу", callback_data=f"return_from_archive_{order_id}")
    btn_delete = InlineKeyboardButton("🗑️ Удалить", callback_data=f"delete_archive_{order_id}")
    keyboard.add(btn_return, btn_delete)
    return keyboard

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    if user_id in USERS_DATA:
        del USERS_DATA[user_id]
    
    bot.send_message(
        user_id, 
        "👋 Добро пожаловать в панель управления!\n\nВыберите режим:",
        reply_markup=main_keyboard()
    )

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    user_id = call.from_user.id
    data = call.data
    
    try:
        if data == "mode_staff":
            USERS_DATA[user_id] = {'step': 'staff_auth'}
            bot.edit_message_text(
                "🧹 Режим СОТРУДНИК\n\nВведите пароль:",
                user_id,
                call.message.message_id
            )
            bot.answer_callback_query(call.id)
        
        elif data == "mode_manager":
            USERS_DATA[user_id] = {'step': 'manager_auth'}
            bot.edit_message_text(
                "📊 Режим МЕНЕДЖЕР\n\nВведите пароль:",
                user_id,
                call.message.message_id
            )
            bot.answer_callback_query(call.id)
        
        elif data == "back_to_main":
            if user_id in USERS_DATA:
                del USERS_DATA[user_id]
            bot.edit_message_text(
                "👋 Выберите режим:",
                user_id,
                call.message.message_id,
                reply_markup=main_keyboard()
            )
            bot.answer_callback_query(call.id)
        
        # ============ МЕНЕДЖЕР ============
        elif data == "manager_new_orders":
            new_orders = load_new_orders()
            
            if not new_orders:
                bot.send_message(user_id, "📭 *Нет новых заявок*", parse_mode="Markdown")
            else:
                for order in new_orders:
                    text = f"""📋 *Заявка #{order.get('order_id')}*

👤 Клиент: {order.get('name')}
📞 Телефон: {order.get('phone')}
🏠 Адрес: {order.get('address')}
📝 Услуга: {order.get('service_name')}
💰 *Сумма:* {format_price(order.get('total'))}

📊 Детали: {order.get('details')}
🕐 Создана: {order.get('created_at')}"""
                    bot.send_message(user_id, text, parse_mode="Markdown", reply_markup=assign_staff_keyboard(order.get('order_id')))
            bot.answer_callback_query(call.id)
        
        elif data == "manager_distribute":
            new_orders = load_new_orders()
            
            if not new_orders:
                bot.send_message(user_id, "📭 *Нет заявок для распределения*", parse_mode="Markdown")
            else:
                for order in new_orders:
                    text = f"""📋 *Заявка #{order.get('order_id')}*
👤 {order.get('name')}
💰 {format_price(order.get('total'))}
📝 {order.get('service_name')}

Выберите сотрудника:"""
                    bot.send_message(user_id, text, parse_mode="Markdown", reply_markup=assign_staff_keyboard(order.get('order_id')))
            bot.answer_callback_query(call.id)
        
        elif data.startswith("assign_to_"):
            parts = data.split("_")
            staff_id = parts[2]
            order_id = parts[3]
            
            # Находим заказ в новых
            new_orders = load_new_orders()
            order_to_assign = None
            for order in new_orders:
                if str(order.get('order_id')) == order_id:
                    order_to_assign = order
                    break
            
            if order_to_assign:
                # Удаляем из новых
                new_orders = [o for o in new_orders if str(o.get('order_id')) != order_id]
                save_new_orders(new_orders)
                
                # Добавляем в активные
                active_orders = load_active_orders()
                order_to_assign['status'] = 'assigned'
                order_to_assign['assigned_to'] = staff_id
                order_to_assign['assigned_at'] = datetime.now().strftime("%Y-%m-%d %H:%M")
                active_orders.append(order_to_assign)
                save_active_orders(active_orders)
                
                # Уведомляем сотрудника
                staff_list = load_staff()
                if staff_id in staff_list:
                    staff_text = f"""🔔 *Вам назначен новый заказ!*

📋 Заказ #{order_id}
👤 Клиент: {order_to_assign.get('name')}
🏠 Адрес: {order_to_assign.get('address')}
📝 Услуга: {order_to_assign.get('service_name')}
💰 *Сумма:* {format_price(order_to_assign.get('total'))}

📊 Детали: {order_to_assign.get('details')}

✅ Пожалуйста, свяжитесь с клиентом!"""
                    try:
                        bot.send_message(staff_id, staff_text, parse_mode="Markdown", 
                                       reply_markup=staff_order_keyboard(order_id))
                    except Exception as e:
                        print(f"Ошибка при отправке уведомления: {e}")
                
                bot.send_message(user_id, f"✅ *Заявка #{order_id} назначена сотруднику!*", parse_mode="Markdown")
            bot.answer_callback_query(call.id)
        
        elif data == "manager_active_orders":
            active_orders = load_active_orders()
            
            if not active_orders:
                bot.send_message(user_id, "📭 *Нет активных заказов*", parse_mode="Markdown")
            else:
                staff_list = load_staff()
                for order in active_orders:
                    staff_name = staff_list.get(order.get('assigned_to'), {}).get('name', 'Неизвестно')
                    text = f"""📦 *Заказ #{order.get('order_id')}*

👤 Клиент: {order.get('name')}
🧹 Сотрудник: {staff_name}
📞 Телефон: {order.get('phone')}
🏠 Адрес: {order.get('address')}
📝 Статус: {'В работе' if order.get('status') == 'in_progress' else 'Назначен'}

💰 Сумма: {format_price(order.get('total'))}
🕐 Назначен: {order.get('assigned_at')}"""
                    bot.send_message(user_id, text, parse_mode="Markdown")
            bot.answer_callback_query(call.id)
        
        elif data == "manager_archive":
            archive = load_archive()
            if not archive:
                bot.send_message(user_id, "🗄️ *Архив пуст*", parse_mode="Markdown")
            else:
                for order in archive:
                    text = f"""📦 *Архивная заявка #{order.get('order_id')}*

👤 Клиент: {order.get('name')}
📝 Услуга: {order.get('service_name')}
💰 Сумма: {format_price(order.get('total'))}
📌 Статус: {order.get('status')}
📅 Завершена: {order.get('completed_at', order.get('archived_at', 'Не указано'))}"""
                    bot.send_message(user_id, text, parse_mode="Markdown", reply_markup=archive_actions_keyboard(order.get('order_id')))
            bot.answer_callback_query(call.id)
        
        elif data.startswith("return_from_archive_"):
            order_id = data.split("_")[3]
            archive = load_archive()
            
            order_to_return = None
            for order in archive:
                if str(order.get('order_id')) == order_id:
                    order_to_return = order
                    break
            
            if order_to_return:
                # Удаляем из архива
                archive = [o for o in archive if str(o.get('order_id')) != order_id]
                save_archive(archive)
                
                # Добавляем в новые
                new_orders = load_new_orders()
                order_to_return['status'] = 'new'
                order_to_return['returned_from_archive'] = datetime.now().strftime("%Y-%m-%d %H:%M")
                new_orders.append(order_to_return)
                save_new_orders(new_orders)
                
                bot.send_message(user_id, f"🔄 *Заявка #{order_id} возвращена в новые заявки!*", parse_mode="Markdown")
            bot.answer_callback_query(call.id)
        
        elif data.startswith("delete_archive_"):
            order_id = data.split("_")[2]
            archive = load_archive()
            
            archive = [o for o in archive if str(o.get('order_id')) != order_id]
            save_archive(archive)
            
            bot.send_message(user_id, f"🗑️ *Заявка #{order_id} удалена из архива!*", parse_mode="Markdown")
            bot.answer_callback_query(call.id)
        
        elif data == "manager_finance_stats":
            active_orders = load_active_orders()
            archive = load_archive()
            staff_list = load_staff()
            
            total_completed_value = sum(o.get('total', 0) for o in archive)
            total_active_value = sum(o.get('total', 0) for o in active_orders)
            
            # Статистика по сотрудникам
            staff_stats = ""
            for staff_id, staff in staff_list.items():
                if staff.get('role') == 'staff':
                    completed = [o for o in archive if o.get('completed_by') == staff_id]
                    completed_count = len(completed)
                    completed_sum = sum(o.get('total', 0) for o in completed)
                    if completed_count > 0:
                        staff_stats += f"\n🧹 *{staff.get('name')}*: {completed_count} заказов, {format_price(completed_sum)}"
            
            text = f"""💰 *ФИНАНСОВАЯ СТАТИСТИКА*\n
━━━━━━━━━━━━━━━━━━━━━
📊 *ОБЩАЯ ИНФОРМАЦИЯ:*
━━━━━━━━━━━━━━━━━━━━━
📋 Всего заказов: {len(archive) + len(active_orders)}
✅ Завершено заказов: {len(archive)}
🔄 Активных заказов: {len(active_orders)}

━━━━━━━━━━━━━━━━━━━━━
💰 *ДОХОДЫ:*
━━━━━━━━━━━━━━━━━━━━━
🏢 Сумма завершенных заказов: {format_price(total_completed_value)}
💵 Сумма активных заказов: {format_price(total_active_value)}

━━━━━━━━━━━━━━━━━━━━━
👥 *СТАТИСТИКА СОТРУДНИКОВ:*{staff_stats if staff_stats else '\nНет данных'}

━━━━━━━━━━━━━━━━━━━━━
💫 *Продолжайте в том же духе!*"""
            
            bot.send_message(user_id, text, parse_mode="Markdown")
            bot.answer_callback_query(call.id)
        
        elif data == "manager_staff_stats":
            active_orders = load_active_orders()
            archive = load_archive()
            staff_list = load_staff()
            
            if not staff_list:
                bot.send_message(user_id, "👥 *Нет зарегистрированных сотрудников*", parse_mode="Markdown")
            else:
                text = "📊 *СТАТИСТИКА СОТРУДНИКОВ*\n━━━━━━━━━━━━━━━━━━━━━\n\n"
                
                for staff_id, staff in staff_list.items():
                    if staff.get('role') == 'staff':
                        completed = [o for o in archive if o.get('completed_by') == staff_id]
                        in_progress = [o for o in active_orders if o.get('assigned_to') == staff_id and o.get('status') == 'in_progress']
                        assigned = [o for o in active_orders if o.get('assigned_to') == staff_id and o.get('status') == 'assigned']
                        
                        completed_count = len(completed)
                        completed_sum = sum(o.get('total', 0) for o in completed)
                        
                        text += f"🧹 *{staff.get('name')}*\n"
                        text += f"━━━━━━━━━━━━━━━━━━━━━\n"
                        text += f"✅ Выполнено заказов: {completed_count}\n"
                        text += f"💰 Сумма заказов: {format_price(completed_sum)}\n"
                        
                        if in_progress:
                            text += f"🔄 В работе: {len(in_progress)} заказов\n"
                        if assigned:
                            text += f"📋 Назначено: {len(assigned)} заказов\n"
                        
                        if completed_count > 0:
                            avg_check = completed_sum // completed_count
                            text += f"⭐ Средний чек: {format_price(avg_check)}\n"
                        
                        text += "\n"
                
                bot.send_message(user_id, text, parse_mode="Markdown")
            bot.answer_callback_query(call.id)
        
        elif data == "manager_staff_list":
            staff_list = load_staff()
            if not staff_list:
                bot.send_message(user_id, "👥 *Нет зарегистрированных сотрудников*", parse_mode="Markdown")
            else:
                text = "👥 *СПИСОК СОТРУДНИКОВ:*\n\n"
                active_orders = load_active_orders()
                for staff_id, staff in staff_list.items():
                    if staff.get('role') == 'staff':
                        active_count = sum(1 for o in active_orders if o.get('assigned_to') == staff_id)
                        text += f"• {staff.get('name')} - активных заказов: {active_count}\n"
                bot.send_message(user_id, text, parse_mode="Markdown")
            bot.answer_callback_query(call.id)
        
        elif data == "manager_add_staff":
            USERS_DATA[user_id] = {'step': 'add_staff_name'}
            bot.send_message(user_id, "➕ *Добавление сотрудника*\n\nВведите имя сотрудника:", parse_mode="Markdown")
            bot.answer_callback_query(call.id)
        
        # ============ СОТРУДНИК ============
        elif data == "staff_my_orders":
            active_orders = load_active_orders()
            my_orders = [o for o in active_orders if o.get('assigned_to') == str(user_id)]
            
            if not my_orders:
                bot.send_message(user_id, "📭 *У вас нет активных заказов*", parse_mode="Markdown")
            else:
                for order in my_orders:
                    text = f"""📦 *Заказ #{order.get('order_id')}*

👤 Клиент: {order.get('name')}
🏠 Адрес: {order.get('address')}
📝 Услуга: {order.get('service_name')}
💰 *Сумма:* {format_price(order.get('total'))}
📊 Статус: {'В работе' if order.get('status') == 'in_progress' else 'Назначен'}

📋 Детали: {order.get('details')}"""
                    bot.send_message(user_id, text, parse_mode="Markdown", reply_markup=staff_order_keyboard(order.get('order_id')))
            bot.answer_callback_query(call.id)
        
        elif data.startswith("staff_start_"):
            order_id = data.split("_")[2]
            active_orders = load_active_orders()
            
            for order in active_orders:
                if str(order.get('order_id')) == order_id and order.get('assigned_to') == str(user_id):
                    order['status'] = 'in_progress'
                    order['started_at'] = datetime.now().strftime("%Y-%m-%d %H:%M")
                    save_active_orders(active_orders)
                    bot.send_message(user_id, f"🚀 *Заказ #{order_id} начат!*\n\nУдачной работы!", parse_mode="Markdown")
                    break
            bot.answer_callback_query(call.id)
        
        elif data.startswith("staff_complete_"):
            order_id = data.split("_")[2]
            active_orders = load_active_orders()
            
            order_to_complete = None
            for order in active_orders:
                if str(order.get('order_id')) == order_id and order.get('assigned_to') == str(user_id):
                    order_to_complete = order
                    break
            
            if order_to_complete:
                # Удаляем из активных
                active_orders = [o for o in active_orders if str(o.get('order_id')) != order_id]
                save_active_orders(active_orders)
                
                # Добавляем в архив
                archive = load_archive()
                order_to_complete['status'] = 'completed'
                order_to_complete['completed_by'] = user_id
                order_to_complete['completed_at'] = datetime.now().strftime("%Y-%m-%d %H:%M")
                archive.append(order_to_complete)
                save_archive(archive)
                
                earned = order_to_complete.get('total', 0)
                bot.send_message(user_id, f"✅ *Заказ #{order_id} завершен!*\n\n💰 Сумма заказа: {format_price(earned)}\n\nСпасибо за работу!", parse_mode="Markdown")
            bot.answer_callback_query(call.id)
        
        elif data == "staff_completed":
            archive = load_archive()
            my_completed = [o for o in archive if o.get('completed_by') == str(user_id)]
            
            if not my_completed:
                bot.send_message(user_id, "📭 *Нет завершенных заказов*", parse_mode="Markdown")
            else:
                text = "✅ *ВАШИ ЗАВЕРШЕННЫЕ ЗАКАЗЫ:*\n\n"
                total_earned = 0
                for order in my_completed:
                    earned = order.get('total', 0)
                    total_earned += earned
                    text += f"#{order.get('order_id')} - {order.get('service_name')} - {format_price(earned)}\n"
                text += f"\n💰 *Всего заработано: {format_price(total_earned)}*"
                bot.send_message(user_id, text, parse_mode="Markdown")
            bot.answer_callback_query(call.id)
        
        elif data == "staff_stats":
            archive = load_archive()
            my_completed = [o for o in archive if o.get('completed_by') == str(user_id)]
            total_earned = sum(o.get('total', 0) for o in my_completed)
            
            stats_text = f"""📊 *МОЯ СТАТИСТИКА*\n\n
✅ Выполнено заказов: {len(my_completed)}
💰 Заработано всего: {format_price(total_earned)}
⭐ Средний чек: {format_price(total_earned // len(my_completed)) if my_completed else 0}

🏆 Отличная работа! Продолжайте в том же духе!"""
            
            bot.send_message(user_id, stats_text, parse_mode="Markdown")
            bot.answer_callback_query(call.id)
    
    except Exception as e:
        print(f"Ошибка в handle_callback: {e}")
        try:
            bot.answer_callback_query(call.id, "Ошибка!", show_alert=True)
        except:
            pass

@bot.message_handler(func=lambda message: True)
def handle_text(message):
    user_id = message.from_user.id
    text = message.text
    
    try:
        # Авторизация сотрудника
        if user_id in USERS_DATA and USERS_DATA[user_id].get('step') == 'staff_auth':
            if text == STAFF_PASSWORD:
                USERS_DATA[user_id] = {'role': 'staff', 'step': 'set_staff_name'}
                bot.send_message(user_id, "✅ *Доступ разрешен!*\n\nВведите ваше имя:", parse_mode="Markdown")
            else:
                bot.send_message(user_id, "❌ *Неверный пароль*", parse_mode="Markdown")
                del USERS_DATA[user_id]
        
        # Установка имени сотрудника
        elif user_id in USERS_DATA and USERS_DATA[user_id].get('step') == 'set_staff_name':
            USERS_DATA[user_id]['name'] = text
            USERS_DATA[user_id]['step'] = None
            
            staff = load_staff()
            # Проверяем, существует ли уже этот пользователь
            if str(user_id) not in staff:
                staff[str(user_id)] = {'name': text, 'role': 'staff', 'registered_at': datetime.now().strftime("%Y-%m-%d %H:%M")}
                save_staff(staff)
            
            bot.send_message(
                user_id,
                f"✅ *Добро пожаловать, {text}!*\n\nВы вошли как сотрудник.",
                parse_mode="Markdown",
                reply_markup=staff_menu_keyboard()
            )
        
        # Авторизация менеджера
        elif user_id in USERS_DATA and USERS_DATA[user_id].get('step') == 'manager_auth':
            if text == MANAGER_PASSWORD:
                USERS_DATA[user_id] = {'role': 'manager', 'step': 'set_manager_name'}
                bot.send_message(user_id, "✅ *Доступ разрешен!*\n\nВведите ваше имя:", parse_mode="Markdown")
            else:
                bot.send_message(user_id, "❌ *Неверный пароль*", parse_mode="Markdown")
                del USERS_DATA[user_id]
        
        # Установка имени менеджера
        elif user_id in USERS_DATA and USERS_DATA[user_id].get('step') == 'set_manager_name':
            USERS_DATA[user_id]['name'] = text
            USERS_DATA[user_id]['step'] = None
            
            staff = load_staff()
            if str(user_id) not in staff:
                staff[str(user_id)] = {'name': text, 'role': 'manager', 'registered_at': datetime.now().strftime("%Y-%m-%d %H:%M")}
                save_staff(staff)
            
            bot.send_message(
                user_id,
                f"✅ *Добро пожаловать, {text}!*\n\nВы вошли как менеджер.",
                parse_mode="Markdown",
                reply_markup=manager_menu_keyboard()
            )
        
        # Добавление сотрудника менеджером
        elif user_id in USERS_DATA and USERS_DATA[user_id].get('step') == 'add_staff_name':
            USERS_DATA[user_id]['new_staff_name'] = text
            USERS_DATA[user_id]['step'] = 'add_staff_phone'
            bot.send_message(user_id, "📱 *Введите номер телефона сотрудника:*", parse_mode="Markdown")
        
        elif user_id in USERS_DATA and USERS_DATA[user_id].get('step') == 'add_staff_phone':
            name = USERS_DATA[user_id]['new_staff_name']
            phone = text
            staff_password = str(random.randint(100000, 999999))
            
            staff = load_staff()
            # Создаем новый ID для сотрудника
            new_id = str(max([int(k) for k in staff.keys() if k.isdigit()] + [0]) + 1)
            staff[new_id] = {
                'name': name,
                'phone': phone,
                'role': 'staff',
                'password': staff_password,
                'created_by': user_id,
                'created_at': datetime.now().strftime("%Y-%m-%d %H:%M")
            }
            save_staff(staff)
            
            bot.send_message(
                user_id,
                f"✅ *Сотрудник добавлен!*\n\n👤 Имя: {name}\n📞 Телефон: {phone}\n🔑 Пароль: {staff_password}\n\nПередайте пароль сотруднику для входа.",
                parse_mode="Markdown"
            )
            
            del USERS_DATA[user_id]
    
    except Exception as e:
        print(f"Ошибка в handle_text: {e}")
        bot.send_message(user_id, f"❌ Произошла ошибка. Попробуйте позже.", parse_mode="Markdown")

print("=" * 60)
print("🤖 БОТ ДЛЯ ПЕРСОНАЛА ЗАПУЩЕН!")
print("=" * 60)
print("📌 ПАРОЛИ:")
print("   Менеджер: manager2026")
print("   Сотрудник: staff2026")
print("=" * 60)
print("📂 ОБЩАЯ ПАПКА:", SHARED_FOLDER)
print("=" * 60)

bot.infinity_polling()