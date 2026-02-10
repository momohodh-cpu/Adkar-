import asyncio
import random
from datetime import time
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, JobQueue

# توكن البوت الخاص بك
TOKEN = '8368370319:AAGwFlirQnnFFwtiJrEq7rEflLOQeHCICzM'

# قناتك - استبدل بـ ID الحقيقي (من @userinfobot)
CHANNEL_USERNAME = '@deen2talk'
CHANNEL_ID = -1001234567890  # مثال: استبدل بـ ID مثل -100xxxxxxxxxx

# حقوق المطور
DEVELOPER_NAME = 'jaaaxck'
INSTAGRAM = 'tpjxe'

# قوائم الأذكار الموسعة (من "حصن المسلم")
MORNING_ADHKAR = [
    "سبحان الله وبحمده، سبحان الله العظيم. (33 مرة)",
    "لا إله إلا الله وحده لا شريك له، له الملك وله الحمد وهو على كل شيء قدير. (100 مرة)",
    "اللهم إني أسألك العلم النافع، والرزق الطيب، والعمل المقبول. (3 مرات)",
    "اللهم إني أعوذ بك من علم لا ينفع، وقلب لا يخشع، ونفس لا تشبع، ودعوة لا يستجاب لها. (3 مرات)",
    "اللهم إني أسألك حسن الخاتمة. (مرة واحدة)",
]

EVENING_ADHKAR = [
    "أعوذ بكلمات الله التامات من شر ما خلق. (3 مرات)",
    "اللهم إني أسألك العفو والعافية في الدنيا والآخرة. (3 مرات)",
    "اللهم إني أعوذ بك من الكسل والهرم. (3 مرات)",
    "اللهم إني أعوذ بك من الفقر والقلة. (3 مرات)",
    "اللهم إني أسألك الجنة وأعوذ بك من النار. (مرة واحدة)",
]

# أسئلة دينية محسنة (أقوى وأكثر)
RELIGIOUS_QUESTIONS = [
    {
        "question": "ما هو عدد ركعات صلاة الفجر؟",
        "options": ["A: 2 ركعات", "B: 3 ركعات", "C: 4 ركعات", "D: 5 ركعات"],
        "correct": "A"
    },
    {
        "question": "ما هو اسم السورة التي تبدأ بـ 'الم'؟",
        "options": ["A: سورة البقرة", "B: سورة الفاتحة", "C: سورة آل عمران", "D: سورة النساء"],
        "correct": "A"
    },
    {
        "question": "كم عدد أركان الإسلام؟",
        "options": ["A: 4", "B: 5", "C: 6", "D: 7"],
        "correct": "B"
    },
    {
        "question": "ما هو عدد أركان الإيمان؟",
        "options": ["A: 5", "B: 6", "C: 7", "D: 8"],
        "correct": "B"
    },
    {
        "question": "ما هو أول سورة نزلت في القرآن؟",
        "options": ["A: سورة الفاتحة", "B: سورة العلق", "C: سورة البقرة", "D: سورة الإخلاص"],
        "correct": "B"
    },
]

# قاموس للمستخدمين المشتركين في الأذكار التلقائية
subscribed_users = set()

