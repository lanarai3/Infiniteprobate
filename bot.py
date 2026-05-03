import hashlib
import subprocess

def get_git_hash():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip()
    except:
        return "No Git hash found"

import discord
from discord.ext import commands, tasks
from discord import Embed

# -----------------------------
# CONFIG
# -----------------------------
import os
TOKEN = os.getenv("DISCORD_TOKEN")
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.messages = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Intake + Heir storage
user_states = {}
heirs_data = {}

# -----------------------------
# BACKGROUND CHECKER
# -----------------------------
@tasks.loop(seconds=60)
async def probate_checker():
    print("Checking records...")


@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")
    probate_checker.start()

# -----------------------------
# 1. START PROBATE PROCESS
# -----------------------------
@bot.command(name="start")
async def start_probate(ctx):
    user_states[ctx.author.id] = {"step": "decedent_name"}
    await ctx.reply(
        "🏛️ **Probate Workflow Started.**\n"
        "Question 1: What is the full legal name of the decedent?"
    )

# -----------------------------
# 2. INTAKE ENGINE (Answer Questions)
# -----------------------------
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    user_id = message.author.id

    if user_id in user_states:
        state = user_states[user_id]

        # Step 1 — Decedent Name
        if state["step"] == "decedent_name":
            state["decedent_name"] = message.content
            state["step"] = "relationship"
            await message.reply(
                f"Recorded decedent: **{state['decedent_name']}**.\n"
                "Question 2: What is your relationship to the deceased?"
            )
            return

        # Step 2 — Relationship
        elif state["step"] == "relationship":
            state["relationship"] = message.content
            state["step"] = "will_status"
            await message.reply(
                "Recorded relationship.\n"
                "Question 3: Does the decedent have a will? (yes/no)"
            )
            return

        # Step 3 — Will Status
        elif state["step"] == "will_status":
            state["will_status"] = message.content.lower()
            state["step"] = "property_details"
            await message.reply(
                "Recorded will status.\n"
                "Question 4: Briefly describe the main property or properties involved."
            )
            return

        # Step 4 — Property Details
        elif state["step"] == "property_details":
            state["property_details"] = message.content
            state["step"] = "done"
            await message.reply(
                "✅ **Intake Complete.**\n"
                "Here’s what I recorded:\n"
                f"- Decedent: **{state['decedent_name']}**\n"
                f"- Relationship: **{state['relationship']}**\n"
                f"- Will: **{state['will_status']}**\n"
                f"- Property: **{state['property_details']}**\n\n"
                "You can now use commands like:\n"
                "`!forms`, `!heirs`, `!file`, `!timeline`, `!find`, `!lookup`"
            )
            return

    await bot.process_commands(message)

# -----------------------------
# 3. GET YOUR FORMS
# -----------------------------
@bot.command(name="forms")
async def get_forms(ctx):
    await ctx.reply(
        "📂 **Get Your Forms**\n"
        "I retrieve legal forms from your county clerk at no charge.\n"
        "Please provide your County and State (e.g., `!county Cook, IL`)."
    )

@bot.command(name="county")
async def set_county(ctx, *, county_and_state: str):
    await ctx.reply(
        f"📄 Forms for **{county_and_state}** will be prepared.\n"
        "In a full version, I would fetch and organize the PDFs for auto‑fill."
    )

# -----------------------------
# 4. MANAGE HEIRS
# -----------------------------
@bot.command(name="heirs")
async def heirs_menu(ctx):
    await ctx.reply(
        "👥 **Heir Management Module**\n"
        "Use:\n"
        "- `!heir_add [Name]`\n"
        "- `!heir_remove [Name]`\n"
        "- `!heir_list`"
    )

@bot.command(name="heir_add")
async def heir_add(ctx, *, name: str):
    heirs_data.setdefault(ctx.author.id, [])
    heirs_data[ctx.author.id].append(name)
    await ctx.reply(f"✅ Added heir: **{name}**")

@bot.command(name="heir_remove")
async def heir_remove(ctx, *, name: str):
    heirs = heirs_data.get(ctx.author.id, [])
    if name in heirs:
        heirs.remove(name)
        await ctx.reply(f"🗑️ Removed heir: **{name}**")
    else:
        await ctx.reply(f"⚠️ Heir **{name}** not found.")

