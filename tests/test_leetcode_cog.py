from datetime import date, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from zoneinfo import ZoneInfo

import discord
import pytest

from src import config
from src.cogs.leetcode import build_daily_embed
from src.leetcode.schedule import daily_date
from src.main import CourseBot
from src.sfu_api import SFUClient

VANCOUVER = ZoneInfo("America/Vancouver")
FRIEND_SERVER = discord.Object(id=10)
STUDENT_SOCIETY = discord.Object(id=1)
LEETCODE_ENV = {
  "LEETCODE_GUILD_ID": "10",
  "LEETCODE_CHANNEL_ID": "11",
  "LEETCODE_ROLE_ID": "12",
  "LEETCODE_START_DATE": "2027-01-10",
}


async def start_bot(session, env):
  """Run the bot's setup without connecting to Discord."""
  bot = CourseBot(SFUClient(session, base_url="http://unused"), config.load(env))
  bot.tree.sync = AsyncMock(return_value=[])
  await bot.setup_hook()
  return bot


def command_names(bot, guild=None):
  return [command.name for command in bot.tree.get_commands(guild=guild)]


@pytest.mark.asyncio
async def test_lc_commands_exist_only_in_the_friend_server(session, valid_env):
  bot = await start_bot(session, {**valid_env, **LEETCODE_ENV})
  assert command_names(bot, FRIEND_SERVER) == ["lc"]
  assert command_names(bot, STUDENT_SOCIETY) == []
  assert "lc" not in command_names(bot)  # the global commands, which every server gets
  assert "course" in command_names(bot)
  assert [call.kwargs["guild"] for call in bot.tree.sync.await_args_list] == [None, FRIEND_SERVER]


@pytest.mark.asyncio
async def test_lc_commands_do_not_exist_when_leetcode_is_off(session, valid_env):
  bot = await start_bot(session, valid_env)
  assert command_names(bot, FRIEND_SERVER) == []
  assert "lc" not in command_names(bot)
  assert bot.tree.sync.await_count == 1


@pytest.mark.asyncio
async def test_a_failed_sync_does_not_stop_the_bot(session, valid_env):
  bot = CourseBot(SFUClient(session, base_url="http://unused"), config.load({**valid_env, **LEETCODE_ENV}))
  removed_from_server = discord.Forbidden(Mock(status=403, reason="Forbidden"), "Missing Access")
  bot.tree.sync = AsyncMock(side_effect=removed_from_server)
  await bot.setup_hook()
  assert bot.tree.sync.await_count == 2  # the friend server is still tried after the global sync fails


@pytest.mark.parametrize(
  ("now", "expected"),
  [
    (datetime(2027, 1, 10, 9, 59, tzinfo=VANCOUVER), date(2027, 1, 9)),  # before 10:00: still yesterday's
    (datetime(2027, 1, 10, 10, 0, tzinfo=VANCOUVER), date(2027, 1, 10)),
    (datetime(2027, 1, 11, 2, 0, tzinfo=ZoneInfo("UTC")), date(2027, 1, 10)),  # the server's clock is UTC
  ],
)
def test_the_daily_changes_at_ten_in_vancouver(now, expected):
  assert daily_date(now) == expected


def test_daily_embed_links_to_the_problem():
  problem = {"slug": "two-sum", "number": "1", "title": "Two Sum", "difficulty": "Easy", "topic": "Hash table"}
  embed = build_daily_embed(problem)
  assert embed.title == "1. Two Sum"
  assert embed.url == "https://leetcode.com/problems/two-sum/"
  assert "Easy" in embed.description
  assert "Hash table" in embed.description


@pytest.mark.asyncio
@pytest.mark.parametrize(("start", "has_problem"), [(date(2020, 1, 5), False), (date(2999, 1, 6), False), (None, True)])
async def test_today_replies_privately(session, valid_env, monkeypatch, start, has_problem):
  bot = await start_bot(session, {**valid_env, **LEETCODE_ENV})
  cog = bot.get_cog("LeetCode")
  today = date(2027, 1, 10)
  monkeypatch.setattr("src.cogs.leetcode.daily_date", lambda now: today)
  cog.settings = SimpleNamespace(start_date=start or today)
  interaction = SimpleNamespace(response=SimpleNamespace(send_message=AsyncMock()))
  await cog.today.callback(cog, interaction)
  kwargs = interaction.response.send_message.await_args.kwargs
  assert kwargs["ephemeral"] is True
  assert ("embed" in kwargs) is has_problem
