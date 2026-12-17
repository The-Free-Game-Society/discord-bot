import discord
from discord.ext import commands
from discord.ui import InputText, Modal

import game_utils
import models
from database import Database

CONTRIBUTION_TYPES = [
    "Programmer",
    "2D Artist",
    "3D Artist",
    "Composer",
    "Sound Designer",
    "Writer",
    "Voice Actor",
    "Translator",
    "QA",
    "UI/UX Designer",
    "Game Designer",
    "Project Lead",
]


class Contributors(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    group = discord.SlashCommandGroup("contributors", "Contributor commands")

    @group.command(description="Register yourself as a contributor on our Server")
    async def register(self, ctx: discord.ApplicationContext):
        modal = ContributorRegisterModal(
            username=str(ctx.author.name),
            display_name=ctx.author.display_name,
        )
        await ctx.send_modal(modal)

    @group.command(description="Add a contributor to your game from your game channel")
    async def add(self, ctx: discord.ApplicationContext, member: discord.Member):
        game_info = await game_utils.get_game_info(ctx, ctx.channel.id)
        if not game_info:
            return

        contributor = Database.fetch_one_as_dict(
            Database.GAMES_DB,
            "contributors",
            "username = ?",
            (str(member.name),),
        )

        if not contributor:
            await ctx.channel.send(
                f"⚠️ {member.mention} please register as a contributor on our server ( type `/contributors register` in the chat and press return ) so you can be added.\nYou can react with ✅ to this message when you are done.",
            )

            # not registered — tell owner how to get them registered
            await ctx.respond(
                f"{member.display_name} is not registered as a contributor.",
                ephemeral=True,
            )
            return
        elif contributor["credit_name"].startswith("?"):
            await ctx.channel.send(
                f"⚠️ {member.mention} Your contributor profile is still missing information. Update it using the following commands:\n"
                "- `/contributors updatecreditname`: the name you'd like to be credited under\n"
                "- `/contributors updateitchiolink`: your itch.io account link\n"
            )

        # show role dropdown
        await ctx.respond(
            f"Select contributors role for **member: {member.display_name}**:",
            view=ContributionRoleView(game_info, contributor["id"]),
            ephemeral=True,
        )


class ContributorRegisterModal(Modal):
    def __init__(self, username: str, display_name: str | None):
        super().__init__(title="Register as Contributor")
        self.username = username
        self.display_name = display_name

        self.credit_name = InputText(
            label="Credit Name",
            placeholder="Name to display in the game credits",
            required=True,
        )
        self.itch_io_link = InputText(
            label="itch.io Link",
            placeholder="Optional: https://yourgame.itch.io/",
            required=False,
        )
        self.alt_link = InputText(
            label="Alternative Link",
            placeholder="Optional: Portfolio, GitHub, etc.",
            required=False,
        )
        self.time_zone = InputText(
            label="Time Zone ( UTC Offset )",
            placeholder="-12 to +12",
            max_length=3,
            required=True,
        )

        self.add_item(self.credit_name)
        self.add_item(self.itch_io_link)
        self.add_item(self.alt_link)
        self.add_item(self.time_zone)

    async def callback(self, interaction: discord.Interaction):
        if Database.entry_exists(
            Database.GAMES_DB, Database.CONTRIBUTORS_TABLE, "username", self.username
        ):
            await interaction.response.send_message(
                "⚠️ You are already registered as a Contributor.", ephemeral=True
            )
            return

        time_zone = max(-12, min(14, int(self.time_zone.value)))

        # Insert new contributor
        Database.register_contributor(
            username=self.username,
            display_name=self.display_name,
            credit_name=self.credit_name.value,
            itch_io_link=self.itch_io_link.value or None,
            alt_link=self.alt_link.value or None,
            time_zone=time_zone,
        )

        # time_zone_role_name = Contributors.utc_to_role_name(time_zone)
        # time_zone_role = discord.utils.get(interaction.guild.roles, name=role_name)
        # await interaction.user.add_roles(role)

        await interaction.response.send_message(
            f"✅ Registered as contributor: **{self.credit_name.value}**",
            ephemeral=True,
        )


class ContributionRoleSelect(discord.ui.Select):
    def __init__(self, game_info: models.GameInfo, contributor_id: int):

        self.game_info = game_info
        self.contributor_id = contributor_id

        options = [
            discord.SelectOption(label=role, value=role) for role in CONTRIBUTION_TYPES
        ]
        super().__init__(
            placeholder="Select contribution type...",
            min_values=1,
            max_values=1,
            options=options,
        )

    async def callback(self, interaction: discord.Interaction):
        chosen_role = self.values[0]

        # Insert link into relation table
        Database.insert_into_db(
            Database.GAMES_DB,
            Database.GAME_CONTRIBUTORS_TABLE,
            game_id=self.game_info.idx,
            contributor_id=self.contributor_id,
            role=chosen_role,
        )

        contributor = Database.fetch_one_as_dict(
            Database.GAMES_DB, "contributors", "id = ?", (self.contributor_id,)
        )

        await interaction.response.send_message(
            f"✅ Added contributor **{contributor['display_name']}** with role: **{chosen_role}**",
            # ephemeral=True
        )


class ContributionRoleView(discord.ui.View):
    def __init__(
        self, game_info: models.GameInfo, contributor_id: int = -1, timeout=60
    ):
        super().__init__(timeout=timeout)
        self.add_item(ContributionRoleSelect(game_info, contributor_id))


def setup(bot: commands.Bot):
    bot.add_cog(Contributors(bot))
