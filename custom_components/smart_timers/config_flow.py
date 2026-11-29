"""Native configuration and per-timer window editing."""
from datetime import date, time
from uuid import uuid4
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import entity_registry as er, selector
from .const import DOMAIN
from .event_rules import sensor_entities

KINDS = {'fixed':'Fixed time','sunrise':'Sunrise','sunset':'Sunset','earlier':'Earlier of fixed / solar','later':'Later of fixed / solar','random':'Randomised fixed time','duration':'Duration after start'}
DAYS = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']


def choices(mapping, multiple=False):
    return selector.SelectSelector(selector.SelectSelectorConfig(options=[{'value':k,'label':v} for k,v in mapping.items()], multiple=multiple, mode=selector.SelectSelectorMode.DROPDOWN))


def number(low, high):
    return selector.NumberSelector(selector.NumberSelectorConfig(min=low,max=high,step=1,mode=selector.NumberSelectorMode.BOX))


def point_schema(kind, point):
    fields = {}
    if kind in ('fixed','random','earlier','later'):
        fields[vol.Required('time', default=point.get('time','07:30:00'))] = selector.TimeSelector()
    if kind == 'random':
        fields[vol.Required('latest', default=point.get('latest','08:30:00'))] = selector.TimeSelector()
    if kind in ('earlier','later'):
        fields[vol.Required('solar', default=point.get('solar','sunrise'))] = choices({'sunrise':'Sunrise','sunset':'Sunset'})
    if kind in ('sunrise','sunset','earlier','later'):
        fields[vol.Required('offset', default=point.get('offset',0))] = number(-720,720)
    if kind == 'duration':
        fields[vol.Required('minutes', default=point.get('minutes',60))] = number(1,1440)
    return vol.Schema(fields)


def season_valid(value):
    if not value:
        return True
    try:
        if len(value) != 5:
            return False
        date.fromisoformat('2000-'+value)
        return True
    except ValueError:
        return False


class SmartTimersConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    def async_get_options_flow(config_entry):
        return TimerOptions()

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            target = user_input['target']
            registry = er.async_get(self.hass)
            item = registry.async_get(target)
            stable = item.id if item else target
            await self.async_set_unique_id(stable)
            self._abort_if_unique_id_configured()
            for entry in self._async_current_entries():
                old = entry.data.get('registry_id')
                resolved = next((e.entity_id for e in registry.entities.values() if e.id == old), None) if old else entry.data['target']
                if resolved == target:
                    return self.async_abort(reason='already_configured')
            if target.split('.')[0] not in ('switch','light'):
                errors['target'] = 'invalid_target'
            else:
                return self.async_create_entry(title=user_input['name'].strip() or target, data={'target':target,'registry_id':item.id if item else None}, options={'windows':[],'manual_policy':'temporary'})
        return self.async_show_form(step_id='user', data_schema=vol.Schema({
            vol.Required('name'): selector.TextSelector(),
            vol.Required('target'): selector.EntitySelector(selector.EntitySelectorConfig(domain=['switch','light']))
        }), errors=errors)


