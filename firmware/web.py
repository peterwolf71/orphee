# Page web de réglage, servie par l'Orphée (Wi-Fi maison ou point d'accès).
import uasyncio as asyncio
import machine
import settings
import clock
import icons
import weather

on_save = None  # rappel appelé après enregistrement
on_off = None  # rappel appelé pour éteindre (ne revient pas)

DAYS = ("Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim")


def _unquote(s):
    s = s.replace("+", " ")
    out = bytearray()
    b = s.encode()
    i = 0
    while i < len(b):
        if b[i] == 37 and i + 2 < len(b):  # '%'
            out.append(int(b[i + 1:i + 3], 16))
            i += 3
        else:
            out.append(b[i])
            i += 1
    return out.decode()


def _parse_form(body):
    form = {}
    for part in body.split("&"):
        if "=" in part:
            k, v = part.split("=", 1)
            form[_unquote(k)] = _unquote(v)
    return form


def _esc(v):
    return (str(v).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def _birthdays_text(lst):
    return "\n".join("%s %02d/%02d" % (n, d, m) for n, d, m in lst)


def _parse_birthdays(txt):
    res = []
    for line in txt.replace("\r", "").split("\n"):
        line = line.strip()
        if not line:
            continue
        try:
            name, date = line.rsplit(" ", 1)
            d, m = date.split("/")[:2]
            res.append([name.strip(), int(d), int(m)])
        except Exception:
            pass
    return res


def _routine(txt):
    return [x.strip() for x in txt.split(",") if x.strip() in icons.ICONS][:6]


def _page(msg=""):
    s = settings.get()

    def inp(name, typ="text", extra=""):
        return '<input name="%s" type="%s" value="%s" %s>' % (name, typ, _esc(s[name]), extra)

    def chk(name, on):
        return '<input name="%s" type="checkbox" %s>' % (name, "checked" if on else "")

    wk = "".join('<label>%s%s</label> ' % (chk("wd%d" % i, i in s["weekend_days"]), d)
                 for i, d in enumerate(DAYS))
    picts = ", ".join("%s (%s)" % (k, v) for k, v in icons.ROUTINE_LABELS.items())
    return """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Orphée</title><style>
body{font-family:sans-serif;max-width:520px;margin:auto;padding:12px;background:#faf7f2;color:#222}
fieldset{border:1px solid #ccc;border-radius:8px;margin:10px 0}
label{display:block;margin:6px 0}input[type=text],input[type=number],input[type=password],textarea{width:100%%;box-sizing:border-box}
button{font-size:1.1em;padding:10px 20px}.msg{background:#dfd;padding:8px;border-radius:6px}
small{color:#666}</style></head><body>
<h1>Orphée</h1><p class="msg">%s</p>
<form method="post" action="/save">
<input type="hidden" name="epoch" id="ep">
<fieldset><legend>Enfant</legend><label>Prénom %s</label>
<label>Anniversaires (une ligne par personne : Prénom JJ/MM)
<textarea name="birthdays" rows="3">%s</textarea></label></fieldset>
<fieldset><legend>Horaires</legend>
<label>Semaine : coucher %s réveil %s</label>
<label>Week-end : coucher %s réveil %s</label>
<label>Jours de week-end : %s</label>
<small>Le coucher suit le jour du lendemain : le vendredi soir utilise l'horaire week-end.</small>
<label>%s Sieste de %s à %s</label>
<label>Lumière « tu peux te lever » pendant %s min</label>
<label>Routine du soir affichée %s min avant le coucher</label>
<label>Zone grise « bientôt dodo » sur l'horloge : %s min avant le coucher</label>
<label>Zone grise « bientôt réveil » : %s min avant le réveil</label></fieldset>
<fieldset><legend>Routines (pictos)</legend>
<label>Soir %s</label><label>Matin %s</label>
<small>Noms séparés par des virgules, 6 max : %s</small></fieldset>
<fieldset><legend>Veilleuse</legend>
<label>Nuit / sieste %s</label><label>Réveil %s</label><label>Routine du soir %s</label>
<label>Luminosité %s</label><label>%s LED inversée (anode commune)</label></fieldset>
<fieldset><legend>Wi-Fi et lieu</legend>
<label>Réseau %s</label><label>Mot de passe <input name="wifi_pass" type="password" placeholder="(inchangé)"></label>
<label>Décalage UTC en minutes %s <small>(rempli automatiquement avec la ville ; ex. France : 60)</small></label>
<label>%s Heure d'été européenne</label>
<label>Ville %s <small>(les coordonnées sont cherchées via Internet à l'enregistrement ; sans Internet, saisis-les ci-dessous)</small></label>
<label>Latitude %s</label><label>Longitude %s</label></fieldset>
<button>Enregistrer</button></form>
<form method="post" action="/off" onsubmit="return confirm('Éteindre l\\'Orphée ? Les réglages non enregistrés seront perdus.')">
<fieldset><legend>Éteindre</legend>
<p><small>Efface l'écran et coupe la veilleuse, avant de débrancher. Pour rallumer : débrancher puis rebrancher.</small></p>
<button>Éteindre</button></fieldset></form>
<script>
document.getElementById('ep').value=Math.floor(Date.now()/1000);
</script></body></html>""" % (
        _esc(msg),
        inp("name"),
        _esc(_birthdays_text(s["birthdays"])),
        inp("week_bed", "time"), inp("week_wake", "time"),
        inp("weekend_bed", "time"), inp("weekend_wake", "time"),
        wk,
        chk("siesta_on", s["siesta_on"]), inp("siesta_start", "time"), inp("siesta_end", "time"),
        inp("wake_minutes", "number", 'min="0" max="180"'),
        inp("routine_minutes", "number", 'min="0" max="180"'),
        inp("dusk_minutes", "number", 'min="0" max="240"'),
        inp("dawn_minutes", "number", 'min="0" max="240"'),
        '<input name="routine_evening" type="text" value="%s">' % _esc(",".join(s["routine_evening"])),
        '<input name="routine_morning" type="text" value="%s">' % _esc(",".join(s["routine_morning"])),
        _esc(picts),
        inp("color_night", "color"), inp("color_wake", "color"), inp("color_routine", "color"),
        inp("brightness", "range", 'min="1" max="100"'),
        chk("led_inverted", s["led_inverted"]),
        inp("wifi_ssid"),
        inp("tz_offset", "number"),
        chk("dst_europe", s["dst_europe"]),
        inp("city"),
        inp("lat", "number", 'step="0.001"'), inp("lon", "number", 'step="0.001"'),
    )


OFF_PAGE = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Orphée</title></head>
<body style="font-family:sans-serif;max-width:520px;margin:auto;padding:12px;background:#faf7f2;color:#222">
<h1>L'Orphée s'éteint</h1>
<p>Attends que l'écran soit tout blanc et ne clignote plus, puis débranche.</p>
<p>Pour rallumer : rebranche l'Orphée.</p></body></html>"""


def _apply(form):
    s = settings.get()
    new = {}
    for k in ("name", "week_bed", "week_wake", "weekend_bed", "weekend_wake",
              "siesta_start", "siesta_end", "color_night", "color_wake",
              "color_routine", "wifi_ssid", "city"):
        if k in form:
            new[k] = form[k].strip()
    for k in ("wake_minutes", "routine_minutes", "dusk_minutes", "dawn_minutes", "brightness", "tz_offset"):
        try:
            new[k] = int(form[k])
        except (KeyError, ValueError):
            pass
    for k in ("lat", "lon"):
        try:
            new[k] = float(form[k])
        except (KeyError, ValueError):
            pass
    for k in ("siesta_on", "led_inverted", "dst_europe"):
        new[k] = k in form
    new["weekend_days"] = [i for i in range(7) if ("wd%d" % i) in form]
    new["routine_evening"] = _routine(form.get("routine_evening", ""))
    new["routine_morning"] = _routine(form.get("routine_morning", ""))
    new["birthdays"] = _parse_birthdays(form.get("birthdays", ""))
    if form.get("wifi_pass"):
        new["wifi_pass"] = form["wifi_pass"]
    wifi_changed = (new.get("wifi_ssid", s["wifi_ssid"]) != s["wifi_ssid"]
                    or "wifi_pass" in new)
    old_geo = s.get("geo_city", "")
    city = new.get("city", "")
    if not city:
        new["geo_city"] = ""
    settings.save(new)
    if form.get("epoch") and not clock.synced:  # l'heure du téléphone, avant le calcul du fuseau
        try:
            clock.set_unix(int(form["epoch"]))
        except ValueError:
            pass
    note = ""
    if city and city != old_geo and not wifi_changed:
        try:
            r = weather.resolve_city(city)
            if r:
                settings.save(r[0])
                tz = r[0]["tz_offset"]
                note = " Ville trouvée : %s (fuseau UTC%+d h%s)." % (
                    r[1], tz // 60, "" if tz % 60 == 0 else "%02d" % (tz % 60))
            else:
                note = " Ville introuvable : vérifie l'orthographe."
        except Exception as e:
            print("geocode:", e)
            note = " Pas d'Internet : la ville et le fuseau seront cherchés plus tard."
    return wifi_changed, note


async def _handle(reader, writer):
    try:
        line = (await reader.readline()).decode()
        method, path = line.split(" ")[:2]
        length = 0
        while True:
            h = await reader.readline()
            if h in (b"\r\n", b""):
                break
            if h.lower().startswith(b"content-length:"):
                length = int(h[15:].strip())
        body = b""
        while len(body) < length:
            chunk = await reader.read(length - len(body))
            if not chunk:
                break
            body += chunk
        reboot = off = False
        if method == "POST" and path.startswith("/save"):
            reboot, note = _apply(_parse_form(body.decode()))
            msg = ("Enregistré. L'Orphée redémarre pour se connecter au Wi-Fi…"
                   if reboot else "Enregistré !" + note)
            if on_save:
                on_save()
        elif method == "POST" and path == "/off":
            off = True
        else:
            msg = ""
        html = (OFF_PAGE if off else _page(msg)).encode()
        await writer.awrite(b"HTTP/1.0 200 OK\r\nContent-Type: text/html; charset=utf-8\r\n"
                            b"Connection: close\r\n\r\n")
        for i in range(0, len(html), 1024):
            await writer.awrite(html[i:i + 1024])
        await writer.aclose()
        if reboot:
            await asyncio.sleep(2)
            machine.reset()
        if off and on_off:
            await asyncio.sleep(1)  # laisse partir la page avant de couper le Wi-Fi
            on_off()
    except Exception as e:
        print("web:", e)
        try:
            await writer.aclose()
        except Exception:
            pass


async def serve():
    await asyncio.start_server(_handle, "0.0.0.0", 80)
