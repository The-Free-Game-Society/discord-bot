import os
from datetime import UTC, datetime, timedelta

import discord


class Utils:
    @staticmethod
    def is_test_environment() -> bool:
        return os.getenv("IS_TEST", "false").lower() == "true"

    # Ensures that a given environment variable is present in the .env file.
    @staticmethod
    def ensure_env_var(key: str, value: str, filename: str = ".env"):
        try:
            with open(filename, "r") as f:
                content = f.read()
        except FileNotFoundError:
            content = ""

        # check if key exists already
        for line in content.splitlines():
            if line.strip().startswith(f"{key}="):
                return  # already exists, do nothing

        # make sure file ends with a newline before appending
        with open(filename, "a") as f:
            if content and not content.endswith("\n"):
                f.write("\n")
            f.write(f"{key}={value}\n")

    @staticmethod
    def build_timestamp(days_from_now: int) -> str:
        target = datetime.now(UTC) + timedelta(days=days_from_now)
        return f"<t:{int(target.timestamp())}:R>"  # :R = relative (e.g. "in 2 days")

    @staticmethod
    async def is_channel_empty(channel: discord.TextChannel) -> bool:
        async for _ in channel.history(limit=1):
            return False  # found at least one message
        return True
