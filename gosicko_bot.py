import discord
from discord.ext import commands
from discord import app_commands
import sqlite3
import os

TOKEN = os.getenv("TOKEN")

intents = discord.Intents.default()
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# База данных
conn = sqlite3.connect("gosicko.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    money INTEGER DEFAULT 0,
    reports INTEGER DEFAULT 0,
    rank TEXT DEFAULT 'Новичок'
)
""")
conn.commit()


def get_user(user_id):
    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()
    if not user:
        cursor.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))
        conn.commit()
        return (user_id, 0, 0, "Новичок")
    return user


class Gosicko(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="report", description="Сдать отчет о заработке")
    async def report(self, interaction: discord.Interaction, amount: int):
        user = get_user(interaction.user.id)

        new_money = user[1] + amount
        new_reports = user[2] + 1

        cursor.execute(
            "UPDATE users SET money = ?, reports = ? WHERE user_id = ?",
            (new_money, new_reports, interaction.user.id)
        )
        conn.commit()

        embed = discord.Embed(
            title="📊 Отчет принят",
            description=f"{interaction.user.mention} сдал отчет",
            color=0x111111
        )
        embed.add_field(name="💰 Заработано", value=f"{amount}$")
        embed.add_field(name="📈 Всего заработано", value=f"{new_money}$")
        embed.add_field(name="📑 Всего отчетов", value=new_reports)

        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="profile", description="Ваш профиль")
    async def profile(self, interaction: discord.Interaction):
        user = get_user(interaction.user.id)

        embed = discord.Embed(
            title=f"👤 Профиль {interaction.user.name}",
            color=0x000000
        )
        embed.add_field(name="🎖️ Ранг", value=user[3])
        embed.add_field(name="💰 Всего заработано", value=f"{user[1]}$")
        embed.add_field(name="📊 Отчетов", value=user[2])

        await interaction.response.send_message(embed=embed)


@bot.event
async def on_ready():
    await bot.change_presence(activity=discord.Game(name="/promo Gosicko"))
    await bot.tree.sync()
    print(f"Бот запущен как {bot.user}")


async def main():
    async with bot:
        await bot.add_cog(Gosicko(bot))
        await bot.start(TOKEN)


import asyncio
asyncio.run(main())