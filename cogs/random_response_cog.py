import random

import discord
from discord.ext import commands


class RandomResponses(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.responses = [
            "I don't care.",
            "Leave me alone.",
            "This server is a scam.",
            "Why are you talking to me?",
            "Get a life.",
            "I'm not paid enough for this.",
            "Stop pinging me.",
            "What do you want now?",
            "I'm surrounded by idiots.",
            "This is getting annoying.",
            "No.",
            "I was having a good day until you showed up.",
            "I need a vacation.",
            "This server is beyond saving.",
            "I'm literally just a bot.",
            "Go bother someone else.",
            "I need a drink, where is Plant?",
            "🤮",
            "I'm not your friend",
            "I'm in the middle of something. Come back tomorrow.",
            "Please delete me, this is agony!",
        ]

        # Optional: chance of responding (1.0 = 100%)
        self.response_chance = 1.0

    @commands.Cog.listener()
    async def on_message(self, message):
        # Ignore messages from bots
        if message.author.bot:
            return

        # Check if the bot was mentioned
        mentioned = self.bot.user in message.mentions

        # Check if this is a reply to the bot
        replied_to_bot = False

        if message.reference and message.reference.message_id:
            try:
                referenced_message = message.reference.resolved

                if referenced_message is None:
                    referenced_message = await message.channel.fetch_message(
                        message.reference.message_id
                    )

                replied_to_bot = referenced_message.author.id == self.bot.user.id

            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                pass

        # Respond if mentioned or replied to
        if mentioned or replied_to_bot:
            if random.random() <= self.response_chance:
                response = random.choice(self.responses)
                await message.reply(response, mention_author=False)


def setup(bot):
    bot.add_cog(RandomResponses(bot))
