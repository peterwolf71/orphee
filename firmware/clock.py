# Heure locale, synchro NTP, phase de lune, saison.
# L'horloge interne (RTC) est gardée en UTC. Époque MicroPython ESP32 = 2000-01-01.
import time
import machine
import settings

UNIX_2000 = 946684800
synced = False


def valid():
    return time.localtime()[0] >= 2024


def ntp_sync():
    global synced
    try:
        import ntptime
        ntptime.settime()
        synced = True
        return True
    except Exception as e:
        print("ntp:", e)
        return False


def set_unix(unix_ts):
    """Règle l'horloge depuis un horodatage Unix (UTC), ex. envoyé par le téléphone."""
    tm = time.localtime(int(unix_ts) - UNIX_2000)
    machine.RTC().datetime((tm[0], tm[1], tm[2], tm[6], tm[3], tm[4], tm[5], 0))


def _last_sunday(year, month):
    t = time.mktime((year, month, 31, 1, 0, 0, 0, 0))  # mars et octobre ont 31 jours
    wd = time.localtime(t)[6]  # 0 = lundi
    return t - ((wd + 1) % 7) * 86400


def utc_offset_s(t=None):
    s = settings.get()
    if t is None:
        t = time.time()
    off = int(s["tz_offset"]) * 60
    if s["dst_europe"]:
        y = time.localtime(t)[0]
        if _last_sunday(y, 3) <= t < _last_sunday(y, 10):
            off += 3600
    return off


def local():
    """(année, mois, jour, heure, minute, seconde, jour_semaine 0=lundi, jour_année)"""
    t = time.time()
    return time.localtime(t + utc_offset_s(t))


def moon_phase():
    """0 = nouvelle lune, 0.5 = pleine lune."""
    new_moon_2000 = 497640  # 2000-01-06 18:14 UTC
    days = (time.time() - new_moon_2000) / 86400
    return (days / 29.530588853) % 1.0


def season(lt, south=False):
    md = lt[1] * 100 + lt[2]
    if 320 <= md < 621:
        i = 0
    elif 621 <= md < 923:
        i = 1
    elif 923 <= md < 1221:
        i = 2
    else:
        i = 3
    if south:
        i = (i + 2) % 4
    return ("Printemps", "Ete", "Automne", "Hiver")[i]
