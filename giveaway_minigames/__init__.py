from .giveaway import GiveawayMinigames

async def setup(bot):
    await bot.add_cog(GiveawayMinigames(bot))
