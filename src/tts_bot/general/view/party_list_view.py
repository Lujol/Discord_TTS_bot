import discord

from tts_bot.common.ui import BaseView, resend_view, toast
from tts_bot.database.model import PartyDTO

from ..service import PartyService
from .party_view import PartyView


class PartyListView(BaseView):
    def __init__(self, party_list:list[PartyDTO] , party_service : PartyService):
        super().__init__(timeout=None)
        self.party_service = party_service

        self.add_item(PartyListSelect(party_list))


class PartyListSelect(discord.ui.Select):

    def __init__(self, party_list:list[PartyDTO]):

        options = [party.to_select_option() for party in party_list]

        super().__init__(
            placeholder= "아래로 내릴 파티를 골라주세요. ",
            options= options,
            min_values= 1,
            max_values= 1,
            disabled= False)

    async def callback(self, interaction):

        selected_party_id = int(self.values[0])

        assert isinstance(self.view, PartyListView)
        view :PartyListView = self.view

        party_detail = await view.party_service.get_party_detail(selected_party_id)

        party_view = PartyView(party_detail)

        new_message_id = await resend_view( client= interaction.client,
                                            guild_id= party_detail.guild_id,
                                            channel_id= party_detail.channel_id,
                                            old_message_id= party_detail.message_id,
                                            view= party_view)

        await view.party_service.set_message_id(party_detail.id, new_message_id)

        await toast(messege= "해당 파티를 맨 아래로 내렸어요!", interaction=interaction)