class TimerOptions(config_entries.OptionsFlow):
    def __init__(self):
        self.draft = None
        self.edit_index = None

    def options(self):
        return dict(self.config_entry.options)

    def finish(self, **changes):
        return self.async_create_entry(title='', data={**self.options(), **changes})

    async def async_step_init(self, user_input=None):
        menu = ['add_window','settings','event_rule']
        if self.options().get('windows'):
            menu[1:1] = ['edit_window','delete_window']
        return self.async_show_menu(step_id='init', menu_options=menu)

    async def async_step_add_window(self, user_input=None):
        self.draft = {'id':uuid4().hex, 'name':'New window', 'days':list(range(7)), 'enabled':True, 'start':{'kind':'fixed'}, 'end':{'kind':'fixed'}}
        self.edit_index = None
        return await self.async_step_window()

    def window_choices(self):
        return choices({w['id']:f"{i+1}. {w['name']}" for i,w in enumerate(self.options().get('windows',[]))})

    async def async_step_edit_window(self, user_input=None):
        if user_input:
            import copy
            self.edit_index = next(i for i,w in enumerate(self.options()['windows']) if w['id'] == user_input['window'])
            self.draft = copy.deepcopy(self.options()['windows'][self.edit_index])
            return await self.async_step_window()
        return self.async_show_form(step_id='edit_window',data_schema=vol.Schema({vol.Required('window'):self.window_choices()}))

    async def async_step_delete_window(self, user_input=None):
        if user_input:
            return self.finish(windows=[w for w in self.options()['windows'] if w['id'] != user_input['window']])
        return self.async_show_form(step_id='delete_window',data_schema=vol.Schema({vol.Required('window'):self.window_choices()}))

    async def async_step_window(self, user_input=None):
        w = self.draft
        errors = {}
        if user_input is not None:
            a,b = user_input.get('season_start','').strip(),user_input.get('season_end','').strip()
            if bool(a) != bool(b) or not season_valid(a) or not season_valid(b):
                errors['base']='invalid_season'
            elif not user_input['days']:
                errors['base']='no_days'
            else:
                w.update(name=user_input['name'], enabled=user_input['enabled'], days=[int(x) for x in user_input['days']], season=[a,b] if a else None, overnight=user_input['overnight'])
                for k in ('start','end'):
                    if w[k]['kind'] != user_input[k+'_kind']:
                        w[k]={'kind':user_input[k+'_kind']}
                return await self.async_step_start_point()
        season = w.get('season') or ['','']
        schema=vol.Schema({
            vol.Required('name',default=w['name']):selector.TextSelector(),
            vol.Required('enabled',default=w['enabled']):selector.BooleanSelector(),
            vol.Required('days',default=[str(i) for i in w['days']]):choices({str(i):d for i,d in enumerate(DAYS)},True),
            vol.Required('start_kind',default=w['start']['kind']):choices({k:v for k,v in KINDS.items() if k!='duration'}),
            vol.Required('end_kind',default=w['end']['kind']):choices(KINDS),
            vol.Required('overnight',default=w.get('overnight',False)):selector.BooleanSelector(),
            vol.Optional('season_start',description={'suggested_value':season[0]}):selector.TextSelector(),
            vol.Optional('season_end',description={'suggested_value':season[1]}):selector.TextSelector(),
        })
        return self.async_show_form(step_id='window',data_schema=self.add_suggested_values_to_schema(schema,user_input) if user_input else schema,errors=errors)

    async def _point(self, side, user_input):
        point=self.draft[side]
        kind=point['kind']
        errors={}
        if user_input is not None:
            if kind=='random' and time.fromisoformat(user_input['latest']) < time.fromisoformat(user_input['time']):
                errors['base']='invalid_range'
            else:
                point.update({k:int(v) if k in ('offset','minutes') else v for k,v in user_input.items()})
                if side=='start':
                    return await self.async_step_end_point()
                start=self.draft['start']
                if start['kind']==kind=='fixed' and not self.draft['overnight'] and time.fromisoformat(point['time']) <= time.fromisoformat(start['time']):
                    errors['base']='invalid_end'
                elif kind=='duration' and self.draft['overnight']:
                    errors['base']='duration_overnight'
                else:
                    windows=list(self.options().get('windows',[]))
                    if self.edit_index is None:
                        windows.append(self.draft)
                    else:
                        windows[self.edit_index]=self.draft
                    return self.finish(windows=windows)
        return self.async_show_form(step_id=side+'_point',data_schema=point_schema(kind,point),errors=errors)

    async def async_step_start_point(self,user_input=None):
        return await self._point('start',user_input)

    async def async_step_end_point(self,user_input=None):
        return await self._point('end',user_input)

    async def async_step_settings(self,user_input=None):
        if user_input:
            return self.finish(**user_input)
        return self.async_show_form(step_id='settings',data_schema=vol.Schema({vol.Required('manual_policy',default=self.options().get('manual_policy','temporary')):choices({'temporary':'Temporary override','permanent':'Permanent override','enforce':'Enforce schedule'})}))

    async def async_step_event_rule(self,user_input=None):
        old=self.options().get('event_rule',{})
        errors={}
        if user_input is not None:
            if user_input['enabled'] and not sensor_entities(user_input):
                errors['base']='missing_sensor'
            else:
                return self.finish(event_rule={**user_input,'entities':sensor_entities(user_input),'minutes':int(user_input['minutes'])})
        return self.async_show_form(step_id='event_rule',data_schema=vol.Schema({
            vol.Required('enabled',default=old.get('enabled',False)):selector.BooleanSelector(),
            vol.Optional('entities',description={'suggested_value':sensor_entities(old)}):selector.EntitySelector(selector.EntitySelectorConfig(domain='binary_sensor',multiple=True)),
            vol.Required('state',default=old.get('state','on')):choices({'on':'On / open / detected','off':'Off / closed / clear'}),
            vol.Required('minutes',default=old.get('minutes',3)):number(1,1440),
            vol.Required('night_only',default=old.get('night_only',True)):selector.BooleanSelector(),
        }),errors=errors)
