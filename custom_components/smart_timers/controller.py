"""HA adapter: persistent mode, serialized commands, state reconciliation."""
import asyncio
from datetime import datetime, timedelta, timezone
from functools import lru_cache
import logging
from zoneinfo import ZoneInfo
from homeassistant.core import Context, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval, async_track_point_in_utc_time
from homeassistant.helpers.start import async_at_start
from homeassistant.helpers.storage import Store
from homeassistant.helpers.sun import get_astral_event_date
from .const import DOMAIN, MODES
from .engine import evaluate, desired_state
from .event_rules import sensor_entities

_LOGGER = logging.getLogger(__name__)
UTC = timezone.utc

def now():
    return datetime.now(UTC)


def parse(value):
    try:
        d = datetime.fromisoformat(value)
        return d if d.tzinfo else None
    except (TypeError, ValueError):
        return None


class TimerController:
    def __init__(self, hass, entry):
        self.hass, self.entry = hass, entry
        self.store = Store(hass, 1, f'{DOMAIN}.{entry.entry_id}')
        self.lock = asyncio.Lock()
        self.listeners = set()
        self.unsubs = []
        self.target_unsub = None
        self.next_unsub = None
        self.target = entry.data['target']
        self.registry_id = entry.data.get('registry_id')
        self.windows = entry.options.get('windows', [])
        self.event_rule = entry.options.get('event_rule', {})
        self.policy = entry.options.get('manual_policy', 'temporary')
        self.mode = 'Paused'
        self.duration = 120
        self.until = None
        self.event_until = None
        self.active = False
        self.next_on = self.next_off = None
        self.desired = None
        self.reason = 'Not started'
        self.error = None
        self.pending = None
        self.own_contexts = {}
        self.ready = False
        self.closed = False
        self.history = []
        self.tasks = set()

    async def load(self):
        data = await self.store.async_load() or {}
        self.mode = data.get('mode', 'Paused')
        if self.mode not in MODES:
            self.mode = 'Paused'
        self.duration = max(1, min(1440, int(data.get('duration', 120))))
        self.until = parse(data.get('until'))
        self.event_until = parse(data.get('event_until'))
        self.history = data.get('history', [])[-20:]

    async def save(self):
        await self.store.async_save({'mode': self.mode, 'duration': self.duration,
            'until': self.until.isoformat() if self.until else None,
            'event_until': self.event_until.isoformat() if self.event_until else None,
            'history': self.history[-20:]})

    def record(self, reason):
        self.history = (self.history + [{'time': now().isoformat(), 'reason': reason}])[-20:]

    @callback
    def notify(self):
        for listener in tuple(self.listeners):
            listener()

    @callback
    def subscribe(self, listener):
        self.listeners.add(listener)
        return lambda: self.listeners.discard(listener)

    @callback
    def spawn(self, coroutine):
        if self.closed:
            coroutine.close()
            return
        task = self.hass.async_create_task(coroutine)
        self.tasks.add(task)
        task.add_done_callback(self.tasks.discard)

    def resolve_target(self):
        if not self.registry_id:
            return self.target
        registry = er.async_get(self.hass)
        item = next((e for e in registry.entities.values() if e.id == self.registry_id), None)
        return item.entity_id if item else None

    async def start(self):
        @callback
        def started(_hass):
            self.ready = True
            self.spawn(self.reconcile())
        self.unsubs.append(async_at_start(self.hass, started))
        self.unsubs.append(async_track_time_interval(self.hass, self._tick, timedelta(seconds=30)))
        sensors = sensor_entities(self.event_rule)
        if self.event_rule.get('enabled') and sensors:
            self.unsubs.append(async_track_state_change_event(self.hass, sensors, self._event))
        self.bind_target()

    @callback
    def bind_target(self):
        if self.target_unsub:
            self.target_unsub()
            self.target_unsub = None
        self.target = self.resolve_target()
        if self.target:
            self.target_unsub = async_track_state_change_event(self.hass, [self.target], self._changed)

    async def stop(self):
        self.closed = True
        self.ready = False
        for unsub in self.unsubs:
            if unsub:
                unsub()
        if self.target_unsub:
            self.target_unsub()
        if self.next_unsub:
            self.next_unsub()
        if self.tasks:
            await asyncio.gather(*tuple(self.tasks), return_exceptions=True)

    @callback
    def _tick(self, _time):
        self.spawn(self.reconcile())

    @callback
    def _changed(self, event):
        self.spawn(self.external_change(event))

    @callback
    def _event(self, event):
        self.spawn(self.event_change(event))

    async def event_change(self, event):
        old, new = event.data.get('old_state'), event.data.get('new_state')
        if not self.ready or old is None or new is None or old.state not in ('on','off') or old.state == new.state or new.state != self.event_rule.get('state', 'on'):
            return
        async with self.lock:
            if self.closed or not self.ready or new.entity_id not in sensor_entities(self.event_rule):
                return
            if self.event_rule.get('night_only', True):
                sun = self.hass.states.get('sun.sun')
                if sun is None or sun.state != 'below_horizon':
                    return
            if self.mode != 'Auto':
                return
            self.event_until = now() + timedelta(minutes=self.event_rule.get('minutes', 3))
            self.record('Event rule activated')
            await self.save()
            await self._reconcile()

    async def external_change(self, event):
        async with self.lock:
            if not self.ready or self.closed:
                return
            old, new = event.data.get('old_state'), event.data.get('new_state')
            if not old or not new or old.state not in ('on','off') or new.state not in ('on','off'):
                self.pending = None
                await self._reconcile()
                return
            if old.state == new.state:
                return
            if new.entity_id != self.target:
                return
            self.own_contexts = {k:v for k,v in self.own_contexts.items() if v > now()}
            own = new.context.id in self.own_contexts or new.context.parent_id in self.own_contexts
            expected = self.pending and self.pending[0] == new.state and self.pending[1] >= now()
            # Matter and other physical integrations may omit service context.
            if own or expected:
                if expected:
                    self.pending = None
                self.notify()
                return
            if self.mode == 'Paused':
                self.notify()
                return
            current = self.hass.states.get(self.target)
            if current is None or current.state != new.state:
                return
            if self.policy != 'enforce':
                self.mode = ('Permanent ' if self.policy == 'permanent' else 'Temporary ') + new.state.upper()
                self.until = now()+timedelta(minutes=self.duration) if self.mode.startswith('Temporary') else None
                self.event_until = None
                self.record(f'External change: {self.mode}')
                await self.save()
            await self._reconcile()

    async def set_mode(self, mode):
        if mode not in MODES:
            raise HomeAssistantError('Invalid timer mode')
        async with self.lock:
            self.mode = mode
            self.until = now()+timedelta(minutes=self.duration) if mode.startswith('Temporary') else None
            self.event_until = None
            self.record(f'Mode: {mode}')
            await self.save()
            await self._reconcile()

    async def set_duration(self, minutes):
        async with self.lock:
            self.duration = max(1, min(1440, int(minutes)))
            await self.save()
            self.notify()

    async def reconcile(self):
        async with self.lock:
            await self._reconcile()

    async def _reconcile(self):
        if not self.ready or self.closed:
            self.notify()
            return
        t = now()
        if self.resolve_target() != self.target:
            self.bind_target()
        if self.mode.startswith('Temporary') and (not self.until or self.until <= t):
            self.mode, self.until = 'Auto', None
            self.record('Manual override expired')
            await self.save()
        if self.event_until and self.event_until <= t:
            self.event_until = None
            self.record('Event override expired')
            await self.save()
        @lru_cache(maxsize=80)
        def solar(day, kind):
            try:
                return get_astral_event_date(self.hass, kind, day)
            except (ValueError, TypeError):
                return None
        self.active, self.next_on, self.next_off = evaluate(self.windows, t, ZoneInfo(self.hass.config.time_zone), solar, self.entry.entry_id)
        self.desired = desired_state(self.mode, self.active, bool(self.event_until))
        self.reason = self.mode if self.mode != 'Auto' else 'Event override' if self.event_until else 'Schedule active' if self.active else 'Outside schedule'
        self.error = None
        if self.next_unsub:
            self.next_unsub()
            self.next_unsub = None
        times = [x for x in (self.next_on, self.next_off, self.until, self.event_until) if x and x > t]
        if times:
            self.next_unsub = async_track_point_in_utc_time(self.hass, self._tick, min(times))
        state = self.hass.states.get(self.target) if self.target else None
        if state is None or state.state not in ('on','off'):
            self.error = 'Target unavailable or removed'
            self.pending = None
        elif self.desired is not None:
            wanted = 'on' if self.desired else 'off'
            if state.state != wanted and not (self.pending and self.pending[0] == wanted and self.pending[1] > t):
                ctx = Context()
                self.own_contexts = {k:v for k,v in self.own_contexts.items() if v > t}
                self.own_contexts[ctx.id] = t + timedelta(seconds=60)
                self.pending = (wanted, t+timedelta(seconds=15))
                try:
                    await asyncio.wait_for(self.hass.services.async_call(self.target.split('.')[0], 'turn_'+wanted, {'entity_id': self.target}, blocking=True, context=ctx), timeout=10)
                    self.record(f'Command {wanted.upper()}: {self.reason}')
                    await self.save()
                except (HomeAssistantError, TimeoutError) as exc:
                    self.error = str(exc) or 'Command timed out'
                    _LOGGER.warning('Timer %s: %s', self.entry.title, self.error)
        self.notify()