async def check_subscription(user_id: int, context: ContextTypes.DEFAULT_TYPE) -> bool:
    try:
        member = await context.bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        return member.status in ['member', 'administrator', 'creator']
    except Exception as e:
        print(f"خطأ في التحقق من الاشتراك لـ {user_id}: {e}")
        return False

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    keyboard = [
        [InlineKeyboardButton("اشترك في القناة", url="https://t.me/deen2talk")],
        [InlineKeyboardButton("تحقق من الاشتراك", callback_data="check_sub")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_text = f"""
🕌 مرحبًا بك يا {user.mention_html()} في بوت الأذكار الإسلامية! 🌙

🤲 هذا البوت مصمم ليذكرك بأذكار الله تعالى يوميًا، ويرسل أسئلة دينية قوية لتعزيز إيمانك وتقوى قلبك. 📿

حقوق المطور: {DEVELOPER_NAME}  
حسابي على إنستغرام: @{INSTAGRAM}  

للبدء، اشترك في قناتنا الروحانية: {CHANNEL_USERNAME} 🕋  
اضغط على "تحقق من الاشتراك" بعد الاشتراك، واستمتع ببركة الأذكار! ✨
"""
    await update.message.reply_html(welcome_text, reply_markup=reply_markup)

async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    if not await check_subscription(user_id, context):
        await query.edit_message_text("🛑 يجب أن تشترك في القناة أولاً: https://t.me/deen2talk")
        return
    
    data = query.data
    if data == "check_sub":
        keyboard = [
            [InlineKeyboardButton("أذكار الصباح", callback_data="morning_adhkar")],
            [InlineKeyboardButton("أذكار المساء", callback_data="evening_adhkar")],
            [InlineKeyboardButton("سؤال ديني", callback_data="religious_question")],
            [InlineKeyboardButton("اشترك في الأذكار التلقائية", callback_data="subscribe_adhkar")],
            [InlineKeyboardButton("اختبار الأذكار الآن", callback_data="test_adhkar")],
            [InlineKeyboardButton("العودة إلى البداية", callback_data="back_to_start")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text("✅ ممتاز! أنت مشترك. اختر ما تريد: 🕌", reply_markup=reply_markup)
    elif data == "morning_adhkar":
        adhkar = random.choice(MORNING_ADHKAR)
        await query.edit_message_text(f"🌅 ذكر الصباح: {adhkar}")
    elif data == "evening_adhkar":
        adhkar = random.choice(EVENING_ADHKAR)
        await query.edit_message_text(f"🌙 ذكر المساء: {adhkar}")
    elif data == "subscribe_adhkar":
        if user_id in subscribed_users:
            subscribed_users.remove(user_id)
            await query.edit_message_text("❌ تم إلغاء اشتراكك في الأذكار التلقائية. 📿")
        else:
            subscribed_users.add(user_id)
            await query.edit_message_text("✅ تم اشتراكك في الأذكار التلقائية! ستتلقى أذكار الصباح والمساء يوميًا. 🕋")
    elif data == "test_adhkar":
        # اختبار فوري للأذكار (للاختبار فقط)
        adhkar_morning = random.choice(MORNING_ADHKAR)
        adhkar_evening = random.choice(EVENING_ADHKAR)
        await query.edit_message_text(f"🌅 اختبار ذكر الصباح: {adhkar_morning}\n🌙 اختبار ذكر المساء: {adhkar_evening}")
    elif data.startswith("answer_"):
        _, q_index, answer = data.split("_")
        q_index = int(q_index)
        question = RELIGIOUS_QUESTIONS[q_index]
        if answer == question["correct"]:
            await query.edit_message_text("🎉 إجابة صحيحة! بارك الله فيك. 🤲")
        else:
            await query.edit_message_text(f"❌ خطأ! الإجابة الصحيحة هي: {question['correct']}. استمر في التعلم! 📖")
    elif data == "religious_question":
        q_index = random.randint(0, len(RELIGIOUS_QUESTIONS) - 1)
        question = RELIGIOUS_QUESTIONS[q_index]
        keyboard = [
            [InlineKeyboardButton(option, callback_data=f"answer_{q_index}_{option[0]}")] for option in question["options"]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(f"🧠 سؤال ديني: {question['question']}", reply_markup=reply_markup)
    elif data == "back_to_start":
        await start(update, context)

# وظائف الجدولة التلقائية
async def send_morning_adhkar(context: ContextTypes.DEFAULT_TYPE) -> None:
    adhkar = random.choice(MORNING_ADHKAR)
    try:
        await context.bot.send_message(chat_id=CHANNEL_ID, text=f"🌅 أذكار الصباح اليوم: {adhkar}")
    except Exception as e:
        print(f"خطأ في إرسال إلى القناة: {e}")
    for user_id in list(subscribed_users):
        try:
            await context.bot.send_message(chat_id=user_id, text=f"🌅 ذكر الصباح اليوم: {adhkar}")
        except Exception as e:
            print(f"خطأ في إرسال إلى {user_id}: {e}")
            subscribed_users.discard(user_id)

async def send_evening_adhkar(context: ContextTypes.DEFAULT_TYPE) -> None:
    adhkar = random.choice(EVENING_ADHKAR)
    try:
        await context.bot.send_message(chat_id=CHANNEL_ID, text=f"🌙 أذكار المساء اليوم: {adhkar}")
    except Exception as e:
        print(f"خطأ في إرسال إلى القناة: {e}")
    for user_id in list(subscribed_users):
        try:
            await context.bot.send_message(chat_id=user_id, text=f"🌙 ذكر المساء اليوم: {adhkar}")
        except Exception as e:
            print(f"خطأ في إرسال إلى {user_id}: {e}")
            subscribed_users.discard(user_id)

async def post_daily_adhkar(context: ContextTypes.DEFAULT_TYPE) -> None:
    adhkar = random.choice(MORNING_ADHKAR + EVENING_ADHKAR)
    try:
        await context.bot.send_message(chat_id=CHANNEL_ID, text=f"📿 ذكر يومي: {adhkar}")
    except Exception as e:
        print(f"خطأ في النشر اليومي: {e}")

def main() -> None:
    # فحص CHANNEL_ID
    if CHANNEL_ID == -1001234567890:
        print("تحذير: استبدل CHANNEL_ID بقيمة حقيقية من @userinfobot!")
    
    application = Application.builder().token(TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(handle_buttons))
    
    job_queue = application.job_queue
    job_queue.run_daily(send_morning_adhkar, time=time(hour=6, minute=0))
    job_queue.run_daily(send_evening_adhkar, time=time(hour=18, minute=0))
    job_queue.run_daily(post_daily_adhkar, time=time(hour=12, minute=0))
    
    application.run_polling()

if __name__ == '__main__':
    main()