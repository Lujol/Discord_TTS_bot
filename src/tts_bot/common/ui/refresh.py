from discord import Client, Forbidden, NotFound, Interaction, AllowedMentions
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


async def resend_view(client: Client, guild_id: int, channel_id: int,
                      old_message_id: int | None, view: View | LayoutView) -> int:

    channel = client.get_partial_messageable(id=channel_id, guild_id=guild_id)

    # 1. 새 메시지 먼저 전송
    new_msg = await channel.send(view=view, allowed_mentions=AllowedMentions.none())

    # 2. 기존 메시지 삭제 (이미 없거나 권한 없으면 무시)
    if old_message_id is not None:
        try:
            await channel.get_partial_message(old_message_id).delete()
        except (NotFound, Forbidden):
            pass

    return new_msg.id