from homeassistant.components.select import SelectEntity
from .const import MODES
from .entity import TimerEntity

async def async_setup_entry(hass,entry,async_add_entities):
    async_add_entities([Mode(entry.runtime_data)])

class Mode(TimerEntity,SelectEntity):
    _attr_name='Timer mode'
    _attr_options=MODES
    _attr_icon='mdi:calendar-clock'
    def __init__(self,c):
        super().__init__(c,'mode')
    @property
    def current_option(self):
        return self.controller.mode
    async def async_select_option(self,option):
        await self.controller.set_mode(option)
