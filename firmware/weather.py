# Météo du jour via Open-Meteo (gratuit, sans clé).
import socket
import json

HOST = "api.open-meteo.com"


def _get(path, use_tls, host=HOST):
    addr = socket.getaddrinfo(host, 443 if use_tls else 80)[0][-1]
    s = socket.socket()
    s.settimeout(10)
    try:
        s.connect(addr)
        if use_tls:
            import ssl
            s = ssl.wrap_socket(s, server_hostname=host)
        req = "GET %s HTTP/1.0\r\nHost: %s\r\nUser-Agent: orphee\r\n\r\n" % (path, host)
        s.write(req.encode())
        data = b""
        while True:
            chunk = s.read(1024)
            if not chunk:
                break
            data += chunk
    finally:
        s.close()
    head, _, body = data.partition(b"\r\n\r\n")
    if b" 200 " not in head.split(b"\r\n")[0]:
        raise OSError("HTTP " + head.split(b"\r\n")[0].decode())
    return json.loads(body)


def fetch(lat, lon):
    path = ("/v1/forecast?latitude=%.3f&longitude=%.3f"
            "&daily=weather_code,temperature_2m_max,temperature_2m_min"
            "&timezone=auto&forecast_days=1") % (lat, lon)
    try:
        j = _get(path, True)
    except Exception as e:
        print("meteo https:", e)
        j = _get(path, False)
    d = j["daily"]
    code = (d.get("weather_code") or d.get("weathercode"))[0]
    return {
        "code": code,
        "tmin": round(d["temperature_2m_min"][0]),
        "tmax": round(d["temperature_2m_max"][0]),
    }


GEO_HOST = "geocoding-api.open-meteo.com"


_SAFE = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.~"


def _quote(s):
    out = ""
    for b in s.encode():  # pas de str.isalnum() dans MicroPython
        out += chr(b) if b in _SAFE else "%%%02X" % b
    return out


def geocode(city):
    """Nom de ville -> (latitude, longitude, nom trouvé) ou None. Besoin d'Internet."""
    name = city.split(",")[0].strip()
    path = "/v1/search?name=%s&count=1&language=fr&format=json" % _quote(name)
    try:
        j = _get(path, True, GEO_HOST)
    except Exception as e:
        print("geo https:", e)
        j = _get(path, False, GEO_HOST)
    res = j.get("results")
    if not res:
        return None
    r = res[0]
    return r["latitude"], r["longitude"], r.get("name", name), r.get("timezone", "")


NO_DST = ("Europe/Moscow", "Europe/Istanbul", "Europe/Minsk", "Europe/Kaliningrad",
          "Europe/Samara", "Europe/Volgograd", "Europe/Kirov", "Europe/Simferopol",
          "Europe/Ulyanovsk", "Europe/Astrakhan", "Europe/Saratov")


def _zone(lat, lon, tzname):
    """(décalage standard UTC en minutes, heure d'été européenne ?)."""
    path = ("/v1/forecast?latitude=%.3f&longitude=%.3f"
            "&current=temperature_2m&timezone=auto") % (lat, lon)
    try:
        j = _get(path, True)
    except Exception as e:
        print("zone https:", e)
        j = _get(path, False)
    off = int(j["utc_offset_seconds"])  # décalage actuel (été compris)
    eu = tzname.startswith("Europe/") and tzname not in NO_DST
    if eu:
        import time
        import clock
        if not clock.valid():
            raise OSError("heure inconnue")
        t = time.time()
        y = time.localtime(t)[0]
        if clock._last_sunday(y, 3) <= t < clock._last_sunday(y, 10):
            off -= 3600  # on garde le décalage d'hiver : l'été est ajouté par clock
    return off // 60, eu


def resolve_city(city):
    """Ville -> ({lat, lon, geo_city, tz_offset, dst_europe}, nom) ou None si introuvable."""
    r = geocode(city)
    if not r:
        return None
    lat, lon, name, tzname = r
    tz, eu = _zone(lat, lon, tzname)
    return {"lat": round(lat, 3), "lon": round(lon, 3), "geo_city": city,
            "tz_offset": tz, "dst_europe": eu}, name


def describe(code):
    """Code WMO -> (picto, libellé)."""
    if code == 0:
        return "sun", "Soleil"
    if code in (1, 2):
        return "partly", "Eclaircies"
    if code == 3:
        return "cloud", "Nuageux"
    if code in (45, 48):
        return "fog", "Brouillard"
    if 71 <= code <= 77 or code in (85, 86):
        return "snow", "Neige"
    if code >= 95:
        return "storm", "Orage"
    return "rain", "Pluie"


COLD_MAX = 20  # tmax <= : bonnet
HOT_MAX = 28   # tmax >= (et ciel dégagé) : lunettes de soleil


def advice(wx):
    """Conseil en picto pour l'enfant : parapluie, bonnet, lunettes de soleil ou None."""
    name, _ = describe(wx["code"])
    if name in ("rain", "storm"):
        return "umbrella"
    if name == "snow" or wx["tmax"] <= COLD_MAX:
        return "beanie"
    if wx["tmax"] >= HOT_MAX and name in ("sun", "partly"):
        return "shades"
    return None
