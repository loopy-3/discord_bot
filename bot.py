import discord
import requests
import json
from discord import app_commands
from discord import ui
from datetime import datetime
from _zoneinfo import ZoneInfo

BUG_STATUSES = {"New",
                "In Progress",
                "Ready to Retest",
                "Verified",
                "Closed",
                "Reopened"}

def get_tao():
    response = requests.get("https://meme-api.com/gimme/HuTao_Mains")
    json_data = json.loads(response.text)
    return json_data["url"]

def print_build_number():
    try:
        with open("build.json") as build_file:
            data = json.load(build_file)
    except FileNotFoundError:
        return "Build has not been posted yet."
    build_number = []
    for i, a in data.items():
        line = "{} ({})".format(i, a)
        build_number.append(line)
    if not build_number:
        return "Build has not been posted yet."
    return "\n".join(build_number)

def inform_playtest():
    try:
        with open("playtest.json") as playtest_file:
            data = json.load(playtest_file)
    except FileNotFoundError:
        return "Playtest has not been posted yet."
    playtest_info = []
    for i, a in data.items():
        if i == "**Date**":
            date = datetime.strptime(a, "%Y-%m-%d %H:%M")
            date = date.replace(tzinfo=ZoneInfo("America/Mexico_City"))
            a = discord.utils.format_dt(date, style="F")
        line = "{} ({})".format(i, a)
        playtest_info.append(line)
    if not playtest_info:
        return "Playtest has not been posted yet."
    announcement ="\n".join(playtest_info)
    return announcement


class BugReportForm(ui.Modal, title="Bug Report"):
    bug_title = ui.Label(text="Bug Title", component=ui.TextInput(), )
    async def on_submit(self, interaction: discord.Interaction):
        contents = (f"**Build Version: ** {self.build_version.component.value}\n\n"
                    f"**Steps to Reproduce:** \n {self.steps.component.value}\n\n"
                    f"**Expected and Actual Result:** {self.results.component.value}")
        bug_channel = interaction.client.get_channel(0)
        tags = []
        for tag in bug_channel.available_tags:
            if tag.name == "New":
                tags.append(tag)
                break
        files = []
        for screenshot in self.screenshots.component.values:
            files.append(await screenshot.to_file())
        await bug_channel.create_thread(name=self.bug_title.component.value, content=contents, files=files, applied_tags= tags)
        await interaction.response.send_message(f"Thanks for reporting this bug, {self.bug_title.component.value}!", ephemeral=True)


    steps = ui.Label(text="Steps", component=ui.TextInput(style=discord.TextStyle.paragraph))

    build_version = ui.Label(text="Build Version", component=ui.TextInput())

    screenshots = ui.Label(text="Screenshots", component=ui.FileUpload(required=False, max_values= 5))

    results = ui.Label(text="Expected And Actual Result", component=ui.TextInput(style=discord.TextStyle.paragraph))


class MyClient(discord.Client):

    def __init__(self, intents):
        super().__init__(intents = intents)
        self.tree = app_commands.CommandTree(self)

    async def on_ready(self):
        print('Logged on as {0}!'.format(self.user))

    async def on_message(self, message):
        if message.author == self.user:
            return

    async def setup_hook(self):
        await self.tree.sync()


intents = discord.Intents.default()
intents.message_content = True

client = MyClient(intents=intents)


@client.tree.command(name="ping", description="Pong!", nsfw=False)
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message("Pong!", ephemeral=True)

@client.tree.command(name="hutao", description="Send a cool Hu tao meme!", nsfw= False)
async def hutao(interaction: discord.Interaction):
    await interaction.response.send_message(get_tao(), ephemeral=False)

@app_commands.checks.has_role(0)
@client.tree.command(name="build", description="Sends the current build in chat along with tasking", nsfw= False)
async def build(interaction: discord.Interaction):
    build_channel = interaction.client.get_channel(0)
    if not isinstance(build_channel, discord.TextChannel):
        await interaction.response.send_message("Build channel not found.", ephemeral=True)
        return
    await build_channel.send(print_build_number())
    await interaction.response.send_message("Build published", ephemeral=True)
@build.error
async def build_error(interaction: discord.Interaction, error):
    if isinstance(error, app_commands.MissingRole):
        await interaction.response.send_message("Only admin can send builds.", ephemeral=True)


@client.tree.command(name="hello", description="Kita Chan Greets you!", nsfw=False)
async def hello(interaction: discord.Interaction):
    await interaction.response.send_message("Hiii!!", ephemeral=False)

@client.tree.command(name="bug", description="Send a bug report", nsfw=False)
async def bug(interaction: discord.Interaction):
    await interaction.response.send_modal(BugReportForm())

@app_commands.checks.has_role(0)
@client.tree.command(name="playtest", description="Alerts on playtest times", nsfw=False)
async def playtest(interaction: discord.Interaction):
    playtest_channel = interaction.client.get_channel(0)
    feedback_playtest_channel = interaction.client.get_channel(0)
    if not isinstance(playtest_channel, discord.TextChannel):
        await interaction.response.send_message("Playtest channel not found.", ephemeral=True)
        return
    playtest_message = await playtest_channel.send(inform_playtest())

    feedback_message = await feedback_playtest_channel.send(f"Leave your feedback of the recent playtest in this thread.")
    feedback_thread = await feedback_message.create_thread(name="Playtest Feedback")
    await interaction.response.send_message(f"Playtest published. [Open Feedback Thread] {feedback_thread.jump_url}", ephemeral=True)
@playtest.error
async def playtest_error(interaction: discord.Interaction, error):
    if isinstance(error, app_commands.MissingRole):
        await interaction.response.send_message("Only admin can schedule playtests.", ephemeral=True)

@app_commands.choices(status=[
    app_commands.Choice(name= "New", value= "New"),
    app_commands.Choice(name= "In Progress", value= "In Progress"),
    app_commands.Choice(name="Ready to Retest", value= "Ready to Retest"),
    app_commands.Choice(name="Verified", value= "Verified"),
    app_commands.Choice(name="Closed", value= "Closed"),
    app_commands.Choice(name="Reopen", value= "Reopen"),
])
@app_commands.checks.has_role(0)
@client.tree.command(name="bug-status", description="Edit the status of a bug report", nsfw=False)
async def bug_status(interaction: discord.Interaction, status: app_commands.Choice[str]):
    thread = interaction.channel

    if not isinstance(thread, discord.Thread):
        await interaction.response.send_message("Please use this command under #bugs and under the corresponding thread.", ephemeral=True)
        return

    parent_thread = thread.parent

    if not isinstance(parent_thread, discord.ForumChannel) or parent_thread.id != 0:
        await interaction.response.send_message("Please use this command under #bugs and under the corresponding thread.", ephemeral=True)
        return

    new_tag = None
    for tag in parent_thread.available_tags:
        if tag.name == status.name:
            new_tag = tag
            break
    if new_tag is None:
        await interaction.response.send_message("No tag was found", ephemeral=True)
        return

    final_tags = []
    for tag in thread.applied_tags:
        if tag.name not in BUG_STATUSES:
            final_tags.append(tag)
    final_tags.append(new_tag)

    await thread.edit(applied_tags=final_tags)
    await interaction.response.send_message(f"Status updated to {new_tag.name}", ephemeral=True)


client.run('my token hehe :3')
