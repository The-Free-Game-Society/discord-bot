import discord
from discord.ext import commands

from database import Database


class GameInfo:
    def __init__(self, name: str, idx: int, owners: list[str]):
        self.name = name
        self.idx = idx
        self.owners = owners

    def is_user_owner(self, user_name: str) -> bool:
        return user_name in self.owners


class Game(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    group = discord.SlashCommandGroup("game", "Game commands")

    async def get_game_info(
        self, ctx: commands.Context, idx: int, assert_owner: bool = False
    ) -> GameInfo | None:
        game_info = Database.get_game_info(idx)

        if not game_info:
            await ctx.send("Game not found.")
            return

        if assert_owner and not game_info.is_user_owner(ctx.author.name):
            await ctx.send("You aren't an owner of this game.")
            return

        return game_info


def setup(bot: commands.Bot):
    bot.add_cog(Game(bot))
