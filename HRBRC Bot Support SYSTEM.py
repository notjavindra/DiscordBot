import discord
from discord import app_commands
import random
import datetime

# Set up the bot with intents
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.presences = True
intents.voice_states = True

bot = discord.Client(intents=intents)
tree = app_commands.CommandTree(bot)

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    await tree.sync()
    print('Commands synced')
    bot.start_time = datetime.datetime.utcnow()
    print('------')

# 1. Ping command
@app_commands.command(name="ping", description="Check bot latency")
async def ping(interaction: discord.Interaction):
    latency = round(bot.latency * 1000)
    await interaction.response.send_message(f'Pong! Latency: {latency}ms')

# 2. Echo command
@app_commands.command(name="echo", description="Echo a message")
@app_commands.describe(message="The message to echo")
async def echo(interaction: discord.Interaction, message: str):
    await interaction.response.send_message(message)

# 3. Kick command
@app_commands.command(name="kick", description="Kick a member from the server")
@app_commands.describe(member="The member to kick", reason="Reason for kicking")
@app_commands.checks.has_permissions(kick_members=True)
async def kick(interaction: discord.Interaction, member: discord.Member, reason: str = None):
    await member.kick(reason=reason)
    await interaction.response.send_message(f'Kicked {member} for: {reason}')

# 4. Ban command
@app_commands.command(name="ban", description="Ban a member from the server")
@app_commands.describe(member="The member to ban", reason="Reason for banning")
@app_commands.checks.has_permissions(ban_members=True)
async def ban(interaction: discord.Interaction, member: discord.Member, reason: str = None):
    await member.ban(reason=reason)
    await interaction.response.send_message(f'Banned {member} for: {reason}')

# 5. Unban command
@app_commands.command(name="unban", description="Unban a user by name#discriminator")
@app_commands.describe(member="The user to unban (format: name#discriminator)")
@app_commands.checks.has_permissions(ban_members=True)
async def unban(interaction: discord.Interaction, member: str):
    banned_users = [entry async for entry in interaction.guild.bans()]
    member_name, member_discriminator = member.split('#')
    for ban_entry in banned_users:
        user = ban_entry.user
        if (user.name, user.discriminator) == (member_name, member_discriminator):
            await interaction.guild.unban(user)
            await interaction.response.send_message(f'Unbanned {user}')
            return
    await interaction.response.send_message(f'User {member} not found in bans')

# 6. Timeout command
@app_commands.command(name="timeout", description="Timeout a member for a duration")
@app_commands.describe(member="The member to timeout", minutes="Duration in minutes", reason="Reason for timeout")
@app_commands.checks.has_permissions(moderate_members=True)
async def timeout(interaction: discord.Interaction, member: discord.Member, minutes: int, reason: str = None):
    duration = datetime.timedelta(minutes=minutes)
    await member.timeout(duration, reason=reason)
    await interaction.response.send_message(f'Timed out {member} for {minutes} minutes. Reason: {reason}')

# 7. Remove timeout
@app_commands.command(name="remove_timeout", description="Remove timeout from a member")
@app_commands.describe(member="The member to remove timeout from")
@app_commands.checks.has_permissions(moderate_members=True)
async def remove_timeout(interaction: discord.Interaction, member: discord.Member):
    await member.edit(timed_out_until=None)
    await interaction.response.send_message(f'Removed timeout for {member}')

# 8. Mute command
@app_commands.command(name="mute", description="Mute a member in voice")
@app_commands.describe(member="The member to mute")
@app_commands.checks.has_permissions(mute_members=True)
async def mute(interaction: discord.Interaction, member: discord.Member):
    await member.edit(mute=True)
    await interaction.response.send_message(f'Muted {member} in voice')

# 9. Unmute command
@app_commands.command(name="unmute", description="Unmute a member in voice")
@app_commands.describe(member="The member to unmute")
@app_commands.checks.has_permissions(mute_members=True)
async def unmute(interaction: discord.Interaction, member: discord.Member):
    await member.edit(mute=False)
    await interaction.response.send_message(f'Unmuted {member} in voice')

# 10. Deafen command
@app_commands.command(name="deafen", description="Deafen a member in voice")
@app_commands.describe(member="The member to deafen")
@app_commands.checks.has_permissions(deafen_members=True)
async def deafen(interaction: discord.Interaction, member: discord.Member):
    await member.edit(deafen=True)
    await interaction.response.send_message(f'Deafened {member} in voice')