@bot.command(name="heir_list")
async def heir_list(ctx):
    heirs = heirs_data.get(ctx.author.id, [])
    if not heirs:
        await ctx.reply("No heirs recorded yet. Use `!heir_add [Name]`.")
    else:
        formatted = "\n".join(f"- {h}" for h in heirs)
        await ctx.reply(f"👥 **Your Heirs:**\n{formatted}")

# -----------------------------
# 5. PUBLISH & ESCROW
# -----------------------------
@bot.command(name="publish")
async def publish_notice(ctx):
    await ctx.reply(
        "📰 **Publication & Escrow**\n"
        "I can prepare the 'Notice of Petition to Administer Estate' and outline "
        "steps to publish in a local newspaper."
    )

# -----------------------------
# 6. FILE WITH COURT
# -----------------------------
@bot.command(name="file")
async def file_with_court(ctx):
    await ctx.reply(
        "📝 **Filing Packet Preparation**\n"
        "I can prepare your filing packet and checklist.\n"
        "⚠️ You must submit filings personally or through an attorney."
    )

# -----------------------------
# 7. HOUSE OCCUPANCY
# -----------------------------
@bot.command(name="occupancy")
async def house_occupancy(ctx):
    await ctx.reply(
        "🏠 **House Occupancy & Access**\n"
        "Who currently has keys to the decedent’s primary residence?"
    )

# -----------------------------
# 8. TRACK CASE STATUS
# -----------------------------
@bot.command(name="status")
async def case_status(ctx):
    await ctx.reply(
        "📈 **Case Status**\n"
        "Progress: ~15% Complete.\n"
        "Next Step: File the initial petition and publish notice."
    )

# -----------------------------
# 9. COURT FILING
# -----------------------------
@bot.command(name="court")
async def court_filing(ctx):
    await ctx.reply(
        "🏛️ **Court Filing Module**\n"
        "I can help you generate forms, build a filing checklist, and track submissions."
    )

# -----------------------------
# 10. FIND PROPERTIES
# -----------------------------
@bot.command(name="find")
async def find_properties(ctx, *, query: str = None):
    if not query:
        await ctx.reply(
            "🔍 **Property Search**\n"
            "Provide an address or parcel ID.\n"
            "Example: `!find 123 Main St, Riverside, CA`"
        )
        return

    await ctx.reply(
        f"🔎 Searching for properties related to: **{query}**\n"
        "In a full version, I would query public records."
    )

# -----------------------------
# 11. DECEASED PROPERTIES
# -----------------------------
@bot.command(name="deceased_properties")
async def deceased_properties(ctx):
    await ctx.reply(
        "🏚️ **Deceased Properties Lookup**\n"
        "In a full system, this would list properties tied to deceased owners."
    )

# -----------------------------
# 12. VIEW TIMELINE
# -----------------------------
@bot.command(name="timeline")
async def view_timeline(ctx):
    embed = Embed(
        title="📅 Probate Timeline",
        description=(
            "1️⃣ Petition Filed\n"
            "2️⃣ Notice & Publication\n"
            "3️⃣ Inventory & Appraisal\n"
            "4️⃣ Debts & Creditors\n"
            "5️⃣ Distribution & Closing"
        ),
        color=0x00AE86
    )
    await ctx.send(embed=embed)

# -----------------------------
# 13. ADDRESS PROBATE LOOKUP
# -----------------------------
@bot.command(name="lookup")
async def address_probate_lookup(ctx, *, address: str = None):
    if not address:
        await ctx.reply(
            "📬 **Address Probate Lookup**\n"
            "Provide an address.\n"
            "Example: `!lookup 123 Main St, Riverside, CA`"
        )
        return

    await ctx.reply(
        f"🔎 Looking up probate activity for: **{address}**\n"
        "In a full version, I would query probate court records."
    )
@bot.command(name="hash")
async def hash_file(ctx):
    with open("bot.py", "rb") as f:
        file_hash = hashlib.sha256(f.read()).hexdigest()

    git_hash = get_git_hash()

    await ctx.reply(
        f"🔐 **Bot File Hash (SHA‑256):**\n`{file_hash}`\n\n"
        f"📌 **Git Commit Hash:**\n`{git_hash}`"
    )

# -----------------------------
# RUN BOT
# -----------------------------
bot.run(TOKEN)
