import discord
from redbot.core import commands, Config
import asyncio
import random
import datetime

class GiveawayMinigames(commands.Cog):
    """
    Minigame Giveaways: First to answer correctly wins!
    
    Types:
    - Number: Guess a number between 1-100.
    - Math: Solve a math problem.
    - Unscramble: Unscramble a word.
    """

    def __init__(self, bot):
        self.bot = bot
        self.config = Config.get_conf(self, identifier=9876543210, force_registration=True)
        # We don't need persistent config for this type of fast-paced chat games usually,
        # but if the bot restarts, games are lost. That's acceptable for "first to chat" games.
        self.active_games = {} # channel_id -> {answer, prize, host, type}

    @commands.group(aliases=["gminigame"])
    @commands.guild_only()
    @commands.admin_or_permissions(manage_guild=True)
    async def giveaway(self, ctx):
        """Manage minigame giveaways."""
        pass

    @giveaway.command(name="number")
    async def start_number(self, ctx, *, prize: str):
        """
        Start a 'Guess the Number' giveaway (1-100).
        First to guess wins.
        """
        if ctx.channel.id in self.active_games:
            await ctx.send("There is already a minigame running in this channel!")
            return

        target = random.randint(1, 100)
        
        self.active_games[ctx.channel.id] = {
            "type": "number",
            "answer": str(target),
            "prize": prize,
            "host": ctx.author.id
        }

        embed = discord.Embed(
            title="🔢 Guess the Number!",
            description=f"I have picked a number between **1 and 100**.\n**Prize:** {prize}\n\n**First person to type the correct number in chat wins!**",
            color=discord.Color.blue()
        )
        await ctx.send(embed=embed)

    @giveaway.command(name="math")
    async def start_math(self, ctx, *, prize: str):
        """
        Start a 'Math Challenge' giveaway.
        First to solve wins.
        """
        if ctx.channel.id in self.active_games:
            await ctx.send("There is already a minigame running in this channel!")
            return

        a = random.randint(10, 99)
        b = random.randint(10, 99)
        op = random.choice(["+", "-", "*"])
        
        if op == "+":
            ans = a + b
        elif op == "-":
            ans = a - b
        else:
            ans = a * b # Multiplication might be hard, maybe keep it simple? User said "Advanced" so let's keep it.

        self.active_games[ctx.channel.id] = {
            "type": "math",
            "answer": str(ans),
            "prize": prize,
            "host": ctx.author.id
        }

        embed = discord.Embed(
            title="🧮 Math Challenge!",
            description=f"Solve this: **{a} {op} {b}**\n**Prize:** {prize}\n\n**First person to type the correct answer in chat wins!**",
            color=discord.Color.green()
        )
        await ctx.send(embed=embed)

    @giveaway.command(name="unscramble")
    async def start_unscramble(self, ctx, *, prize: str):
        """
        Start an 'Unscramble' giveaway.
        First to unscramble wins.
        """
        if ctx.channel.id in self.active_games:
            await ctx.send("There is already a minigame running in this channel!")
            return

        words = ["discord", "giveaway", "python", "developer", "gaming", "community", "moderator", "server", "keyboard", "screen"]
        word = random.choice(words)
        
        l = list(word)
        random.shuffle(l)
        scrambled = "".join(l)
        
        # Ensure it's not same as original
        while scrambled == word:
             random.shuffle(l)
             scrambled = "".join(l)

        self.active_games[ctx.channel.id] = {
            "type": "unscramble",
            "answer": word,
            "prize": prize,
            "host": ctx.author.id
        }

        embed = discord.Embed(
            title="🔤 Unscramble Challenge!",
            description=f"Unscramble this word: **{scrambled.upper()}**\n**Prize:** {prize}\n\n**First person to type the correct word in chat wins!**",
            color=discord.Color.purple()
        )
        await ctx.send(embed=embed)

    @giveaway.command(name="stop")
    async def stop_game(self, ctx):
        """Stop the current minigame in this channel."""
        if ctx.channel.id in self.active_games:
            del self.active_games[ctx.channel.id]
            await ctx.send("🚫 Minigame stopped.")
        else:
            await ctx.send("No minigame running in this channel.")

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot:
            return
        
        # Check if channel has a game
        if message.channel.id not in self.active_games:
            return

        game = self.active_games[message.channel.id]
        
        # Check answer
        if message.content.lower().strip() == game["answer"].lower():
            # WINNER!
            prize = game["prize"]
            host = game["host"]
            
            embed = discord.Embed(
                title="🎉 WE HAVE A WINNER! 🎉",
                description=f"{message.author.mention} guessed correctly!\n\n**Answer:** {game['answer']}\n**Prize:** {prize}",
                color=discord.Color.gold()
            )
            embed.set_footer(text=f"Hosted by: {self.bot.get_user(host)}")
            
            await message.channel.send(embed=embed)
            
            # Remove game
            del self.active_games[message.channel.id]
