import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from google import genai

# Enable logging so you can see errors in the console
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# 🔑 REPLACE THESE WITH YOUR ACTUAL KEYS
TELEGRAM_BOT_TOKEN = "8718651414:AAE7uUREdblw10dTD7Uc2sEPdTYp4uXKokY"
GEMINI_API_KEY = "AQ.Ab8RN6IvIavWr2X-JK3b4cG6gYEtCXb62VZZH2nTR8u7Sor9Fw"

# Initialize the Gemini Client
# We use gemini-2.5-flash as it is fast and ideal for chat applications
ai_client = genai.Client(api_key=GEMINI_API_KEY)
MODEL_ID = 'gemini-2.5-flash'

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a greeting message when the command /start is issued."""
    user = update.effective_user
    await update.message.reply_markdown_v2(
        fr'Hi {user.mention_markdown_v2()}\! I am your Gemini\-powered assistant\. Ask me anything\!'
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Forwards the user's text message to Gemini and returns the response."""
    user_text = update.message.text
    
    # Send a "typing..." action so the user knows the bot is working
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    try:
        # Generate content from Gemini
        response = ai_client.models.generate_content(
            model=MODEL_ID,
            contents=user_text,
        )
        
        # Reply to the user with Gemini's response
        await update.message.reply_text(response.text)
        
    except Exception as e:
        logger.error(f"Error calling Gemini API: {e}")
        await update.message.reply_text("Sorry, I encountered an error processing your request.")

def main() -> None:
    """Start the bot."""
    # Create the Application and pass it your bot's token.
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Register command and message handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Run the bot until the user presses Ctrl-C
    print("Bot is starting... Press Ctrl+C to stop.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
