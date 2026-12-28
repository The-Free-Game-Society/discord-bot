import discord
from discord.ext import commands

TASK_CATEGORIES = [
    "Programming",
    "Art",
    "Music",
    "Sfx",
    "Writing",
    "Voice",
    "Game Design",
    "Testing",
    "Other",
]


class Tasks(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    group = discord.SlashCommandGroup("tasks", "Task commands")

    # command to create a new game, only acceessible to admins
    @group.command(name="create", description="Create a new task")
    @commands.has_permissions(administrator=True)
    async def create_task(
        self,
        ctx: discord.ApplicationContext,
        title: str,
        content: str,
        task_category: discord.Option(str, choices=TASK_CATEGORIES),
    ):
        task_forum = self.find_task_forum(ctx)
        if not task_forum:
            await ctx.respond(
                "⚠️ Task forum not found.",
                ephemeral=True,
            )
            return

        # Make sure bot can create threads in the forum
        if not task_forum.permissions_for(ctx.guild.me).create_public_threads:
            await ctx.respond(
                "⚠️ Bot does not have permission to create threads in the task forum.",
                ephemeral=True,
            )
            return

        info_channel = self.find_info_channel(ctx)
        if not info_channel:
            await ctx.respond(
                "⚠️ Info channel not found.",
                ephemeral=True,
            )
            return

        # Make sure bot can send messages in the info channel
        if not info_channel.permissions_for(ctx.guild.me).send_messages:
            await ctx.respond(
                "⚠️ Bot does not have permission to send messages in the info channel.",
                ephemeral=True,
            )
            return

        # Check if a task with the same title already exists
        existing_task = discord.utils.get(task_forum.threads, name=title)
        if existing_task:
            await ctx.respond(
                "⚠️ A task with that title already exists.",
                ephemeral=True,
            )
            return

        # Create a new thread in the task forum
        new_task_thread = await task_forum.create_thread(name=title, content=content)

        message = await self.get_open_tasks_message(ctx)

        # edit the message to add the new task with a link to the thread
        new_content = (
            message.content
            + f"\n- [{task_category}] {title} 👉 {new_task_thread.mention}"
        )
        await message.edit(content=new_content)

        await ctx.respond(
            f"✅ Task '{title}' created successfully in {task_forum.mention}.",
            ephemeral=True,
        )

    @group.command(name="assign", description="Assign yourself to a task")
    async def assign_task(self, ctx: discord.ApplicationContext):
        # ensure this command is used in a thread of the tasks forum
        if not isinstance(
            ctx.channel, discord.Thread
        ) or not ctx.channel.parent.name.endswith("tasks"):
            await ctx.respond(
                "⚠️ This command can only be used in a task thread.",
                ephemeral=True,
            )
            return

        open_tasks_message = await self.get_open_tasks_message(ctx)
        if not open_tasks_message:
            await ctx.respond(
                "⚠️ Open tasks message not found.",
                ephemeral=True,
            )
            return

        # Parse the task title and category from the thread name
        task_title = ctx.channel.name

        # Find the task title in the open tasks message and then extract the category from that line (between the [])
        task_category = None
        for line in open_tasks_message.content.split("\n"):
            if task_title in line:
                end = line.find("]")
                if end > 0:
                    task_category = line[3:end]
                # Remove this line from the open tasks message
                new_content = open_tasks_message.content.replace(line, "")
                await open_tasks_message.edit(content=new_content)
                break

        if not task_category:
            await ctx.respond(
                "⚠️ Task category not found.",
                ephemeral=True,
            )
            return

        assigned_tasks_message = await self.get_assigned_tasks_message(ctx)

        new_content = (
            assigned_tasks_message.content
            + f"\n- [{task_category}] {task_title} ({ctx.author.mention}) 👉 {ctx.channel.mention}"
        )
        await assigned_tasks_message.edit(content=new_content)

        await ctx.respond(
            f"✅ Task '{task_title}' assigned to {ctx.author.mention} successfully."
        )

    @group.command(name="finish", description="Finish a task")
    @commands.has_permissions(administrator=True)
    async def finish_task(self, ctx: discord.ApplicationContext):
        if not isinstance(
            ctx.channel, discord.Thread
        ) or not ctx.channel.parent.name.endswith("tasks"):
            await ctx.respond(
                "⚠️ This command can only be used in a task thread.",
                ephemeral=True,
            )
            return

        assigned_tasks_message = await self.get_assigned_tasks_message(ctx)
        if not assigned_tasks_message:
            await ctx.respond(
                "⚠️ Assigned tasks message not found.",
                ephemeral=True,
            )
            return

        task_title = ctx.channel.name
        for line in assigned_tasks_message.content.split("\n"):
            if task_title in line:
                new_content = assigned_tasks_message.content.replace(line, "")
                await assigned_tasks_message.edit(content=new_content)
                break

        await ctx.respond("✅ Task marked as finished and thread archived.")
        await ctx.channel.edit(archived=True)

    @group.command(name="cleanup", description="Clean up the task list")
    @commands.has_permissions(administrator=True)
    async def clean_tasks(self, ctx: discord.ApplicationContext):
        # ensure this command is used in a thread of the tasks forum
        info_channel = self.find_info_channel(ctx)
        if not info_channel:
            await ctx.respond(
                "⚠️ Info channel not found.",
                ephemeral=True,
            )
            return

        # Make sure bot can send messages in the info channel
        if not info_channel.permissions_for(ctx.guild.me).send_messages:
            await ctx.respond(
                "⚠️ Bot does not have permission to send messages in the info channel.",
                ephemeral=True,
            )
            return

        ## Clean up the open task message by removing any "**" substrings from the message (replace("**", ""))
        open_tasks_message = await self.get_open_tasks_message(ctx)
        if open_tasks_message:
            new_content = open_tasks_message.content.replace("**", "")
            await open_tasks_message.edit(content=new_content)

        # respond with a success message
        await ctx.respond(
            "✅ Task list cleaned up successfully.",
            ephemeral=True,
        )

    async def get_open_tasks_message(
        self, ctx: discord.ApplicationContext
    ) -> discord.Message:
        info_channel = self.find_info_channel(ctx)
        if not info_channel:
            await ctx.respond(
                "⚠️ Info channel not found.",
                ephemeral=True,
            )
            return None

        messages = await info_channel.history(limit=3).flatten()

        for message in messages:
            if message.content.startswith("## Open Tasks"):
                return message

        # If no such message exists, create one
        new_message = await info_channel.send("## Open Tasks\n")
        return new_message

    async def get_assigned_tasks_message(
        self, ctx: discord.ApplicationContext
    ) -> discord.Message:
        info_channel = self.find_info_channel(ctx)
        if not info_channel:
            await ctx.respond(
                "⚠️ Info channel not found.",
                ephemeral=True,
            )
            return None

        messages = await info_channel.history(limit=3).flatten()

        for message in messages:
            if message.content.startswith("## Assigned Tasks"):
                return message

        # If no such message exists, create one
        new_message = await info_channel.send("## Assigned Tasks\n")
        return new_message

    @staticmethod
    def find_task_forum(ctx: discord.ApplicationContext) -> discord.ForumChannel:
        category = ctx.channel.category
        if category is None:
            return None

        for channel in category.channels:
            if isinstance(channel, discord.ForumChannel) and channel.name.endswith(
                "tasks"
            ):
                return channel
        return None

    @staticmethod
    def find_info_channel(ctx: discord.ApplicationContext) -> discord.TextChannel:
        category = ctx.channel.category
        if category is None:
            return None

        for channel in category.channels:
            if isinstance(channel, discord.TextChannel) and channel.name.endswith(
                "info"
            ):
                return channel
        return None


def setup(bot: commands.Bot):
    bot.add_cog(Tasks(bot))
