import discord
from discord import app_commands
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo, available_timezones

from database import SessionLocal, Timer, get_servers, get_or_create_user

# ============================================
# DISCORD CONFIG
# ============================================

TOKEN = "YOUR_BOT_TOKEN"
GUILD_ID = 123456789012345678
CHANNEL_ID = 123456789012345678  # Public announcement channel
ALLOWED_COMMAND_CHANNEL = 123456789012345678  # Slash command allowed channel

# ============================================
# ALL AVAILABLE TIMEZONES
# ============================================

TIMEZONES = sorted(available_timezones())

# ============================================
# BOT CLIENT
# ============================================

class MyBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        guild = discord.Object(id=GUILD_ID)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)
        print("✔️ Slash commands synced.")

bot = MyBot()

# ============================================
# /setcargotimer COMMAND
# ============================================

@bot.tree.command(
    name="setcargotimer",
    description="Register or update a boat timer in the database."
)
@app_commands.describe(
    server="Server name (fetched from the database)",
    location="solis or two crowns",
    time="Time of the observation in HH:MM:SS format",
    buff_timer="Remaining buff timer in MM:SS format",
    timezone="Timezone of the observation (ex: Europe/Paris)"
)
@app_commands.choices(
    location=[
        app_commands.Choice(name="solis", value="solis"),
        app_commands.Choice(name="two crowns", value="two_crowns"),
    ]
)
async def setcargotimer(
    interaction: discord.Interaction,
    server: str,
    location: app_commands.Choice[str],
    time: str,
    buff_timer: str,
    timezone: str
):

    if interaction.channel_id != ALLOWED_COMMAND_CHANNEL:
        await interaction.response.send_message(
            f"❌ You must use this command in <#{ALLOWED_COMMAND_CHANNEL}>.",
            ephemeral=True
        )
        return

    starting_point = 2 if location.value == "solis" else 4

    try:
        tz = ZoneInfo(timezone)
    except Exception:
        await interaction.response.send_message(
            f"❌ Invalid timezone: {timezone}",
            ephemeral=True
        )
        return

    try:
        H, M, S = map(int, time.split(":"))
        now = datetime.now(tz=tz)
        observation_time = now.replace(hour=H, minute=M, second=S, microsecond=0)
    except Exception:
        await interaction.response.send_message(
            "❌ Invalid time format. Use HH:MM:SS",
            ephemeral=True
        )
        return

    try:
        mm, ss = map(int, buff_timer.split(":"))
        buff_td = timedelta(minutes=mm, seconds=ss)
    except Exception:
        await interaction.response.send_message(
            "❌ Invalid buff timer format. Use MM:SS",
            ephemeral=True
        )
        return

    leave_time = observation_time + buff_td
    arrival_time = leave_time - timedelta(minutes=20)

    leave_ts = int(leave_time.timestamp())
    arrival_ts = int(arrival_time.timestamp())

    login = f"{interaction.user.name}#{interaction.user.discriminator}"
    user_id = get_or_create_user(login)

    session = SessionLocal()
    record = session.query(Timer).filter(Timer.server_description == server).first()

    if record:
        record.timestamp = arrival_ts
        record.starting_point = starting_point
        record.user = user_id
        record.available = 1
    else:
        record = Timer(
            timestamp=arrival_ts,
            starting_point=starting_point,
            user=user_id,
            server_description=server,
            available=1
        )
        session.add(record)

    session.commit()
    session.close()

    await interaction.response.send_message(
        f"✔️ **Timer registered**\n"
        f"**Server:** {server}\n"
        f"**Departure:** {location.name}\n"
        f"**Leave at:** <t:{leave_ts}:F>\n"
        f"**Docked at:** <t:{arrival_ts}:F>\n",
        ephemeral=True
    )

    channel = bot.get_channel(CHANNEL_ID)
    if channel:
        try:
            await channel.send(
                f"🚢 **New boat timer registered**\n"
                f"**Server:** {server}\n"
                f"**Departure:** {location.name}\n"
                f"**Leave at:** <t:{leave_ts}:F>\n"
                f"**Docked at:** <t:{arrival_ts}:F>"
            )
        except discord.Forbidden:
            print(f"⚠️ Cannot send message to channel {CHANNEL_ID}: missing permission")

# ============================================
# AUTOCOMPLETES
# ============================================

@setcargotimer.autocomplete("server")
async def autocomplete_server(interaction, current: str):
    servers = get_servers()
    return [
        app_commands.Choice(name=s, value=s)
        for s in servers if current.lower() in s.lower()
    ][:25]

@setcargotimer.autocomplete("timezone")
async def autocomplete_timezone(interaction, current: str):
    return [
        app_commands.Choice(name=tz, value=tz)
        for tz in TIMEZONES if current.lower() in tz.lower()
    ][:25]

# ============================================
# RUN BOT
# ============================================

bot.run(TOKEN)
