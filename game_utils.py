from discord.ext import commands

from database import Database
from models import GameInfo


async def get_game_info(
    ctx: commands.Context, idx: int, assert_owner: bool = False
) -> GameInfo | None:
    game_info = Database.get_game_info(idx)

    if not game_info:
        await ctx.respond("Game not found.", ephemeral=True)
        return

    if assert_owner and not game_info.is_user_owner(ctx.author.name):
        await ctx.respond("You aren't an owner of this game.", ephemeral=True)
        return

    return game_info
