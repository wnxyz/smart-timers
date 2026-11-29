from homeassistant.components.button import ButtonEntity
from .entity import TimerEntity

async def async_setup_entry(hass,entry,async_add_entities):
    async_add_entities([Resume(entry.runtime_data)])

class Resume(TimerEntity,ButtonEntity):
    _attr_name='Resume automatic schedule'
    _attr_icon='mdi:autorenew'
    def __init__(self,c):
        super().__init__(c,'resume')
    async def async_press(self):
        await self.controller.set_mode('Auto')
