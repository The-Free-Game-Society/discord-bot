import discord
from discord.ext import commands

from database import Database
from models import GameInfo
from utils import Utils

class Game(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    group = discord.SlashCommandGroup("game", "Game commands")

    # command to create a new game, only acceessible to admins
    @group.command(name="create", description="Create a new game")
    @commands.has_permissions(administrator=True)
    async def create_game(self, ctx: discord.ApplicationContext, game_name: str, drive_link: str):
        # check if game already exists
        if Database.does_game_name_exist(game_name):
            await ctx.respond(f"Game '{game_name}' already exists!")
            return

        await ctx.defer(ephemeral=True)

        game_id = Database.get_next_game_id()  # Get the next available game ID

       # create a new category for the game in Discord
        category = await ctx.guild.create_category(f" Game #{game_id} - {game_name}")

        channel_dict = {   
            "game-x-updates": ["announcements", "Production Team"],
            "ℹ️┃game-x-info": ["channel", "nobody"],
            "💬┃game-x-chat": ["channel", "everybody"],
            "💡┃game-x-planning": ["forum", "everybody"],
            "👷┃game-x-tasks": ["forum", "everybody"],
            "🛎️┃game-x-prs": ["channel", "nobody"],
            "🛎️┃game-x-assets": ["channel", "nobody"],
        }

        is_community_server= not Utils.is_test_environment()

        for channel_name, (channel_type, permission) in channel_dict.items():
            # Replace 'game-x' with the actual game ID in the channel name
            new_channel_name = channel_name.replace("game-x", f"game-{game_id}")


            if channel_type == "announcements":
                # Create an announcements channel
                overwrites = {
                    ctx.guild.default_role: discord.PermissionOverwrite(send_messages=False)
                }
                if permission != "nobody":
                    role = discord.utils.get(ctx.guild.roles, name=permission)
                    if role:
                        overwrites[role] = discord.PermissionOverwrite(send_messages=True)
                channel = await ctx.guild.create_text_channel(new_channel_name, overwrites=overwrites, category=category)
                if is_community_server:
                    await channel.edit(type=discord.ChannelType.news)
            elif channel_type == "channel":
                # Create a text channel
                overwrites = {
                    ctx.guild.default_role: discord.PermissionOverwrite(send_messages=permission == "everybody")
                }
                if permission != "everybody" and permission != "nobody":
                    role = discord.utils.get(ctx.guild.roles, name=permission)
                    if role:
                        overwrites[role] = discord.PermissionOverwrite(send_messages=True)

                await ctx.guild.create_text_channel(new_channel_name, overwrites=overwrites, category=category)

            elif channel_type == "forum":
                # Create a forum channel
                overwrites = {
                    ctx.guild.default_role: discord.PermissionOverwrite(manage_threads=permission == "everybody", read_messages=True)
                }
                if permission != "everybody" and permission != "nobody":
                    role = discord.utils.get(ctx.guild.roles, name=permission)
                    if role:
                        overwrites[role] = discord.PermissionOverwrite(manage_threads=True)

                await ctx.guild.create_forum_channel(new_channel_name, overwrites=overwrites, category=category)

 
        # create the game in the database
        Database.register_game(game_name, category.id, str(ctx.author), drive_link)

        await ctx.respond(f"Game '{game_name}' created successfully!")


def setup(bot: commands.Bot):
    bot.add_cog(Game(bot))
