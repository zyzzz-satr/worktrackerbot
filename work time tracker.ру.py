import logging
from datetime import datetime
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Включаем логирование
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Словарь для хранения данных пользователей: {user_id: {...}}
user_data = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я помогу отслеживать твоё рабочее время.\n"
        "Используй:\n"
        "/start_work — начать рабочий день\n"
        "/break_start — начать перерыв\n"
        "/break_end — закончить перерыв\n"
        "/end_work — завершить рабочий день и получить отчёт"
    )


async def start_work(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    now = datetime.now()

    if user_id in user_data and 'work_start' in user_data[user_id]:
        await update.message.reply_text("Ты уже начал рабочий день!")
        return

    user_data[user_id] = {
        'work_start': now,
        'work_end': None,
        'breaks': [],
        'current_break_start': None
    }
    await update.message.reply_text(f"✅ Рабочий день начался в {now.strftime('%H:%M:%S')}")


async def break_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in user_data or user_data[user_id]['work_start'] is None:
        await update.message.reply_text("Сначала начни рабочий день командой /start_work")
        return

    if user_data[user_id]['current_break_start'] is not None:
        await update.message.reply_text("Ты уже в перерыве!")
        return

    now = datetime.now()
    user_data[user_id]['current_break_start'] = now
    await update.message.reply_text(f"⏸ Перерыв начался в {now.strftime('%H:%M:%S')}")


async def break_end(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in user_data or user_data[user_id]['work_start'] is None:
        await update.message.reply_text("Сначала начни рабочий день командой /start_work")
        return

    if user_data[user_id]['current_break_start'] is None:
        await update.message.reply_text("Ты не в перерыве!")
        return

    now = datetime.now()
    break_start_time = user_data[user_id]['current_break_start']
    user_data[user_id]['breaks'].append((break_start_time, now))
    user_data[user_id]['current_break_start'] = None
    await update.message.reply_text(f"▶️ Перерыв закончился в {now.strftime('%H:%M:%S')}")


async def end_work(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in user_data or user_data[user_id]['work_start'] is None:
        await update.message.reply_text("Сначала начни рабочий день командой /start_work")
        return

    if user_data[user_id]['current_break_start'] is not None:
        await update.message.reply_text("Ты всё ещё в перерыве! Сначала заверши его командой /break_end")
        return

    now = datetime.now()
    work_start = user_data[user_id]['work_start']
    breaks = user_data[user_id]['breaks']

    total_work_seconds = (now - work_start).total_seconds()
    total_break_seconds = sum((end - start).total_seconds() for start, end in breaks)
    net_work_seconds = total_work_seconds - total_break_seconds

    def format_time(seconds):
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        return f"{h}ч {m}м"

    report = (
        f"📊 Отчёт за рабочий день:\n"
        f"Начало: {work_start.strftime('%H:%M:%S')}\n"
        f"Конец: {now.strftime('%H:%M:%S')}\n"
        f"Общее время: {format_time(total_work_seconds)}\n"
        f"Перерывы: {format_time(total_break_seconds)}\n"
        f"Чистое рабочее время: {format_time(net_work_seconds)}"
    )

    await update.message.reply_text(report)
    del user_data[user_id]


def main():
    # Вставь сюда токен своего бота от @BotFather
    BOT_TOKEN = "8592518654:AAGVK6_VW6aZ2MrpbhG3I24JFo4raiVzTNI"

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("start_work", start_work))
    app.add_handler(CommandHandler("break_start", break_start))
    app.add_handler(CommandHandler("break_end", break_end))
    app.add_handler(CommandHandler("end_work", end_work))

    print("Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()