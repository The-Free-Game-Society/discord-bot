from discord.ext import commands

from database import Database
from models import GameInfo


async def get_game_info(
    ctx: commands.Context, channel_id: int, assert_owner: bool = False
) -> GameInfo | None:

    # get category from channel id
    category = ctx.guild.get_channel(channel_id).category
    if not category:
        await ctx.respond("This channel is not part of a game category.", ephemeral=True)
        return None
    game_info = Database.get_game_info_from_category(category.id)

    if not game_info:
        await ctx.respond("Game not found.", ephemeral=True)
        return None

    if assert_owner and not game_info.is_user_owner(ctx.author.name):
        await ctx.respond("You aren't an owner of this game.", ephemeral=True)
        return None

    return game_info
