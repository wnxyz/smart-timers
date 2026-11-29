from homeassistant.components.sensor import SensorEntity, SensorDeviceClass
from homeassistant.helpers import entity_registry as er
from .entity import TimerEntity
from .const import DOMAIN

async def async_setup_entry(hass,entry,async_add_entities):
    c=entry.runtime_data
    async_add_entities([Status(c), Timestamp(c,'next_on','Next scheduled ON'),Timestamp(c,'next_off','Next scheduled OFF'),Timestamp(c,'until','Override expires')])

class Status(TimerEntity,SensorEntity):
    _attr_name='Timer status'
    _attr_icon='mdi:timer-outline'
    def __init__(self,c):
        super().__init__(c,'status')
    @property
    def native_value(self):
        return 'Unavailable target' if self.controller.error else self.controller.reason
    @property
    def extra_state_attributes(self):
        c=self.controller
        reg=er.async_get(self.hass)
        def entity(domain,key):
            return reg.async_get_entity_id(domain,DOMAIN,f'{c.entry.entry_id}_{key}')
        def stamp(value):
            return value.isoformat() if value else None
        return {'smart_timers':True,'timer_name':c.entry.title,'target_entity':c.target,'mode':c.mode,'override_minutes':c.duration,'override_until':stamp(c.until),'event_until':stamp(c.event_until),'next_on':stamp(c.next_on),'next_off':stamp(c.next_off),'schedule_active':c.active,'desired_state':None if c.desired is None else 'on' if c.desired else 'off','window_count':len(c.windows),'windows':c.windows,'last_error':c.error,'mode_entity':entity('select','mode'),'duration_entity':entity('number','duration'),'resume_entity':entity('button','resume'),'history':c.history}

class Timestamp(TimerEntity,SensorEntity):
    _attr_device_class=SensorDeviceClass.TIMESTAMP
    def __init__(self,c,key,name):
        super().__init__(c,key)
        self.key=key
        self._attr_name=name
    @property
    def native_value(self):
        return getattr(self.controller,self.key)
