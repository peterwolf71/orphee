# Orphée - réveil pour enfant à écran e-ink. Programme principal (lancé par boot.py).
# Écran pensé pour un enfant de 5 ans : pas de chiffres, une horloge ronde 24 h
# (nuit noire étoilée / jour blanc), une mascotte et des pictos de routine.
import gc
import time
import network
import ubinascii
import uasyncio as asyncio

import config
import settings
import clock
import schedule
import weather
import web
import gfx
import face
import epd
from led import Led

REFRESH_MIN = 15  # l'aiguille avance par quart d'heure : 1 rafraîchissement / 15 min
INFO_MS = 60 * 1000  # infos parents affichées 1 min après le branchement

S = settings.load()
display = epd.create()
led = Led(S["led_inverted"])
BOOT_MS = time.ticks_ms()

state = {
    "ap": False, "essid": "", "ip": None, "weather": None,
    "dirty": True, "full": True,
    "key": None, "mode": None,
}


# ---------- réseau ----------
def start_ap():
    ap = network.WLAN(network.AP_IF)
    ap.active(True)
    mac = ubinascii.hexlify(ap.config("mac")).decode()[-4:].upper()
    essid = "Orphee-" + mac
    ap.config(essid=essid, password=config.AP_PASSWORD,
              authmode=getattr(network, "AUTH_WPA2_PSK", 3))
    state.update(ap=True, essid=essid, ip=ap.ifconfig()[0])


def connect():
    s = settings.get()
    if not s["wifi_ssid"]:
        start_ap()
        return
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    try:
        sta.config(dhcp_hostname="orphee")  # nom visible dans la box
    except Exception:
        pass
    sta.connect(s["wifi_ssid"], s["wifi_pass"])
    for _ in range(30):
        if sta.isconnected():
            state.update(ap=False, ip=sta.ifconfig()[0])
            return
        time.sleep_ms(500)
    sta.active(False)
    start_ap()


def online():
    return not state["ap"] and network.WLAN(network.STA_IF).isconnected()


# ---------- dessin ----------
def icon_row(fb, names, y, scale=2, gap=8):
    names = names[:3]
    if not names:
        return
    size = 16 * scale
    w = len(names) * size + (len(names) - 1) * gap
    x = (128 - w) // 2
    for n in names:
        gfx.icon(fb, n, x, y, scale)
        x += size + gap


def draw_setup(fb):
    face.mascot(fb, 64, 40, "happy")
    y = 84
    for line in ("Pour me regler,", "connecte-toi", "au Wi-Fi :", "",
                 state["essid"], "", "mot de passe :", config.AP_PASSWORD, "",
                 "puis ouvre", "http://", state["ip"] or "192.168.4.1"):
        gfx.ctext(fb, line, y, 1)
        y += 12


def draw_info(fb, top):
    """Écran pour les parents (1 min après le branchement)."""
    s = settings.get()
    lt = clock.local()
    y = top
    gfx.ctext(fb, "%02d:%02d" % (lt[3], lt[4]), y, 2)
    y += 22
    if state["ap"]:
        lines = ("Wi-Fi " + state["essid"], "mdp " + config.AP_PASSWORD)
    else:
        lines = (s["wifi_ssid"],)
    for line in lines + ("http://", state["ip"] or "-"):
        gfx.ctext(fb, line, y, 1)
        y += 12
    wx = state["weather"]
    if wx:
        gfx.ctext(fb, "%d/%d C" % (wx["tmin"], wx["tmax"]), y, 1)


def info_active():
    """Pas de bouton : l'écran parents s'affiche juste après le branchement."""
    return time.ticks_diff(time.ticks_ms(), BOOT_MS) < INFO_MS


def birthday_name(lt):
    for n, d, m in settings.get()["birthdays"]:
        if d == lt[2] and m == lt[1]:
            return n
    return None


