import discord
from discord.ext import commands

from database import Database
from models import GameInfo


class Game(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    group = discord.SlashCommandGroup("game", "Game commands")



def setup(bot: commands.Bot):
    bot.add_cog(Game(bot))
