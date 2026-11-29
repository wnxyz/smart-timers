"""Pure scheduling engine; all comparisons use UTC instants."""
from datetime import date, datetime, time, timedelta, timezone
import hashlib

UTC = timezone.utc


def local_instant(day, value, tz, end=False):
    wall = datetime.combine(day, time.fromisoformat(value))
    # On a fall-back day, start at first occurrence, end at last occurrence.
    # On a spring-forward day, shift nonexistent times forward by the gap.
    candidate = wall.replace(tzinfo=tz, fold=int(end))
    a = wall.replace(tzinfo=tz, fold=0).astimezone(UTC)
    b = wall.replace(tzinfo=tz, fold=1).astimezone(UTC)
    if a.astimezone(tz).replace(tzinfo=None) != wall:
        return max(a, b)
    return candidate.astimezone(UTC)


def resolve(point, day, tz, solar, key, end=False, start=None):
    kind = point['kind']
    if kind == 'fixed':
        return local_instant(day, point['time'], tz, end)
    if kind in ('sunrise', 'sunset'):
        instant = solar(day, kind)
        return None if instant is None else instant.astimezone(UTC) + timedelta(minutes=point.get('offset', 0))
    if kind in ('earlier', 'later'):
        fixed = local_instant(day, point['time'], tz, end)
        sun = resolve({'kind': point['solar'], 'offset': point.get('offset', 0)}, day, tz, solar, key, end)
        return None if sun is None else (min if kind == 'earlier' else max)(fixed, sun)
    if kind == 'random':
        a = local_instant(day, point['time'], tz, end)
        b = local_instant(day, point['latest'], tz, end)
        if b < a:
            return None
        minutes = int((b-a).total_seconds() // 60)
        seed = hashlib.sha256(f'{key}:{day.isoformat()}'.encode()).digest()
        return a + timedelta(minutes=int.from_bytes(seed[:8], 'big') % (minutes+1))
    if kind == 'duration' and start is not None:
        return start + timedelta(minutes=point['minutes'])
    return None


def eligible(window, day):
    if not window.get('enabled', True) or day.weekday() not in window.get('days', list(range(7))):
        return False
    season = window.get('season')
    if not season:
        return True
    md = day.strftime('%m-%d')
    a, b = season
    return a <= md <= b if a <= b else md >= a or md <= b


def occurrence(window, day, tz, solar, seed):
    if not eligible(window, day):
        return None
    key = f"{seed}:{window['id']}"
    start = resolve(window['start'], day, tz, solar, key+':start')
    if start is None:
        return None
    end_day = day + timedelta(days=int(window.get('overnight', False)))
    end = resolve(window['end'], end_day, tz, solar, key+':end', True, start)
    if end is None or end <= start:
        return None
    return start, end


def timeline(windows, now, tz, solar, seed, horizon=8):
    """Merge overlapping/adjacent occurrences, including yesterday's windows."""
    day = now.astimezone(tz).date()
    spans = []
    for offset in range(-3, horizon+1):
        for window in windows:
            span = occurrence(window, day+timedelta(days=offset), tz, solar, seed)
            if span:
                spans.append(span)
    merged = []
    for a, b in sorted(spans):
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
        else:
            merged.append((a,b))
    return merged


def evaluate(windows, now, tz, solar, seed):
    now = now.astimezone(UTC)
    spans = timeline(windows, now, tz, solar, seed)
    active = any(a <= now < b for a,b in spans)
    # End at the lookahead boundary is not a known OFF if a merged continuous
    # schedule extends into the final lookahead day.
    cutoff = local_instant(now.astimezone(tz).date()+timedelta(days=8), '00:00', tz)
    next_on = next((a for a,b in spans if now < a < cutoff), None)
    next_off = next((b for a,b in spans if now < b < cutoff), None)
    return active, next_on, next_off


def desired_state(mode, active, event_active=False):
    if mode == 'Paused':
        return None
    if mode in ('Temporary ON', 'Permanent ON'):
        return True
    if mode in ('Temporary OFF', 'Permanent OFF'):
        return False
    return active or event_active
