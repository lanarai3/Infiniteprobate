from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import hashlib
import subprocess
def get_git_hash():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip()
    except:
        return "No Git hash found"

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = "8781913386:AAHqY8CX-7LV5jHMg13JFFRwuw3R3bxq2gs"

user_states = {}
heirs_data = {}

# -----------------------------
# START COMMAND
# -----------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_states[update.effective_user.id] = {"step": "decedent_name"}
    await update.message.reply_text(
        "🏛️ Probate Workflow Started.\n"
        "Question 1: What is the full legal name of the decedent?"
    )

# -----------------------------
# INTAKE ENGINE
# -----------------------------
async def intake(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text

    if user_id not in user_states:
        return

    state = user_states[user_id]

    if state["step"] == "decedent_name":
        state["decedent_name"] = text
        state["step"] = "relationship"
        await update.message.reply_text(
            f"Recorded decedent: {text}\n"
            "Question 2: What is your relationship to the deceased?"
        )

    elif state["step"] == "relationship":
        state["relationship"] = text
        state["step"] = "will_status"
        await update.message.reply_text(
            "Recorded.\n"
            "Question 3: Does the decedent have a will? (yes/no)"
        )

    elif state["step"] == "will_status":
        state["will_status"] = text
        state["step"] = "property_details"
        await update.message.reply_text(
            "Recorded.\n"
            "Question 4: Describe the main property involved."
        )

    elif state["step"] == "property_details":
        state["property_details"] = text
        state["step"] = "done"
        await update.message.reply_text(
            "✅ Intake Complete.\n"
            f"- Decedent: {state['decedent_name']}\n"
            f"- Relationship: {state['relationship']}\n"
            f"- Will: {state['will_status']}\n"
            f"- Property: {state['property_details']}\n\n"
            "You can now use /forms /heirs /timeline /find /lookup"
        )

# -----------------------------
# FORMS
# -----------------------------
async def forms(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📂 Get Your Forms\n"
        "Send your county and state.\n"
        "Example: /county Cook, IL"
    )

async def county(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = " ".join(context.args)
    await update.message.reply_text(
        f"📄 Forms for {text} will be prepared."
    )

# -----------------------------
# HEIRS
# -----------------------------
async def heirs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👥 Heir Management\n"
        "Use:\n"
        "/heir_add NAME\n"
        "/heir_remove NAME\n"
        "/heir_list"
    )

async def heir_add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = " ".join(context.args)
    heirs_data.setdefault(update.effective_user.id, [])
    heirs_data[update.effective_user.id].append(name)
    await update.message.reply_text(f"Added heir: {name}")

async def heir_remove(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = " ".join(context.args)
    heirs = heirs_data.get(update.effective_user.id, [])
    if name in heirs:
        heirs.remove(name)
        await update.message.reply_text(f"Removed heir: {name}")
    else:
        await update.message.reply_text("Heir not found.")

async def heir_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    heirs = heirs_data.get(update.effective_user.id, [])
    if not heirs:
        await update.message.reply_text("No heirs yet.")
    else:
        await update.message.reply_text("\n".join(heirs))

# -----------------------------
# TIMELINE
# -----------------------------
async def timeline(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📅 Probate Timeline\n"
        "1. Petition\n"
        "2. Notice\n"
        "3. Inventory\n"
        "4. Debts\n"
        "5. Distribution"
    )

async def hash(update: Update, context: ContextTypes.DEFAULT_TYPE):
    with open("telegram_bot.py", "rb") as f:
        file_hash = hashlib.sha256(f.read()).hexdigest()

    git_hash = get_git_hash()

    await update.message.reply_text(
        f"🔐 Bot File Hash (SHA‑256):\n{file_hash}\n\n"
        f"📌 Git Commit Hash:\n{git_hash}"
    )





# -----------------------------
# MAIN APP
# -----------------------------
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("hash", hash))
app.add_handler(CommandHandler("forms", forms))
app.add_handler(CommandHandler("county", county))
app.add_handler(CommandHandler("heirs", heirs))
app.add_handler(CommandHandler("heir_add", heir_add))
app.add_handler(CommandHandler("heir_remove", heir_remove))
app.add_handler(CommandHandler("heir_list", heir_list))
app.add_handler(CommandHandler("timeline", timeline))

app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, intake))

app.run_polling()
