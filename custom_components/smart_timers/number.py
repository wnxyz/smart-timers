from homeassistant.components.number import NumberEntity, NumberMode
from .entity import TimerEntity

async def async_setup_entry(hass,entry,async_add_entities):
    async_add_entities([Duration(entry.runtime_data)])

class Duration(TimerEntity,NumberEntity):
    _attr_name='Override duration'
    _attr_native_min_value=1
    _attr_native_max_value=1440
    _attr_native_step=1
    _attr_native_unit_of_measurement='min'
    _attr_mode=NumberMode.BOX
    def __init__(self,c):
        super().__init__(c,'duration')
    @property
    def native_value(self):
        return self.controller.duration
    async def async_set_native_value(self,value):
        await self.controller.set_duration(value)
