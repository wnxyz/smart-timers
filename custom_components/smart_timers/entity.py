from homeassistant.helpers.entity import Entity, DeviceInfo
from homeassistant.helpers.device_registry import DeviceEntryType
from .const import DOMAIN

class TimerEntity(Entity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, controller, key):
        self.controller = controller
        entry = controller.entry
        self._attr_unique_id = f'{entry.entry_id}_{key}'
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN,entry.entry_id)},name=entry.title,manufacturer='Smart Timers',model='Virtual scheduler',entry_type=DeviceEntryType.SERVICE)

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(self.controller.subscribe(self.async_write_ha_state))
