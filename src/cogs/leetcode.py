import json
from datetime import UTC, datetime
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands

from src.config import LeetCodeConfig
from src.leetcode.schedule import daily_date, problem_for

SCHEDULE_FILE = Path("src/leetcode/data/schedule.json")


def build_daily_embed(problem: dict) -> discord.Embed:
  return discord.Embed(
    title=f"{problem['number']}. {problem['title']}",
    url=f"https://leetcode.com/problems/{problem['slug']}/",
    description=f"**Difficulty:** {problem['difficulty']}\n**This week's topic:** {problem['topic']}",
  )


# commands in here show up as /lc <name>
class LeetCode(commands.GroupCog, group_name="lc"):
  def __init__(self, settings: LeetCodeConfig):
    self.settings = settings
    self.schedule = json.loads(SCHEDULE_FILE.read_text())

  @app_commands.command(description="Show today's LeetCode problem")
  async def today(self, interaction: discord.Interaction):
    day = daily_date(datetime.now(UTC))
    problem = problem_for(self.schedule, self.settings.start_date, day)
    if problem is None:
      await interaction.response.send_message("There's no daily problem today.", ephemeral=True)
      return
    await interaction.response.send_message(embed=build_daily_embed(problem), ephemeral=True)
