import discord
from discord.ext import commands
import os
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
PREFIX = os.getenv("BOT_PREFIX", "!")

if not TOKEN:
    raise SystemExit("❌ DISCORD_TOKEN não encontrado no arquivo .env")

# Intents necessários
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=None)

# ==================== ADMINISTRAÇÃO ====================

@bot.command(name="ban", usage="<membro> [razão]")
@commands.has_permissions(ban_members=True)
async def ban_member(ctx, member: discord.Member, *, reason: str = "Não especificada"):
    """Expulsa permanentemente um membro do servidor."""
    try:
        await member.ban(reason=reason)
        embed = discord.Embed(title="🔨 Membro Banido", color=discord.Color.red())
        embed.add_field(name="Alvo", value=member.mention, inline=True)
        embed.add_field(name="Motivo", value=reason, inline=False)
        await ctx.send(embed=embed)
    except discord.Forbidden:
        await ctx.send("❌ Não tenho permissão para banir este membro.")

@bot.command(name="kick", usage="<membro> [razão]")
@commands.has_permissions(kick_members=True)
async def kick_member(ctx, member: discord.Member, *, reason: str = "Não especificada"):
    """Remove um membro do servidor."""
    try:
        await member.kick(reason=reason)
        embed = discord.Embed(title="👢 Membro Removido", color=discord.Color.orange())
        embed.add_field(name="Alvo", value=member.mention, inline=True)
        embed.add_field(name="Motivo", value=reason, inline=False)
        await ctx.send(embed=embed)
    except discord.Forbidden:
        await ctx.send("❌ Não tenho permissão para remover este membro.")

@bot.command(name="purge", usage="<quantidade>")
@commands.has_permissions(manage_messages=True)
async def purge(ctx, amount: int):
    """Apaga as últimas N mensagens do canal."""
    if amount > 100:
        amount = 100
    messages = await ctx.channel.history(limit=amount).flatten()
    await ctx.channel.delete_messages(messages)
    await ctx.send(f"🧹 Apaguei `{amount}` mensagens.", delete_after=5)

@bot.command(name="announce", usage="<mensagem>")
@commands.has_permissions(manage_guild=True)
async def announce(ctx, *, message: str):
    """Envia um aviso em todos os canais de texto."""
    total = 0
    for channel in ctx.guild.text_channels:
        try:
            await channel.send(f"📢 **AVISO:**\n{message}")
            total += 1
        except discord.Forbidden:
            pass
    await ctx.send(f"✅ Aviso enviado em `{total}` canais.")

# ==================== CARGOS (ROLES) ====================

@bot.command(name="createrole", usage="<nome_do_cargo>")
@commands.has_permissions(manage_roles=True)
async def create_role(ctx, *, role_name: str):
    """Cria um novo cargo no servidor."""
    try:
        role = await ctx.guild.create_role(name=role_name, reason=f"Criado por {ctx.author}")
        await ctx.send(f"✅ Cargo `{role.name}` criado com sucesso.")
    except discord.Forbidden:
        await ctx.send("❌ Não tenho permissão para criar cargos.")

@bot.command(name="giverole", usage="<membro> <nome_do_cargo>")
@commands.has_permissions(manage_roles=True)
async def give_role(ctx, member: discord.Member, *, role_name: str):
    """Adiciona um cargo a um membro."""
    role = discord.utils.get(ctx.guild.roles, name=role_name)
    if not role:
        return await ctx.send(f"❌ Cargo `{role_name}` não encontrado.")
    if role.position > ctx.author.top_role.position:
        return await ctx.send("❌ Este cargo é superior ao seu cargo mais alto.")
    try:
        await member.add_roles(role, reason=f"Adicionado por {ctx.author}")
        await ctx.send(f"✅ Cargo `{role.name}` dado a {member.mention}.")
    except discord.Forbidden:
        await ctx.send("❌ Não tenho permissão para gerenciar este cargo.")