def render():
    fb = display
    fb.fill(gfx.WHITE)
    if not clock.valid():
        draw_setup(fb)
        return None
    s = settings.get()
    lt = clock.local()
    st = schedule.compute(lt, s)
    mode = st["mode"]
    now = st["now"] - st["now"] % REFRESH_MIN

    face.dial(fb, 64, 63, 57, now, st["night"], st["siesta"], st["dusk"], st["dawn"])

    if info_active():
        draw_info(fb, 132)
        return st

    if mode in ("night", "siesta"):
        face.sleep_scene(fb, 110)
        return st

    bday = birthday_name(lt)
    mood = {"routine": "tired",
            "wake": "joy"}.get(mode, "happy")
    if mood == "happy" and (st["now"] // REFRESH_MIN) % 3 == 1:
        mood = "wink"  # clin d'œil un quart d'heure sur trois en journée
    face.mascot(fb, 36, 174, mood, party=bday is not None)

    # à droite de la mascotte : ce qui se passe
    if mode == "wake":
        gfx.icon(fb, "sun", 78, 146, 3)
    elif mode == "routine":
        gfx.icon(fb, "bed", 78, 152, 3)
    else:
        wx = state["weather"]
        if wx:
            name, _ = weather.describe(wx["code"])
            gfx.icon(fb, name, 80, 134, 2)
            adv = weather.advice(wx)
            if adv:
                gfx.icon(fb, adv, 80, 180, 2)
        elif bday:
            gfx.icon(fb, "cake", 80, 146, 2)

    # en bas : la routine en pictos, ou le prénom
    if mode == "routine":
        icon_row(fb, s["routine_evening"], 214)
    elif mode == "wake":
        icon_row(fb, s["routine_morning"], 214)
    else:
        name = bday or s["name"]
        if name:
            gfx.ctext(fb, name, 224, 2)
    return st


def update_led(st):
    s = settings.get()
    led.inverted = s["led_inverted"]
    mode = st["mode"] if st else None
    key = {"night": "color_night", "siesta": "color_night",
           "wake": "color_wake", "routine": "color_routine"}.get(mode)
    if key:
        led.set(settings.color(s[key]), int(s["brightness"]))
    else:
        led.off()


def _view_key():
    """Change seulement quand l'écran doit vraiment changer."""
    if not clock.valid():
        return ("setup", state["essid"])
    lt = clock.local()
    st = schedule.compute(lt, settings.get())
    return (st["now"] // REFRESH_MIN, st["mode"], info_active(),
            lt[2], state["weather"] is not None)


# ---------- tâches ----------
async def display_task():
    while True:
        key = _view_key()
        if state["dirty"] or key != state["key"]:
            st = render()
            mode = st["mode"] if st else None
            # rafraîchissement complet (clignotant) seulement au réveil
            # et en début de journée, pour effacer la rémanence
            full = state["full"] or (mode != state["mode"] and mode in ("wake", "day"))
            t0 = time.ticks_ms()
            display.show(full=full)
            print("ecran", key, "complet" if full else "partiel",
                  time.ticks_diff(time.ticks_ms(), t0), "ms")
            update_led(st)
            state.update(dirty=False, full=False, key=key, mode=mode)
            gc.collect()
        await asyncio.sleep(2)


async def net_task():
    last_ntp = last_wx = -100000
    last_geo = -100000
    while True:
        if online():
            now = time.time()
            if not clock.synced or now - last_ntp > 6 * 3600:
                if clock.ntp_sync():
                    last_ntp = time.time()
                    state["dirty"] = True
            s = settings.get()
            if s["city"] != s["geo_city"] and clock.valid() and now - last_geo > 300:
                last_geo = now
                try:
                    r = weather.resolve_city(s["city"]) if s["city"] else None
                    if r:
                        settings.save(r[0])
                        state["weather"] = None
                        state["dirty"] = True
                except Exception as e:
                    print("geocode:", e)
            if clock.valid() and (state["weather"] is None or now - last_wx > 3 * 3600):
                s = settings.get()
                try:
                    state["weather"] = weather.fetch(s["lat"], s["lon"])
                    last_wx = time.time()
                except Exception as e:
                    print("meteo:", e)
                    last_wx = now - 3 * 3600 + 300  # réessai dans 5 min
                gc.collect()
        await asyncio.sleep(30)


def _saved():
    state["weather"] = None  # le lieu a pu changer
    state["dirty"] = True
    state["full"] = True


def power_off():
    """Écran blanc, veilleuse éteinte, puis attente sans fin : l'e-ink garde sa
    dernière image hors tension, il faut l'effacer avant de débrancher.
    Pas de veille profonde : les broches n'y sont plus pilotées et la LED se
    rallume. L'Orphée redémarre au rebranchement."""
    levels = led.shutdown()
    for itf in (network.STA_IF, network.AP_IF):
        network.WLAN(itf).active(False)
    display.fill(gfx.WHITE)
    display.show(full=True)
    display.sleep()
    print("eteint, broches LED", levels)
    while True:
        time.sleep(1)


async def run():
    web.on_save = _saved
    web.on_off = power_off
    asyncio.create_task(display_task())
    asyncio.create_task(net_task())
    await web.serve()
    while True:
        await asyncio.sleep(3600)


def main():
    render()
    display.show(full=True)
    connect()
    state["dirty"] = True
    state["full"] = True
    asyncio.run(run())


main()
