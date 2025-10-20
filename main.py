import os
import time
import logging
from telebot import TeleBot, types
from openai import OpenAI

# ----------------------------------------------------
# 1. CẤU HÌNH VÀ KHỞI TẠO
# ----------------------------------------------------

# Lấy Keys từ Biến môi trường
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

if not TELEGRAM_TOKEN or not OPENAI_API_KEY:
    print("❌ LỖI KHỞI TẠO: Vui lòng thêm TELEGRAM_TOKEN và OPENAI_API_KEY vào Secrets hoặc biến môi trường.")
    exit()

# Khởi tạo Bot và Client OpenAI
bot = TeleBot(TELEGRAM_TOKEN)
client = OpenAI(api_key=OPENAI_API_KEY)

# Model AI và Prompt hệ thống
AI_MODEL = "gpt-4o-mini"  # Mạnh hơn, rẻ hơn 3.5-turbo
SYSTEM_PROMPT = (
    "Bạn là một trợ lý AI thông minh, thân thiện, nói tiếng Việt tự nhiên. "
    "Hãy trả lời ngắn gọn, rõ ràng, tập trung vào trọng tâm."
)

# Cấu hình log
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(message)s"
)

print("✅ Bot AI đã sẵn sàng! Đang chờ lệnh từ Telegram...")


# ----------------------------------------------------
# 2. HÀM GỌI API OPENAI
# ----------------------------------------------------

def get_ai_response(user_prompt: str) -> str:
    """Gửi câu hỏi đến GPT và trả về phản hồi."""
    try:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]

        response = client.chat.completions.create(
            model=AI_MODEL,
            messages=messages,
            max_tokens=1000,
            temperature=0.7,
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        logging.error(f"LỖI API OPENAI: {e}")
        return "Xin lỗi, tôi gặp sự cố khi xử lý yêu cầu của bạn. Vui lòng thử lại sau."


# ----------------------------------------------------
# 3. XỬ LÝ LỆNH VÀ TIN NHẮN TELEGRAM
# ----------------------------------------------------

# Lệnh /start hoặc /help
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    user_name = message.from_user.first_name or "bạn"

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn_ask = types.KeyboardButton("💬 Hỏi AI bất kỳ điều gì")
    markup.add(btn_ask)

    welcome_text = (
        f"Chào mừng {user_name}! 👋\n\n"
        "Tôi là bot AI được tích hợp GPT. Hãy gửi câu hỏi của bạn — "
        "tôi sẽ cố gắng trả lời thật chính xác và ngắn gọn nhé."
    )

    bot.send_message(message.chat.id, welcome_text, reply_markup=markup)


# Xử lý tin nhắn văn bản
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    # Bỏ qua lệnh
    if message.text.startswith('/'):
        return

    user_message = message.text.strip()

    try:
        # Hiển thị trạng thái "đang nhập"
        bot.send_chat_action(message.chat.id, 'typing')

        # Gọi AI
        ai_reply = get_ai_response(user_message)

        # Gửi lại kết quả
        bot.reply_to(message, ai_reply)

    except Exception as e:
        logging.error(f"LỖI HANDLER: {e}")
        bot.reply_to(message, "⚠️ Đã xảy ra lỗi khi xử lý tin nhắn của bạn.")
        time.sleep(1)


# ----------------------------------------------------
# 4. KHỞI CHẠY BOT
# ----------------------------------------------------

if __name__ == "__main__":
    print("🚀 Bắt đầu chế độ Polling của Bot AI. Bot đang lắng nghe tin nhắn...")
    while True:
        try:
            bot.polling(non_stop=True, interval=0)
        except Exception as e:
            logging.error(f"❌ Bot bị lỗi: {e}")
            time.sleep(5)  # Đợi 5 giây rồi khởi động lại