import discord
import random
from discord.ext import commands

class OneAOneBCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.games = {}
        self.difficulty_mapping = {
            '簡單': 3,
            '一般': 4,
            '困難': 5,
            '專家': 6,
            '王者': 7,
            '傳說': 8,
            '???': 9
        }
    # 處理"/1A1B"命令
    @commands.command(name='1a1b')
    async def start_game(self, ctx):
        await ctx.send("選擇難度：簡單:3個數字、一般:4個數字、困難:5個數字、專家:6個數字、王者:7個數字、傳說:8個數字、???:9個數字")
        # 在這裡初始化伺服器的遊戲資訊
        self.games[ctx.guild.id] = {'attempts': 0, 'hints_used': 0, 'hint_positions': set()}
        self.games[ctx.guild.id]['difficulty'] = None  
        self.games[ctx.guild.id]['answer'] = None  

    # 處理難度選擇
    @commands.command(name='set_difficulty', aliases=['簡單', '一般', '困難', '專家', '王者', '傳說', '???'])
    async def set_difficulty(self, ctx, difficulty):
        difficulty = difficulty.strip().lower()  # 轉換為小寫以進行大小寫不敏感比較
        if difficulty in self.difficulty_mapping:
            self.games[ctx.guild.id]['difficulty'] = self.difficulty_mapping[difficulty]
            await ctx.send("難度設定完成")
        # 在這裡設定答案
        self.games[ctx.guild.id]['answer'] = self.generate_answer(ctx.guild.id)

    # 處理玩家的猜测
    @commands.command()
    async def guess(self, ctx, number):
        try:
            number = int(number)
            result = self.check_guess(ctx.guild.id, number)
            await ctx.send(result)
        except ValueError:
            await ctx.send("請輸入有效的数字。")
  
    # 生成随機答案
    def generate_answer(self, guild_id):
        difficulty = self.games[guild_id]['difficulty']
        # 生成一個不包含重複數字的隨機數字
        answer = random.sample(range(10), difficulty)
        return int(''.join(map(str, answer)))


    # 處理用户放棄的命令
    @commands.command(name='giveup')
    async def give_up(self, ctx):
        answer = self.games[ctx.guild.id]['answer']
        await ctx.send(f"正確答案是：{answer}")
        del self.games[ctx.guild.id]

    # 处理用户请求提示的命令
    @commands.command(name='hint')
    async def provide_hint(self, ctx):
        if self.games[ctx.guild.id]['hints_used'] == self.games[ctx.guild.id]['difficulty']:
            answer = self.games[ctx.guild.id]['answer']
            await ctx.send(f"你打出hint的次數已經等於答案的位數了，正確答案為：{answer}")
            return

        hint_position = random.randint(1, self.games[ctx.guild.id]['difficulty'])
        while hint_position in self.games[ctx.guild.id]['hint_positions']:
            hint_position = random.randint(1, self.games[ctx.guild.id]['difficulty'])

        digit_at_position = int(str(self.games[ctx.guild.id]['answer'])[hint_position - 1])
        self.games[ctx.guild.id]['hint_positions'].add(hint_position)
        self.games[ctx.guild.id]['hints_used'] += 1

        await ctx.send(f"第{hint_position}位的數字為：{digit_at_position}")

      
    # 檢查猜測是否正確
    def check_guess(self, guild_id, guess):
        answer = self.games[guild_id]['answer']
        difficulty = self.games[guild_id]['difficulty']
        self.games[guild_id]['attempts'] += 1

        # 檢查數字長度是否符合難度
        if len(str(guess)) != difficulty:
            return f"你輸入的數字長度不符合本難度。"

        if guess == answer:
            attempts = self.games[guild_id]['attempts']
            del self.games[guild_id]
            return f"恭喜猜對！一共猜了{attempts}次。"
        else:
            a = sum([1 for x, y in zip(str(guess), str(answer)) if x == y])
            b = sum([1 for x in str(guess) if x in str(answer)]) - a
            return f"{a}A{b}B。目前猜了{self.games[guild_id]['attempts']}次。"

# 將 setup 函數改成協程
async def setup(bot): 
    await bot.add_cog(OneAOneBCog(bot))