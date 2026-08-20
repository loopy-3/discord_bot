import discord
import requests
import json

def get_tao():
    response = requests.get("https://meme-api.com/gimme/HuTao_Mains")
    json_data = json.loads(response.text)
    return json_data["url"]

class MyClient(discord.Client):
    async def on_ready(self):
        print('Logged on as {0}!'.format(self.user))

    async def on_message(self, message):
        if message.author == self.user:
            return

        if message.content.startswith('$hello'):
            await message.channel.send('Hello!')

        if message.content.startswith('$hutao'):
            await message.channel.send(get_tao())

intents = discord.Intents.default()
intents.message_content = True

client = MyClient(intents=intents)
client.run('my code hehe :)')