# 11. Undeafen command
@app_commands.command(name="undeafen", description="Undeafen a member in voice")
@app_commands.describe(member="The member to undeafen")
@app_commands.checks.has_permissions(deafen_members=True)
async def undeafen(interaction: discord.Interaction, member: discord.Member):
    await member.edit(deafen=False)
    await interaction.response.send_message(f'Undeafened {member} in voice')

# 12. Move command
@app_commands.command(name="move", description="Move a member to a voice channel")
@app_commands.describe(member="The member to move", channel="The voice channel to move to")
@app_commands.checks.has_permissions(move_members=True)
async def move(interaction: discord.Interaction, member: discord.Member, channel: discord.VoiceChannel):
    await member.move_to(channel)
    await interaction.response.send_message(f'Moved {member} to {channel}')

# 13. Userinfo command
@app_commands.command(name="userinfo", description="Get information about a user")
@app_commands.describe(member="The member to get info for (defaults to self)")
async def userinfo(interaction: discord.Interaction, member: discord.Member = None):
    member = member or interaction.user
    embed = discord.Embed(title=f'User Info - {member}', color=discord.Color.blue())
    embed.add_field(name='ID', value=member.id)
    embed.add_field(name='Nickname', value=member.nick)
    embed.add_field(name='Created At', value=member.created_at.strftime('%Y-%m-%d %H:%M:%S'))
    embed.add_field(name='Joined At', value=member.joined_at.strftime('%Y-%m-%d %H:%M:%S'))
    embed.add_field(name='Bot', value=member.bot)
    embed.add_field(name='Status', value=member.status)
    embed.set_thumbnail(url=member.avatar.url)
    await interaction.response.send_message(embed=embed)

# 14. Serverinfo command
@app_commands.command(name="serverinfo", description="Get information about the server")
async def serverinfo(interaction: discord.Interaction):
    guild = interaction.guild
    embed = discord.Embed(title=f'Server Info - {guild.name}', color=discord.Color.green())
    embed.add_field(name='ID', value=guild.id)
    embed.add_field(name='Owner', value=guild.owner)
    embed.add_field(name='Created At', value=guild.created_at.strftime('%Y-%m-%d %H:%M:%S'))
    embed.add_field(name='Members', value=guild.member_count)
    embed.add_field(name='Channels', value=len(guild.channels))
    embed.add_field(name='Roles', value=len(guild.roles))
    embed.set_thumbnail(url=guild.icon.url if guild.icon else None)
    await interaction.response.send_message(embed=embed)

# 15. Roleinfo command
@app_commands.command(name="roleinfo", description="Get information about a role")
@app_commands.describe(role="The role to get info for")
async def roleinfo(interaction: discord.Interaction, role: discord.Role):
    embed = discord.Embed(title=f'Role Info - {role.name}', color=role.color)
    embed.add_field(name='ID', value=role.id)
    embed.add_field(name='Created At', value=role.created_at.strftime('%Y-%m-%d %H:%M:%S'))
    embed.add_field(name='Members', value=len(role.members))
    embed.add_field(name='Hoisted', value=role.hoist)
    embed.add_field(name='Mentionable', value=role.mentionable)
    await interaction.response.send_message(embed=embed)

# 16. Avatar command
@app_commands.command(name="avatar", description="Get a member's avatar")
@app_commands.describe(member="The member to get avatar for (defaults to self)")
async def avatar(interaction: discord.Interaction, member: discord.Member = None):
    member = member or interaction.user
    await interaction.response.send_message(member.avatar.url)

# 17. Server icon
@app_commands.command(name="servericon", description="Get the server icon")
async def servericon(interaction: discord.Interaction):
    await interaction.response.send_message(interaction.guild.icon.url if interaction.guild.icon else 'No icon')

# 18. Clear messages
@app_commands.command(name="clear", description="Clear a number of messages in the channel")
@app_commands.describe(amount="Number of messages to clear")
@app_commands.checks.has_permissions(manage_messages=True)
async def clear(interaction: discord.Interaction, amount: int):
    await interaction.channel.purge(limit=amount)
    await interaction.response.send_message(f'Cleared {amount} messages', ephemeral=True)

