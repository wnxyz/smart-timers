from pathlib import Path
from homeassistant.components.http import StaticPathConfig
from homeassistant.helpers import config_validation as cv
from .const import DOMAIN, PLATFORMS
from .controller import TimerController

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass, config):
    await hass.http.async_register_static_paths([
        StaticPathConfig('/smart_timers_static', str(Path(__file__).parent / 'frontend'), False)
    ])
    return True


async def async_setup_entry(hass, entry):
    controller = TimerController(hass, entry)
    await controller.load()
    entry.runtime_data = controller
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await controller.start()
    entry.async_on_unload(entry.add_update_listener(_reload))
    return True


async def _reload(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    await entry.runtime_data.stop()
    return True


async def async_remove_entry(hass, entry):
    from homeassistant.helpers.storage import Store
    await Store(hass, 1, f'{DOMAIN}.{entry.entry_id}').async_remove()
