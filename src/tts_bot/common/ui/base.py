from discord.ui import LayoutView, View, Modal

from ..error_handler import handle_interaction_error


class BaseView(View):
    # ui.BaseView의 on_error 구현
    async def on_error(self, interaction, error, item):
        await handle_interaction_error(interaction,error)

class BaseLayoutView(LayoutView):
    # ui.BaseView의 on_error 구현
    async def on_error(self, interaction, error, item):
        await handle_interaction_error(interaction,error)


class BaseModal(Modal):
# ui.Modal의 on_error 구현
    async def on_error(self, interaction, error):
        await handle_interaction_error(interaction,error)