# 19. Poll command
@app_commands.command(name="poll", description="Create a poll with up to 10 options")
@app_commands.describe(question="The poll question", option1="Option 1", option2="Option 2", option3="Option 3 (optional)", option4="Option 4 (optional)", option5="Option 5 (optional)", option6="Option 6 (optional)", option7="Option 7 (optional)", option8="Option 8 (optional)", option9="Option 9 (optional)", option10="Option 10 (optional)")
async def poll(interaction: discord.Interaction, question: str, option1: str, option2: str, option3: str = None, option4: str = None, option5: str = None, option6: str = None, option7: str = None, option8: str = None, option9: str = None, option10: str = None):
    options = [opt for opt in [option1, option2, option3, option4, option5, option6, option7, option8, option9, option10] if opt]
    if len(options) < 2:
        await interaction.response.send_message('Need at least 2 options', ephemeral=True)
        return
    embed = discord.Embed(title=question, color=discord.Color.purple())
    for i, option in enumerate(options, 1):
        embed.add_field(name=f'Option {i}', value=option, inline=False)
    await interaction.response.send_message(embed=embed)
    msg = await interaction.original_response()
    for i in range(1, len(options) + 1):
        await msg.add_reaction(f'{i}\u20e3')

# 20. Say command
@app_commands.command(name="say", description="Make the bot say a message")
@app_commands.describe(message="The message to say")
async def say(interaction: discord.Interaction, message: str):
    await interaction.response.send_message(message)

# 21. Embed command
@app_commands.command(name="embed", description="Create an embed with a title and description")
@app_commands.describe(title="Embed title", description="Embed description")
async def embed(interaction: discord.Interaction, title: str, description: str):
    embed = discord.Embed(title=title, description=description, color=discord.Color.random())
    await interaction.response.send_message(embed=embed)

# 22. Whois command (alias for userinfo)
@app_commands.command(name="whois", description="Get information about a user")
@app_commands.describe(member="The member to get info for (defaults to self)")
async def whois(interaction: discord.Interaction, member: discord.Member = None):
    await userinfo(interaction, member)

# 23. Help command
@app_commands.command(name="help", description="Show all available commands")
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(title='Bot Commands', color=discord.Color.orange())
    for command in tree.get_commands():
        embed.add_field(name=f'/{command.name}', value=command.description or 'No description', inline=False)
    await interaction.response.send_message(embed=embed)

# 24. Invite command
@app_commands.command(name="invite", description="Get the bot's invite link")
async def invite(interaction: discord.Interaction):
    await interaction.response.send_message(f'https://discord.com/api/oauth2/authorize?client_id={bot.user.id}&permissions=8&scope=bot%20applications.commands')

# 25. Roll dice
@app_commands.command(name="roll", description="Roll a die with specified sides")
@app_commands.describe(sides="Number of sides on the die")
async def roll(interaction: discord.Interaction, sides: int = 6):
    result = random.randint(1, sides)
    await interaction.response.send_message(f'You rolled a {result} on a {sides}-sided die')

# 26. Coin flip
@app_commands.command(name="coinflip", description="Flip a coin")
async def coinflip(interaction: discord.Interaction):
    result = random.choice(['Heads', 'Tails'])
    await interaction.response.send_message(result)

# 27. 8ball
@app_commands.command(name="8ball", description="Ask the magic 8-ball a question")
@app_commands.describe(question="The question to ask")
async def eightball(interaction: discord.Interaction, question: str):
    responses = ['Yes', 'No', 'Maybe', 'Ask again later']
    await interaction.response.send_message(random.choice(responses))

# 28. Joke
@app_commands.command(name="joke", description="Get a random joke")
async def joke(interaction: discord.Interaction):
    jokes = ['Why did the scarecrow win an award? Because he was outstanding in his field!', 'What do you call fake spaghetti? An impasta!']
    await interaction.response.send_message(random.choice(jokes))

# 29. Fact
@app_commands.command(name="fact", description="Get a random fact")
async def fact(interaction: discord.Interaction):
    facts = ['Honey never spoils.', 'Octopuses have three hearts.']
    await interaction.response.send_message(random.choice(facts))

# 30. Quote
@app_commands.command(name="quote", description="Get a random quote")
async def quote(interaction: discord.Interaction):
    quotes = ['"Be yourself; everyone else is already taken." - Oscar Wilde', '"So many books, so little time." - Frank Zappa']
    await interaction.response.send_message(random.choice(quotes))

