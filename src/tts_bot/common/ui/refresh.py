from discord import Client, Forbidden, NotFound, Interaction
from discord.ui import LayoutView, View




async def refresh_view_with_id(client:Client ,guild_id :int,channel_id :int,message_id :int, view:View|LayoutView) -> bool:

    channel = client.get_partial_messageable(id = channel_id, guild_id=guild_id)
    try:
        await channel.get_partial_message(message_id).edit(view=view)

    except (NotFound, Forbidden):
        return False

    return True

async def refresh_view_interaction( interaction:Interaction, view :View|LayoutView)->bool:
    if interaction.message is None:
        return False

    if not interaction.response.is_done():
        await interaction.response.edit_message(view = view)
        
    else:
        await interaction.message.edit(view= view)

    return True