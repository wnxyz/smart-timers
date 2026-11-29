/* Smart Timers dashboard cards v0.2.2 | Smart Timers backend v0.1.0 | no external libraries. */
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const stamp = value => { const d = value ? new Date(value) : null; return d && Number.isFinite(d.getTime()) ? d.toLocaleString([], {weekday:'short',hour:'2-digit',minute:'2-digit'}) : 'Not scheduled'; };
const offline = s => !s || ['unavailable','unknown'].includes(s.state);
const isTimer = s => s?.entity_id?.startsWith('sensor.') && s.attributes?.smart_timers === true;
const modes = ['Auto','Temporary ON','Temporary OFF','Permanent ON','Permanent OFF','Paused'];
const styles = `<style>
:host{display:block;color:var(--primary-text-color)}ha-card{padding:16px;box-sizing:border-box}.head{display:flex;gap:12px;align-items:center}.head ha-icon{--mdc-icon-size:30px;color:var(--primary-color)}.name{font-size:1.12rem;font-weight:600}.muted{font-size:.85rem;color:var(--secondary-text-color)}.state{margin-left:auto;font-weight:600}.on{color:var(--success-color,#278653)}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:14px}button,select{font:inherit;color:var(--primary-text-color);border:1px solid var(--divider-color);border-radius:10px;background:var(--secondary-background-color);padding:10px;cursor:pointer}button:disabled,select:disabled{opacity:.5;cursor:default}button.active{border-color:var(--primary-color);color:var(--primary-color)}button ha-icon{display:block;margin:auto auto 4px;--mdc-icon-size:20px}.details{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:12px;font-size:.9rem}.row{display:flex;gap:10px;justify-content:space-between;align-items:center}.section{border-top:1px solid var(--divider-color);margin-top:12px;padding-top:12px}.error{color:var(--error-color,#b3261e);font-size:.85rem}.mode{width:100%;margin-top:12px}.tile{border:1px solid var(--divider-color);border-radius:12px;padding:12px;margin-top:12px}.window{padding:5px 0}.label{font-size:.85rem;color:var(--secondary-text-color)}input{font:inherit;width:100%;box-sizing:border-box;padding:10px;color:var(--primary-text-color);background:var(--card-background-color);border:1px solid var(--divider-color);border-radius:8px} .editor{padding:8px;display:grid;gap:10px} .editor select{width:100%}

.compact-layout{display:grid;gap:12px}.inline-layout{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}.compact-info{flex:1;min-width:0}.compact-label{display:flex;gap:7px;align-items:center;min-width:0}.compact-icon{--mdc-icon-size:22px;color:var(--secondary-text-color);flex:none}.name-link{background:none;border:0;padding:0;font-weight:600;text-align:left;overflow-wrap:anywhere;min-width:0;cursor:pointer}.name-link:focus-visible{outline:2px solid var(--primary-color)}.compact-status{display:flex;align-items:baseline;gap:7px;flex-wrap:wrap;font-size:.85rem;margin-top:4px}.when{color:var(--secondary-text-color)}.override .when{color:var(--warning-color,#d99036)}.off-state{color:var(--secondary-text-color)}.compact-controls{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:7px}.compact-controls button,.segments button,.compact-select{padding:8px;min-height:42px;font-size:.86rem;white-space:nowrap}.inline-layout .compact-controls{flex:none}.compact-select{width:auto;max-width:100%;margin:0;flex:none}.segments{display:flex;gap:3px;flex:none}.segments button{padding:7px}.group-title{font-weight:600;margin:14px 0 4px}.tile.small-tile{padding:10px;margin-top:8px}.editor input[type=checkbox]{width:auto}.editor label{display:block}.editor .muted{line-height:1.35}

/* Native-tile-inspired state icon, aligned with both lines of text. */
.timer-icon{width:40px;height:40px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;flex:0 0 40px;color:var(--state-inactive-color,var(--secondary-text-color));background:rgba(128,128,128,.18);background:color-mix(in srgb,currentColor 18%,transparent)}.timer-icon.is-on{color:var(--state-light-active-color,var(--state-active-color,#ffbf00));background:rgba(255,191,0,.20);background:color-mix(in srgb,currentColor 22%,transparent)}.timer-icon.is-unavailable{opacity:.55}.timer-icon ha-icon,.head .timer-icon ha-icon{--mdc-icon-size:24px;color:inherit;display:block}.compact-info{display:flex;align-items:center;gap:12px;min-width:0}.compact-text{flex:1;min-width:0}.compact-label{display:block}.compact-status{margin-top:2px}.inline-layout{gap:12px;flex-wrap:nowrap}.inline-layout .timer-icon{height:40px;width:40px;flex-basis:40px}.cycle-button{min-width:68px;min-height:44px;flex:none;padding:8px 10px;display:inline-flex;align-items:center;justify-content:center;gap:5px;font-size:.86rem;white-space:nowrap}.cycle-button ha-icon{--mdc-icon-size:17px;display:inline-block;margin:0}.cycle-button.override-mode{color:var(--warning-color,#d99036);border-color:var(--warning-color,#d99036)}.inline-layout:has(.segments),.inline-layout:has(.compact-controls){flex-wrap:wrap}.name-link{font-size:1rem;line-height:1.3}.compact-status{line-height:1.3}.compact-status:empty{display:none}
</style>`;
const formatPoint = p => !p ? '?' : p.kind==='fixed' ? String(p.time ?? '?').slice(0,5) : p.kind==='random' ? `${String(p.time ?? '?').slice(0,5)}–${String(p.latest ?? '?').slice(0,5)}` : p.kind==='duration' ? `${p.minutes} min after start` : `${p.kind==='earlier'||p.kind==='later' ? `${p.kind} of ${String(p.time ?? '?').slice(0,5)} / ${p.solar}` : p.kind}${p.offset ? ` ${p.offset>0?'+':''}${p.offset}m`:''}`;
// A remote status sensor retains the original entity references in its attributes.
// Only apply explicitly configured prefixes, and never fall back to a local entity.
const remotePrefix = (s, config) => {
  const objectId = (s.entity_id || '').split('.').slice(1).join('.');
  const prefixes = Array.isArray(config?.remote_prefixes) ? config.remote_prefixes : [];
  return prefixes.filter(p => typeof p === 'string' && p && objectId.startsWith(p)).sort((a,b)=>b.length-a.length)[0] || '';
};
const mappedEntity = (id, prefix) => {
  if (typeof id !== 'string' || !id.includes('.')) return '';
  const dot = id.indexOf('.');
  return id.slice(0,dot+1) + prefix + id.slice(dot+1);
};
// The real target state drives icon illumination, independently of the timer mode.
function targetIcon(target,config={}){
  const a=target?.attributes||{};
  return config.icon||a.icon||(target?.entity_id?.startsWith('light.')?'mdi:lightbulb':a.device_class==='outlet'?'mdi:power-socket-uk':'mdi:lamp');
}
function iconMarkup(target,available,config={}){
  if(config.show_icon===false)return '';
  return `<span class="timer-icon ${!available?'is-unavailable':target?.state==='on'?'is-on':'is-off'}" aria-hidden="true"><ha-icon icon="${esc(targetIcon(target,config))}"></ha-icon></span>`;
}
// Cycle through temporary modes, not permanent overrides. Non-cycle modes return to Auto.
const nextCycleMode=mode=>mode==='Auto'?'Temporary ON':mode==='Temporary ON'?'Temporary OFF':'Auto';
const shortMode=mode=>mode==='Temporary ON'?'On':mode==='Temporary OFF'?'Off':mode==='Auto'?'Auto':mode||'Mode';
function statusMarkup(s,hass,showWindows,config={}){
  const a=s.attributes; const prefix=remotePrefix(s,config); const target=hass.states[mappedEntity(a.target_entity,prefix)]; const mode=a.mode; const modeEntity=mappedEntity(a.mode_entity,prefix); const modeState=hass.states[modeEntity]; const unavailable=offline(s)||!target||!['on','off'].includes(target.state); const off=unavailable?'Unavailable':target.state.toUpperCase(); const enabled=Boolean(!unavailable && modeState && modes.includes(modeState.state));
  const controls=[['Temporary ON','mdi:timer-play-outline',`On · ${a.override_minutes}m`],['Temporary OFF','mdi:timer-off-outline',`Off · ${a.override_minutes}m`],['Auto','mdi:autorenew','Auto']];
  return `<div class="head">${iconMarkup(target,!unavailable,config)}<div><div class="name">${esc(a.timer_name)}${prefix?` <span class="muted">(${esc(prefix.replace(/_+$/g,''))})</span>`:''}</div><div class="muted">${esc(offline(s)?'Timer disconnected':s.state)} · ${esc(plural(a.window_count,"window"))}</div></div><div class="state ${off==='ON'?'on':''}">${esc(off)}</div></div><div class="grid">${controls.map(([m,i,label])=>`<button data-timer="${esc(s.entity_id)}" data-entity="${esc(modeEntity)}" data-mode="${esc(m)}" class="${m===mode?'active':''}" ${enabled?'':'disabled'}><ha-icon icon="${i}"></ha-icon>${esc(label)}</button>`).join('')}</div>
  <select aria-label="Timer mode" class="mode" data-timer="${esc(s.entity_id)}" data-entity="${esc(modeEntity)}" ${enabled?'':'disabled'}>${modes.map(m=>`<option ${m===mode?'selected':''}>${esc(m)}</option>`).join('')}</select>
  <div class="details"><div><div class="label">Next scheduled ON</div>${esc(stamp(a.next_on))}</div><div><div class="label">Next scheduled OFF</div>${esc(stamp(a.next_off))}</div>${a.override_until?`<div><div class="label">Override expires</div>${esc(stamp(a.override_until))}</div>`:''}</div>
  ${a.last_error?`<div class="section error">${esc(a.last_error)}</div>`:''}
  ${showWindows?`<div class="section"><div class="label">Schedule windows</div>${(Array.isArray(a.windows)?a.windows:[]).map(w=>`<div class="window"><strong>${esc(w.name)}</strong><div class="muted">${esc(formatPoint(w.start))} → ${esc(formatPoint(w.end))}${w.overnight?' (+1 day)':''}${w.enabled?'':' · Disabled'}</div></div>`).join('')||'<div class="muted">No windows configured</div>'}</div>`:''}`;
}
class Base extends HTMLElement{
  constructor(){super();this.attachShadow({mode:'open'});this._error='';this._busy=false;}
  set hass(h){this._hass=h;this.render();} get hass(){return this._hass;}
  setConfig(c){this._config={...c};this.render();}
  getCardSize(){return 4;}
  connectedCallback(){this.render();this._ticker=setInterval(()=>{this.shadowRoot.querySelectorAll('[data-countdown]').forEach(el=>{const t=Number(el.dataset.countdown);el.textContent=t>Date.now()?`(${remaining(t)})`:'(ending)';});},15000);}
  disconnectedCallback(){clearInterval(this._ticker);}
  wire(){
    this.shadowRoot.querySelectorAll('button[data-mode]').forEach(b=>b.onclick=()=>this.change(b.dataset.entity,b.dataset.mode,b.dataset.timer,b.dataset.toggle==='true',b.dataset.cycle==='true'));
    this.shadowRoot.querySelectorAll('select.mode').forEach(s=>s.onchange=()=>{if(s.value)this.change(s.dataset.entity,s.value,s.dataset.timer);});
    this.shadowRoot.querySelectorAll('[data-info]').forEach(b=>b.onclick=()=>this.dispatchEvent(new CustomEvent('hass-more-info',{detail:{entityId:b.dataset.info},bubbles:true,composed:true})));
  }
  async change(entity,mode,timer,toggle=false,cycle=false){
    if(this._busy||!entity||!modes.includes(mode)||!modes.includes(this.hass.states[entity]?.state))return;
    if(timer){const s=this.hass.states[timer];if(!isTimer(s))return;const v=viewModel(s,this.hass,this._config);if(!v.enabled||v.modeId!==entity)return;if(toggle)mode=v.state==='ON'?'Temporary OFF':'Temporary ON';if(cycle)mode=nextCycleMode(v.mode);}
    this._busy=true;this._error='';try{await this.hass.callService('select','select_option',{entity_id:entity,option:mode});}catch(e){this._error=e.message||String(e);}finally{this._busy=false;this.render();}
  }
  html(content){if(!this.shadowRoot)return;this.shadowRoot.innerHTML=styles+`<ha-card>${content}${this._error?`<p class="error">${esc(this._error)}</p>`:''}</ha-card>`;this.wire();}
}
class SmartTimerCard extends Base{
  static getConfigElement(){return document.createElement('smart-timer-card-editor');}
  static getStubConfig(hass){const s=Object.values(hass?.states||{}).find(isTimer);return {entity:s?.entity_id||'',show_windows:true};}
  render(){if(!this._config||!this.hass)return;const s=this.hass.states[this._config.entity];if(!isTimer(s)){this.html(`<div class="muted">${this._config.entity ? 'Timer unavailable or not connected' : 'Choose a Smart Timers status sensor in the card editor.'}</div>`);return;}this.html(statusMarkup(s,this.hass,this._config.show_windows!==false,this._config));}
}
class SmartTimersOverview extends Base{
  static getConfigElement(){return document.createElement('smart-timers-overview-editor');}
  static getStubConfig(){return {title:'Smart Timers',show_windows:false};}
  getCardSize(){return 6;}
  render(){
    if(!this._config||!this.hass)return;
    const c=this._config;
    let timers=Object.values(this.hass.states).filter(isTimer).sort((a,b)=>String(a.attributes.timer_name).localeCompare(String(b.attributes.timer_name)));
    if(Array.isArray(c.entities)&&c.entities.length)timers=timers.filter(s=>c.entities.includes(s.entity_id));
    if(c.overrides_only)timers=timers.filter(isOverride);
    const small=['compact','inline'].includes(c.layout),groups=new Map();
    for(const s of timers){const prefix=c.group_by_property?remotePrefix(s,c):'';if(!groups.has(prefix))groups.set(prefix,[]);groups.get(prefix).push(s);}
    const body=[...groups.entries()].sort(([a],[b])=>a.localeCompare(b)).map(([prefix,items])=>`${c.group_by_property?`<div class="group-title">${esc(c.property_names?.[prefix]||(prefix?prefix.replace(/_+$/g,'').replace(/_/g,' '):'Home'))}</div>`:''}${items.map(s=>`<div class="tile ${small?'small-tile':''}">${small?compactMarkup(s,this.hass,c,c.layout==='inline'):statusMarkup(s,this.hass,c.show_windows===true,c)}</div>`).join('')}`).join('');
    this.html(`<div class="name">${esc(c.title||'Smart Timers')}</div><div class="muted">${plural(timers.length,'timer')} · ${timers.filter(s=>s.attributes.mode==='Auto').length} automatic</div>${body||`<p class="muted">${c.overrides_only?'No active overrides':'No connected timers'}</p>`}`);
  }
}
// Compact display derives its state from the physical entity, not a prediction.
const plural=(n,word)=>`${n} ${word}${Number(n)===1?'':'s'}`;
const temporary=m=>typeof m==='string'&&m.startsWith('Temporary ');
const isOverride=s=>temporary(s.attributes.mode)||String(s.attributes.mode).startsWith('Permanent ')||Boolean(future(s.attributes.event_until));
function future(value,now=Date.now()) { const t=value?Date.parse(value):NaN;return Number.isFinite(t)&&t>now?t:null; }
function clockText(t,hass,config,now=Date.now()){
  const zone=config.time_zone||hass.config?.time_zone;
  let fmt;try{fmt=new Intl.DateTimeFormat('en-GB',{timeZone:zone,hour:'2-digit',minute:'2-digit',hourCycle:'h23'});}catch{fmt=new Intl.DateTimeFormat('en-GB',{hour:'2-digit',minute:'2-digit',hourCycle:'h23'});}
  const dateFmt=new Intl.DateTimeFormat('en-GB',{timeZone:fmt.resolvedOptions().timeZone,year:'numeric',month:'2-digit',day:'2-digit'});
  const day=dateFmt.format(t),today=dateFmt.format(now);
  if(day===today)return fmt.format(t);
  const dayLabel=new Intl.DateTimeFormat('en-GB',{timeZone:fmt.resolvedOptions().timeZone,weekday:'short',day:'numeric',month:'short'}).format(t);
  return `${dayLabel} ${fmt.format(t)}`;
}
function remaining(t,now=Date.now()){
  const m=Math.max(0,Math.ceil((t-now)/60000));return m>=1440?`${Math.floor(m/1440)}d ${Math.floor(m%1440/60)}h`:m>=60?`${Math.floor(m/60)}h ${m%60}m`:`${m}m`;
}
function viewModel(s,hass,config={},now=Date.now()){
  const a=s.attributes||{},prefix=remotePrefix(s,config),targetId=mappedEntity(a.target_entity,prefix),modeId=mappedEntity(a.mode_entity,prefix);
  const target=hass.states[targetId],modeState=hass.states[modeId];
  const available=!offline(s)&&['on','off'].includes(target?.state),state=available?target.state.toUpperCase():'Unavailable';
  const mode=modes.includes(modeState?.state)?modeState.state:a.mode;
  const enabled=available&&modeId.startsWith('select.')&&modes.includes(modeState?.state);
  const duration=Number(a.override_minutes)||120;
  let time=null,detail='',timeLabel='until',tone='';
  if(!available)detail='Not connected';
  else if(mode==='Paused')detail='Paused';
  else if(temporary(mode)) {tone='override';time=future(a.override_until,now);timeLabel='override until';detail=time?'':'Override ending';}
  else if(String(mode).startsWith('Permanent ')){tone='override';detail='Permanent override';}
  else if(mode==='Auto'){
    const event=future(a.event_until,now);
    if(event){tone='override';time=event;timeLabel='event until';}
    else if(a.desired_state&&a.desired_state!==target.state)detail='Waiting for device';
    else {time=future(state==='ON'?a.next_off:a.next_on,now);detail=time?'':'No upcoming change';}
  } else detail='Mode unknown';
  if(a.last_error&&available){time=null;detail='Device error';}
  return {a,prefix,target,targetId,modeId,available,state,mode,enabled,duration,time,detail,timeLabel,tone};
}
function compactMarkup(s,hass,config={},inline=false){
  const v=viewModel(s,hass,config),name=config.name||v.a.timer_name||s.entity_id;
  const showState=config.show_state!==false,showNext=config.show_next_change!==false,showIcon=config.show_icon!==false;
  const duration=v.duration%60===0?`${v.duration/60}h`:`${v.duration}m`;
  const disabled=v.enabled?'':'disabled';
  const attrs=`data-entity="${esc(v.modeId)}" data-timer="${esc(s.entity_id)}"`;
  const action=(mode,label,active=false,extra='')=>`<button ${attrs} data-mode="${esc(mode)}" class="${active?'active':''}" ${disabled} ${extra}>${esc(label)}</button>`;
  const toggle=v.state==='ON'?'Temporary OFF':'Temporary ON';
  const toggleLabel=v.state==='ON'?'Turn off':'Turn on';
  const pair=`<div class="compact-controls">${action(toggle,`${toggleLabel} · ${duration}`,false,'data-toggle="true"')}${action('Auto','Auto',v.mode==='Auto')}</div>`;
  const segmented=`<div class="segments" role="group" aria-label="Timer mode">${action('Temporary ON','On',v.mode==='Temporary ON')}${action('Temporary OFF','Off',v.mode==='Temporary OFF')}${action('Auto','Auto',v.mode==='Auto')}</div>`;
  const current=v.mode==='Auto'?'Auto':v.mode==='Temporary ON'?'On':v.mode==='Temporary OFF'?'Off':v.mode||'Mode';
  const dropdown=`<select class="mode compact-select" ${attrs} ${disabled} aria-label="Control ${esc(name)}"><option value="" selected>${esc(current)}</option><option value="Temporary ON">On · ${duration}</option><option value="Temporary OFF">Off · ${duration}</option><option value="Auto">Auto</option></select>`;
  const next=nextCycleMode(v.mode),currentLabel=shortMode(v.mode),nextLabel=shortMode(next);
  const cycle=`<button ${attrs} data-mode="${esc(next)}" data-cycle="true" class="cycle-button ${v.mode==='Auto'?'active':temporary(v.mode)||String(v.mode).startsWith('Permanent ')?'override-mode':''}" ${disabled} title="${esc(`Current: ${currentLabel}. Tap for ${nextLabel}${next==='Auto'?'':` (${duration})`}`)}" aria-label="${esc(`${name}: ${currentLabel}. Switch to ${nextLabel}`)}">${esc(currentLabel)}<ha-icon icon="mdi:autorenew" aria-hidden="true"></ha-icon></button>`;
  const control=inline?(config.control_mode==='segmented'?segmented:config.control_mode==='buttons'?pair:config.control_mode==='dropdown'?dropdown:cycle):pair;
  const timing=showNext?(v.time?`<span class="when">${esc(v.timeLabel)} ${esc(clockText(v.time,hass,config))}${config.show_countdown?` <span class="muted" data-countdown="${v.time}">(${esc(remaining(v.time))})</span>`:''}</span>`:`<span class="when">${esc(v.detail)}</span>`):'';
  return `<div class="compact-layout ${inline?'inline-layout':''}"><div class="compact-info">${showIcon?iconMarkup(v.target,v.available,config):''}<div class="compact-text"><div class="compact-label"><button class="name-link" data-info="${esc(s.entity_id)}" title="Timer details">${esc(name)}${v.prefix&&!config.group_by_property?` <span class="muted">(${esc(v.prefix.replace(/_+$/g,''))})</span>`:''}</button></div><div class="compact-status ${v.tone}">${showState?`<strong class="${v.state==='ON'?'on':v.state==='OFF'?'off-state':''}">${esc(v.state)}</strong>`:''}${timing}</div></div></div>${control}</div>${config.show_schedule===true?`<div class="section"><div class="label">Schedule windows</div>${(v.a.windows||[]).map(w=>`<div class="window"><strong>${esc(w.name)}</strong> <span class="muted">${esc(formatPoint(w.start))} → ${esc(formatPoint(w.end))}</span></div>`).join('')||'<div class="muted">No windows configured</div>'}</div>`:''}`;
}
class CompactBase extends Base{
  static getStubConfig(hass){return {entity:Object.values(hass?.states||{}).find(isTimer)?.entity_id||'',show_countdown:false};}
  getCardSize(){return this.tagName.toLowerCase()==='smart-timer-inline'?1:2;}
  getGridOptions(){return {columns:12,min_columns:6,rows:'auto'};}
  render(){if(!this._config||!this.hass)return;const s=this.hass.states[this._config.entity];if(!isTimer(s)){this.html('<div class="muted">Choose a connected Smart Timers status sensor.</div>');return;}this.html(compactMarkup(s,this.hass,this._config,this.tagName.toLowerCase()==='smart-timer-inline'));}
}
class SmartTimerCompact extends CompactBase{static getConfigElement(){return document.createElement('smart-timer-compact-editor');}}
class SmartTimerInline extends CompactBase{static getConfigElement(){return document.createElement('smart-timer-inline-editor');}}