# 31. Member count
@app_commands.command(name="members", description="Get the server member count")
async def members(interaction: discord.Interaction):
    await interaction.response.send_message(f'This server has {interaction.guild.member_count} members')

# 32. Bot count
@app_commands.command(name="bots", description="Get the number of bots in the server")
async def bots(interaction: discord.Interaction):
    bots = [m for m in interaction.guild.members if m.bot]
    await interaction.response.send_message(f'There are {len(bots)} bots in this server')

# 33. Channel list
@app_commands.command(name="channels", description="List all channels in the server")
async def channels(interaction: discord.Interaction):
    channels = '\n'.join([c.name for c in interaction.guild.channels])
    await interaction.response.send_message(f'Channels:\n{channels}')

# 34. Role list
@app_commands.command(name="roles", description="List all roles in the server")
async def roles(interaction: discord.Interaction):
    roles = '\n'.join([r.name for r in interaction.guild.roles])
    await interaction.response.send_message(f'Roles:\n{roles}')

# 35. Emoji list
@app_commands.command(name="emojis", description="List all custom emojis in the server")
async def emojis(interaction: discord.Interaction):
    emojis = ' '.join([str(e) for e in interaction.guild.emojis])
    await interaction.response.send_message(f'Emojis: {emojis}' if emojis else 'No custom emojis')

# 36. Slowmode
@app_commands.command(name="slowmode", description="Set slowmode for the channel")
@app_commands.describe(seconds="Slowmode delay in seconds")
@app_commands.checks.has_permissions(manage_channels=True)
async def slowmode(interaction: discord.Interaction, seconds: int):
    await interaction.channel.edit(slowmode_delay=seconds)
    await interaction.response.send_message(f'Set slowmode to {seconds} seconds')

# 37. Lock channel
@app_commands.command(name="lock", description="Lock the current channel")
@app_commands.checks.has_permissions(manage_channels=True)
async def lock(interaction: discord.Interaction):
    overwrite = interaction.channel.overwrites_for(interaction.guild.default_role)
    overwrite.send_messages = False
    await interaction.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
    await interaction.response.send_message('Channel locked')

# 38. Unlock channel
@app_commands.command(name="unlock", description="Unlock the current channel")
@app_commands.checks.has_permissions(manage_channels=True)
async def unlock(interaction: discord.Interaction):
    overwrite = interaction.channel.overwrites_for(interaction.guild.default_role)
    overwrite.send_messages = None
    await interaction.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
    await interaction.response.send_message('Channel unlocked')

# 39. Nick change
@app_commands.command(name="nick", description="Change a member's nickname")
@app_commands.describe(member="The member to change nickname for", nickname="The new nickname")
@app_commands.checks.has_permissions(change_nickname=True)
async def nick(interaction: discord.Interaction, member: discord.Member, nickname: str):
    await member.edit(nick=nickname)
    await interaction.response.send_message(f'Changed nickname to {nickname}')

# 40. Prune (alias for clear)
@app_commands.command(name="prune", description="Clear a number of messages in the channel")
@app_commands.describe(amount="Number of messages to clear")
@app_commands.checks.has_permissions(manage_messages=True)
async def prune(interaction: discord.Interaction, amount: int):
    await clear(interaction, amount)

# 41. Server boosts
@app_commands.command(name="boosts", description="Get the number of server boosts")
async def boosts(interaction: discord.Interaction):
    await interaction.response.send_message(f'This server has {interaction.guild.premium_subscription_count} boosts')

# 42. Vanity URL
@app_commands.command(name="vanity", description="Get the server's vanity URL")
async def vanity(interaction: discord.Interaction):
    await interaction.response.send_message(interaction.guild.vanity_url or 'No vanity URL')

# 43. Add role
@app_commands.command(name="addrole", description="Add a role to a member")
@app_commands.describe(member="The member to add the role to", role="The role to add")
@app_commands.checks.has_permissions(manage_roles=True)
async def addrole(interaction: discord.Interaction, member: discord.Member, role: discord.Role):
    await member.add_roles(role)
    await interaction.response.send_message(f'Added {role} to {member}')

# 44. Remove role
@app_commands.command(name="removerole", description="Remove a role from a member")
@app_commands.describe(member="The member to remove the role from", role="The role to remove")
@app_commands.checks.has_permissions(manage_roles=True)
async def removerole(interaction: discord.Interaction, member: discord.Member, role: discord.Role):
    await member.remove_roles(role)
    await interaction.response.send_message(f'Removed {role} from {member}')

