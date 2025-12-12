from logic import DB_Manager
import telebot
from config import *
from telebot.types import InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from telebot import types
   
bot = telebot.TeleBot(TOKEN)
db = DB_Manager(DATABASE)
user_states = {}
user_escalation_data = {}
# Константа для состояния, чтобы избежать опечаток
STATE_WAITING_FOR_DESCRIPTION = 'WAITING_FOR_DESCRIPTION'

@bot.message_handler(['start'])
def start_handler(message):
    bot.send_message(message.chat.id, "Здравствуйте! мы интернет-магазин <em>'Продаем все на свете'!</em> На связи тех поддержка, с чем у вас возникли проблемы?", parse_mode='html')
    markup = types.InlineKeyboardMarkup()
    categories = db.get_category()
    for category_name in categories:
        markup.add(InlineKeyboardButton(text=category_name, callback_data= f'cat_{category_name}'))
    bot.reply_to(message, "Выберите категорию проблемы или задайте вопрос", reply_markup=markup)

  
@bot.callback_query_handler(func=lambda call: call.data.startswith('cat_'))
def handle_faq_category(call):
    category_name = call.data.split('_')[1]
    faqs = db.get_faqs_by_category(category_name)
    response_text = f"💡 Готовые решения по категории {category_name}:\n\n"
    for question, answer in faqs:
        response_text += f"❓ {question}\n➡️ {answer}\n\n"
    markup = types.InlineKeyboardMarkup()
    if category_name in ['PRODUCT', 'INFO']:
        department = 'SALES'
    else:
        department = 'PROGRAMMERS' # SITE, SUPPORT, STATUS
        
    markup.add(types.InlineKeyboardButton(
        text="❌ Не нашел ответа. Нужен специалист.", 
        callback_data=f'escalate_{department}'
    ))
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=response_text,
        reply_markup=markup
    )
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data.startswith('escalate_'))
def handle_escalate_callback(call):
    user_id = call.from_user.id
    department = call.data.split('_')[1] # Извлекаем department (SALES/PROGRAMMERS)

    # Сохраняем department и устанавливаем состояние
    user_states[user_id] = STATE_WAITING_FOR_DESCRIPTION # Устанавливаем состояние
    user_escalation_data[user_id] = {'department': department} # Сохраняем department

    bot.send_message(
        chat_id=call.message.chat.id,
        text=f"Напишите, пожалуйста, подробное описание вашей проблемы. Специалист из отдела '{department}' свяжется с вами."
    )
    # Удаляем inline-кнопку из предыдущего сообщения, чтобы не было путаницы
    bot.edit_message_reply_markup(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        reply_markup=None # Убираем кнопки
    )
    bot.answer_callback_query(call.id, text="Режим создания заявки активирован.")

@bot.message_handler(func=lambda message: user_states.get(message.from_user.id) == STATE_WAITING_FOR_DESCRIPTION)
def handle_ticket_description(message):
    user_id = message.from_user.id
    description = message.text

    if user_id in user_escalation_data:
        department = user_escalation_data[user_id]['department']
        print(f"DEBUG BOT: Вызываем create_ticket для user_id={user_id}, department='{department}', description='{description}'")
        ticket_id = db.create_ticket(user_id, department, description)
        print(f"DEBUG BOT: manager.create_ticket вернул: {ticket_id}")
        if ticket_id:
            #Отправляем подтверждение
            bot.send_message(
                chat_id=message.chat.id,
                text=f"✅ Ваша заявка №{ticket_id} успешно создана и направлена в отдел '{department}'. Ожидайте ответа специалиста."
            )
        else:

            bot.send_message(
                chat_id=message.chat.id,
                text="❌ Произошла ошибка при создании заявки. Пожалуйста, попробуйте снова через /start."
            )

        # Сбрасываем состояние
        del user_states[user_id]
        del user_escalation_data[user_id]
    else:
        print(f"DEBUG BOT: create_ticket вернул None (или 0). Отправляем сообщение об ошибке пользователю.")
        bot.send_message(
            chat_id=message.chat.id,
            text="Произошла ошибка в процессе эскалации. Пожалуйста, попробуйте снова через /start."
        )
        # Также сбрасываем состояние, чтобы не застрять
        if user_id in user_states:
            del user_states[user_id]




if __name__ == '__main__':
    print("Бот запускается...") 
    db.create_tables() 
    bot.infinity_polling() 