class Editor extends HTMLElement{
  constructor(){super();this.attachShadow({mode:'open'});this._waitingForPicker=false;}
  connectedCallback(){this.render();this.preparePicker();}
  preparePicker(){
    if(customElements.get('ha-selector')||customElements.get('ha-icon-picker')||this._waitingForPicker)return;
    this._waitingForPicker=true;
    // Native components are lazy-loaded by HA. A built-in card editor loads ha-form/ha-selector.
    Promise.resolve().then(async()=>{
      if(typeof window.loadCardHelpers!=='function')return;
      const helpers=await window.loadCardHelpers();
      const card=await helpers.createCardElement({type:'tile',entity:'sun.sun'});
      await card.constructor.getConfigElement?.();
    }).catch(()=>{/* Manual entry remains available. */});
    const upgrade=()=>{if(this.isConnected&&!this.shadowRoot.activeElement&&this.shadowRoot.querySelector('#icon-field input'))this.mountIconPicker();};
    customElements.whenDefined('ha-selector').then(upgrade);
    customElements.whenDefined('ha-icon-picker').then(upgrade);
  }
  mountIconPicker(){
    const host=this.shadowRoot.querySelector('#icon-field');if(!host)return;
    const c=this._config,s=this._hass.states[c.entity];
    const target=s?this._hass.states[mappedEntity(s.attributes?.target_entity,remotePrefix(s,c))]:undefined;
    const inherited=targetIcon(target,{});
    const type=customElements.get('ha-selector')?'ha-selector':customElements.get('ha-icon-picker')?'ha-icon-picker':null;
    if(!type){this.preparePicker();return;}
    const picker=document.createElement(type);
    picker.hass=this._hass;picker.label='Icon (optional)';picker.required=false;
    picker.value=c.icon||'';
    picker.helper='Search icons, or clear to use the device icon.';
    picker.placeholder=inherited;
    if(type==='ha-selector')picker.selector={icon:{placeholder:inherited}};
    picker.addEventListener('value-changed',ev=>{
      ev.stopPropagation();
      const value=ev.detail?.value;
      if(value!=null&&typeof value!=='string')return;
      const icon=(value||'').trim();
      if(icon===(this._config.icon||''))return;
      this.emit({icon});
    });
    host.replaceChildren(picker);
  }
  setConfig(c){const same=this._config&&JSON.stringify(this._config)===JSON.stringify(c);this._config={...c};if(!same||!this.shadowRoot.querySelector('.editor'))this.render();}
  set hass(h){
    this._hass=h;
    // Do not destroy a live icon-search popover on every HA state update.
    const picker=this.shadowRoot.querySelector('ha-selector,ha-icon-picker');
    if(picker)picker.hass=h;
    const ids=JSON.stringify(Object.values(h.states||{}).filter(isTimer).map(s=>[s.entity_id,s.attributes.timer_name]));
    if(!this.shadowRoot.querySelector('.editor')||(!this.shadowRoot.activeElement&&ids!==this._sensorIds))this.render();
  }
  emit(change){this._config={...this._config,...change};this.dispatchEvent(new CustomEvent('config-changed',{detail:{config:this._config},bubbles:true,composed:true}));}
  render(){
    if(!this._config||!this._hass)return;
    const c=this._config,tag=this.tagName.toLowerCase(),overview=tag==='smart-timers-overview-editor',compact=tag==='smart-timer-compact-editor'||tag==='smart-timer-inline-editor',sensors=Object.values(this._hass.states).filter(isTimer);
    this._sensorIds=JSON.stringify(sensors.map(s=>[s.entity_id,s.attributes.timer_name]));
    const iconField=`<div id="icon-field"><label>Icon (optional)<input data-key="icon" placeholder="mdi:lamp" value="${esc(c.icon||'')}"></label><div class="muted">Enter an icon name, or leave blank to inherit. Search is available when HA loads its native selector.</div></div>`;
    const check=(key,label,def=false)=>`<label><input data-key="${key}" type="checkbox" ${(c[key]??def)?'checked':''}> ${label}</label>`;
    const input=(key,label,placeholder='')=>`<label>${label}<input data-key="${key}" placeholder="${placeholder}" value="${esc(c[key]||'')}"></label>`;
    const options=(key,label,values,def)=>`<label>${label}<select data-key="${key}">${values.map(([val,text])=>`<option value="${val}" ${(c[key]||def)===val?'selected':''}>${text}</option>`).join('')}</select></label>`;
    this.shadowRoot.innerHTML=styles+`<div class="editor">${overview?input('title','Title','Smart Timers'):`<label>Timer<select data-key="entity"><option value="">Select timer</option>${sensors.map(s=>`<option value="${esc(s.entity_id)}" ${c.entity===s.entity_id?'selected':''}>${esc(s.attributes.timer_name)} (${esc(s.entity_id)})</option>`).join('')}</select></label>`}
    ${overview?options('layout','Card layout',[['full','Full'],['compact','Compact'],['inline','Inline']],'full')+check('group_by_property','Group by property')+check('overrides_only','Only active overrides'):''}
    ${compact||overview?`${!overview?input('name','Display name (optional)'):''}${iconField}${check('show_icon','Show icon',true)}${check('show_state','Show actual state',true)}${check('show_next_change','Show next change',true)}${check('show_countdown','Show relative countdown')}${options('control_mode','Inline control style',[['cycle','Cycle Auto / On / Off'],['dropdown','Single mode menu'],['segmented','On / Off / Auto buttons'],['buttons','Toggle and Auto']],'cycle')}${check('show_schedule','Show schedule (compact and inline)')}`:''}
    ${!compact&&!overview?iconField:''}
    ${!compact?check('show_windows','Show schedule windows (full)',!overview):''}
    <label>Remote entity prefixes (comma separated)<input id="prefixes" placeholder="holiday_" value="${esc((Array.isArray(c.remote_prefixes)?c.remote_prefixes:[]).join(', '))}"></label><div class="muted">Leave blank for local-only dashboards. Use the exact remote prefix on the main HA. Reserve that prefix for imported entities only.</div></div>`;
    this.shadowRoot.querySelectorAll('[data-key]').forEach(el=>el.onchange=()=>this.emit({[el.dataset.key]:el.type==='checkbox'?el.checked:el.value}));
    this.mountIconPicker();
    const fallback=this.shadowRoot.querySelector('#icon-field input');
    if(fallback)fallback.addEventListener('blur',()=>{if(customElements.get('ha-selector')||customElements.get('ha-icon-picker'))this.mountIconPicker();},{once:true});
    const prefixes=this.shadowRoot.getElementById('prefixes');prefixes.onchange=()=>this.emit({remote_prefixes:[...new Set(prefixes.value.split(',').map(p=>p.trim()).filter(Boolean))]});
  }
}
for(const [tag,cls] of [['smart-timer-card',SmartTimerCard],['smart-timers-overview',SmartTimersOverview],['smart-timer-compact',SmartTimerCompact],['smart-timer-inline',SmartTimerInline],...['smart-timer-card','smart-timers-overview','smart-timer-compact','smart-timer-inline'].map(tag=>[tag+'-editor',class extends Editor{}])])if(!customElements.get(tag))customElements.define(tag,cls);
window.customCards=window.customCards||[];
for(const [type,name,description] of [['smart-timer-card','Smart Timer','Individual smart plug schedule and controls'],['smart-timers-overview','Smart Timers Overview','Automatically discover and control all timers'],['smart-timer-compact','Smart Timer Compact','Current state, next change, toggle and Auto'],['smart-timer-inline','Smart Timer Inline','One row with a cycling mode button']])if(!window.customCards.some(c=>c.type===type))window.customCards.push({type,name,description,preview:true});
