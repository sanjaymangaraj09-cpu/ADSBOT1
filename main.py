import os
import threading
import telebot
from flask import Flask
from openai import OpenAI

# 1. Fetch Environment Variables
# You will set these in the Render.com dashboard
BOT_TOKEN = os.getenv("BOT_TOKEN")
HF_TOKEN = os.getenv("HF_TOKEN")

if not BOT_TOKEN or not HF_TOKEN:
    raise ValueError("Missing tokens! Please add BOT_TOKEN and HF_TOKEN to your environment variables.")

# 2. Initialize Telegram Bot and OpenAI Client
bot = telebot.TeleBot(BOT_TOKEN)

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN,
)

# 3. Initialize Flask App (Required by Render to keep the service alive)
app = Flask(__name__)

@app.route('/')
def home():
    return "Telegram Bot is running!"

# 4. Handle Incoming Telegram Messages
@bot.message_handler(func=lambda message: True)
def chat_with_bot(message):
    try:
        # Show a "typing..." status in Telegram while the bot thinks
        bot.send_chat_action(message.chat.id, 'typing')
        
        # Send the user's message to Hugging Face
        chat_completion = client.chat.completions.create(
            model="deepseek-ai/DeepSeek-R1:novita",
            messages=[
                {
                    "role": "user",
                    "content": message.text,
                },
            ],
        )
        
        # Extract the text response
        reply_text = chat_completion.choices[0].message.content
        
        # Send the response back to Telegram
        bot.reply_to(message, reply_text)
        
    except Exception as e:
        bot.reply_to(message, f"Sorry, I encountered an error: {str(e)}")

# 5. Run Polling and Flask App concurrently
def run_bot():
    print("Starting Telegram Bot...")
    bot.infinity_polling()

if __name__ == "__main__":
    # Start the Telegram bot in a separate background thread
    bot_thread = threading.Thread(target=run_bot)
    bot_thread.start()
    
    # Start the Flask web server on the main thread
    # Render automatically assigns a port via the PORT environment variable
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting Flask server on port {port}...")
    app.run(host="0.0.0.0", port=port)