# 45. Create channel
@app_commands.command(name="createchannel", description="Create a new text channel")
@app_commands.describe(name="The name of the new channel")
@app_commands.checks.has_permissions(manage_channels=True)
async def createchannel(interaction: discord.Interaction, name: str):
    await interaction.guild.create_text_channel(name)
    await interaction.response.send_message(f'Created channel {name}')

# 46. Delete channel
@app_commands.command(name="deletechannel", description="Delete a text channel")
@app_commands.describe(channel="The channel to delete")
@app_commands.checks.has_permissions(manage_channels=True)
async def deletechannel(interaction: discord.Interaction, channel: discord.TextChannel):
    await channel.delete()
    await interaction.response.send_message(f'Deleted {channel.name}')

# 47. Create role
@app_commands.command(name="createrole", description="Create a new role")
@app_commands.describe(name="The name of the new role")
@app_commands.checks.has_permissions(manage_roles=True)
async def createrole(interaction: discord.Interaction, name: str):
    await interaction.guild.create_role(name=name)
    await interaction.response.send_message(f'Created role {name}')

# 48. Delete role
@app_commands.command(name="deleterole", description="Delete a role")
@app_commands.describe(role="The role to delete")
@app_commands.checks.has_permissions(manage_roles=True)
async def deleterole(interaction: discord.Interaction, role: discord.Role):
    await role.delete()
    await interaction.response.send_message(f'Deleted {role.name}')

# 49. Bot info
@app_commands.command(name="botinfo", description="Get information about the bot")
async def botinfo(interaction: discord.Interaction):
    embed = discord.Embed(title='Bot Info', color=discord.Color.red())
    embed.add_field(name='Name', value=bot.user.name)
    embed.add_field(name='ID', value=bot.user.id)
    embed.add_field(name='Created At', value=bot.user.created_at.strftime('%Y-%m-%d %H:%M:%S'))
    embed.add_field(name='Servers', value=len(bot.guilds))
    await interaction.response.send_message(embed=embed)

# 50. Uptime
@app_commands.command(name="uptime", description="Get the bot's uptime")
async def uptime(interaction: discord.Interaction):
    current_time = datetime.datetime.utcnow()
    uptime = current_time - bot.start_time if hasattr(bot, 'start_time') else 'Unknown'
    await interaction.response.send_message(f'Uptime: {uptime}')

# Register all commands
tree.add_command(ping)
tree.add_command(echo)
tree.add_command(kick)
tree.add_command(ban)
tree.add_command(unban)
tree.add_command(timeout)
tree.add_command(remove_timeout)
tree.add_command(mute)
tree.add_command(unmute)
tree.add_command(deafen)
tree.add_command(undeafen)
tree.add_command(move)
tree.add_command(userinfo)
tree.add_command(serverinfo)
tree.add_command(roleinfo)
tree.add_command(avatar)
tree.add_command(servericon)
tree.add_command(clear)
tree.add_command(poll)
tree.add_command(say)
tree.add_command(embed)
tree.add_command(whois)
tree.add_command(help_command)
tree.add_command(invite)
tree.add_command(roll)
tree.add_command(coinflip)
tree.add_command(eightball)
tree.add_command(joke)
tree.add_command(fact)
tree.add_command(quote)
tree.add_command(members)
tree.add_command(bots)
tree.add_command(channels)
tree.add_command(roles)
tree.add_command(emojis)
tree.add_command(slowmode)
tree.add_command(lock)
tree.add_command(unlock)
tree.add_command(nick)
tree.add_command(prune)
tree.add_command(boosts)
tree.add_command(vanity)
tree.add_command(addrole)
tree.add_command(removerole)
tree.add_command(createchannel)
tree.add_command(deletechannel)
tree.add_command(createrole)
tree.add_command(deleterole)
tree.add_command(botinfo)
tree.add_command(uptime)

# Error handling
@tree.error
async def on_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("You don't have permission to use this command!", ephemeral=True)
    else:
        await interaction.response.send_message(f"An error occurred: {str(error)}", ephemeral=True)

# Run the bot
bot.run('MTQwNzE2ODA3NDAxMjAzNzMwNA.GPc3MU.SIJMI8qiaXxP3lgpgw4UDfxsq96pWiiFnSfml8')
