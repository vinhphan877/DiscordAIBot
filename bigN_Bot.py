import os
import discord
import asyncio
from discord.ext import commands
from groq import Groq

# =============================
# ENV
# =============================
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not DISCORD_TOKEN:
    raise ValueError("Missing DISCORD_TOKEN in environment variables")

if not GROQ_API_KEY:
    raise ValueError("Missing GROQ_API_KEY in environment variables")

# =============================
# Discord Setup
# =============================
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# =============================
# Groq Client
# =============================
groq_client = Groq(api_key=GROQ_API_KEY)


# =============================
# AI Function
# =============================
async def ask_groq(prompt: str) -> str:
    try:
        loop = asyncio.get_event_loop()

        response = await loop.run_in_executor(
            None,
            lambda: groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful and intelligent AI assistant."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=1024
            )
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"⚠ Groq Error: {e}"


# =============================
# Events
# =============================
@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")


# =============================
# Commands
# =============================
@bot.command(name="ai")
async def ai(ctx, *, prompt: str):
    loading_msg = await ctx.send("🤖 Đang suy nghĩ...")

    reply = await ask_groq(prompt)

    # Discord giới hạn 2000 ký tự
    if len(reply) <= 2000:
        await loading_msg.edit(content=reply)
    else:
        chunks = [reply[i:i+2000] for i in range(0, len(reply), 2000)]
        await loading_msg.delete()
        for chunk in chunks:
            await ctx.send(chunk)


@bot.command(name="ping")
async def ping(ctx):
    await ctx.send("🏓 Pong!")


# =============================
# Run Bot
# =============================
bot.run(DISCORD_TOKEN)