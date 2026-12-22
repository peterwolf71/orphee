# Réglages persistants (fichier JSON dans la mémoire de l'Orphée).
import json
import config

DEFAULTS = {
    "name": "",
    "wifi_ssid": "",
    "wifi_pass": "",
    # fuseau : décalage en minutes par rapport à UTC, + heure d'été européenne
    "tz_offset": 60,
    "dst_europe": True,
    # position pour la météo (Paris par défaut)
    "city": "",  # ville saisie ; les coordonnées en sont déduites
    "geo_city": "",  # ville dont lat/lon ont été calculés
    "lat": 48.85,
    "lon": 2.35,
    # horaires : le réveil d'un jour suit sa règle ; le coucher du soir suit
    # la règle du lendemain (vendredi soir = règle week-end)
    "week_bed": "19:30",
    "week_wake": "07:00",
    "weekend_bed": "20:00",
    "weekend_wake": "07:30",
    "weekend_days": [5, 6],  # 0 = lundi
    "siesta_on": False,
    "siesta_start": "13:30",
    "siesta_end": "15:00",
    # veilleuse
    "color_night": "#ff4000",
    "color_wake": "#00ff20",
    "color_routine": "#ffa000",
    "brightness": 30,  # %
    "led_inverted": True,
    "wake_minutes": 30,  # durée de la lumière "tu peux te lever"
    # routines (noms de pictos, voir icons.py)
    "routine_minutes": 30,  # avant le coucher
    "dawn_minutes": 60,  # zone grise sur l'horloge avant le réveil (fin de nuit)
    "dusk_minutes": 60,  # zone grise sur l'horloge avant le coucher
    "routine_evening": ["bath", "brush", "book"],
    "routine_morning": ["shirt", "bowl", "brush"],
    # anniversaires : [[prénom, jour, mois], ...]
    "birthdays": [],
}

_data = None


def load():
    global _data
    _data = dict(DEFAULTS)
    try:
        with open(config.SETTINGS_FILE) as f:
            _data.update(json.load(f))
    except (OSError, ValueError):
        pass
    return _data


def get():
    return _data if _data is not None else load()


def save(new):
    global _data
    d = get()
    d.update(new)
    with open(config.SETTINGS_FILE, "w") as f:
        json.dump(d, f)
    _data = d


def hm(s):
    """'07:30' -> minutes depuis minuit."""
    try:
        h, m = s.split(":")
        return int(h) * 60 + int(m)
    except Exception:
        return 0


def color(s):
    """'#ff8000' -> (r, g, b)."""
    s = s.lstrip("#")
    try:
        return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    except Exception:
        return 0, 0, 0