@bot.command(name="takerole", usage="<membro> <nome_do_cargo>")
@commands.has_permissions(manage_roles=True)
async def take_role(ctx, member: discord.Member, *, role_name: str):
    """Remove um cargo de um membro."""
    role = discord.utils.get(ctx.guild.roles, name=role_name)
    if not role:
        return await ctx.send(f"❌ Cargo `{role_name}` não encontrado.")
    if role.position > ctx.author.top_role.position:
        return await ctx.send("❌ Este cargo é superior ao seu cargo mais alto.")
    try:
        await member.remove_roles(role, reason=f"Removido por {ctx.author}")
        await ctx.send(f"✅ Cargo `{role.name}` removido de {member.mention}.")
    except discord.Forbidden:
        await ctx.send("❌ Não tenho permissão para gerenciar este cargo.")

@bot.command(name="roles")
async def list_roles(ctx):
    """Lista todos os cargos do servidor."""
    roles = [r.name for r in ctx.guild.roles if r.id != ctx.guild.id]
    embed = discord.Embed(title="📜 Lista de Cargos", color=discord.Color.blue())
    embed.description = "\n".join(f"`{r}`" for r in roles)
    await ctx.send(embed=embed)

# ==================== UTILITÁRIOS ====================

@bot.command()
async def ping(ctx):
    """Mostra a latência do bot."""
    await ctx.send(f"🏓 Pong! Latência: `{bot.latency * 1000:.0f}ms`")

@bot.command(name="userinfo", usage="<membro>")
async def user_info(ctx, member: discord.Member = None):
    """Mostra informações detalhadas de um membro."""
    if not member:
        member = ctx.author

    embed = discord.Embed(title=f"👤 Perfil de {member}", color=discord.Color.blurple())
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="ID", value=member.id, inline=True)
    embed.add_field(name="Conta criada em", value=member.created_at.strftime("%d/%m/%Y"), inline=True)
    if member.joined_at:
        embed.add_field(name="No servidor desde", value=member.joined_at.strftime("%d/%m/%Y"), inline=True)
    embed.add_field(name="Cargos", value=len(member.roles) - 1, inline=True)
    
    role_list = ", ".join(f"`{r.name}`" for r in member.roles if r.id != ctx.guild.id)
    if role_list:
        embed.add_field(name="Lista de Cargos", value=role_list[:1024], inline=False)
    
    await ctx.send(embed=embed)

@bot.command(name="serverinfo")
async def server_info(ctx):
    """Mostra informações do servidor."""
    guild = ctx.guild
    embed = discord.Embed(title=f"🏢 Info: {guild.name}", color=discord.Color.green())
    embed.add_field(name="ID", value=guild.id, inline=True)
    embed.add_field(name="Membros", value=guild.member_count, inline=True)
    embed.add_field(name="Canais", value=len(guild.channels), inline=True)
    embed.add_field(name="Criado em", value=guild.created_at.strftime("%d/%m/%Y"), inline=True)
    await ctx.send(embed=embed)

# ==================== AUTOMAÇÃO ====================

@bot.event
async def on_member_join(member):
    """Mensagem de boas-vindas."""
    channel = discord.utils.get(member.guild.channels, name='general') or member.guild.system_channel
    if channel:
        embed = discord.Embed(title=f"🎉 Bem-vindo(a), {member}!", color=discord.Color.green())
        embed.set_thumbnail(url=member.display_avatar.url)
        await channel.send(embed=embed)

@bot.event
async def on_member_remove(member):
    """Mensagem de saída."""
    channel = discord.utils.get(member.guild.channels, name='general') or member.guild.system_channel
    if channel:
        embed = discord.Embed(title=f"👋 {member} saiu do servidor.", color=discord.Color.red())
        embed.set_thumbnail(url=member.display_avatar.url)
        await channel.send(embed=embed)

# ==================== ERROS ====================

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"❌ Falta um argumento. Use: `{ctx.clean_content}`")
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ Você não tem permissão para usar este comando.")
    elif isinstance(error, commands.CommandNotFound):
        pass
    else:
        print(f"Erro no comando {ctx.command}: {error}")

@bot.event
async def on_ready():
    print(f"✅ Bot online como {bot.user}")
    print(f"🌐 Servidores: {len(bot.guilds)}")

if __name__ == '__main__':
    bot.run(TOKEN)