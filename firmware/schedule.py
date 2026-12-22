# Calcule le mode courant : nuit, sieste, réveil, routine du soir ou journée.
from settings import hm


def _rule(s, wd):
    if wd in s["weekend_days"]:
        return hm(s["weekend_bed"]), hm(s["weekend_wake"])
    return hm(s["week_bed"]), hm(s["week_wake"])


def compute(lt, s):
    """Renvoie {'mode', 'start', 'end', 'now'} en minutes (peuvent dépasser 0..1439).
    Le réveil d'un jour suit la règle de ce jour ; le coucher du soir suit la
    règle du lendemain."""
    now = lt[3] * 60 + lt[4]
    wd = lt[6]
    bed_prev, wake_today = _rule(s, wd)
    bed_tonight, wake_tomorrow = _rule(s, (wd + 1) % 7)
    wake_dur = int(s["wake_minutes"])
    routine_dur = int(s["routine_minutes"])

    if now < wake_today:
        st = ("night", bed_prev - 1440, wake_today)
    elif now >= bed_tonight:
        st = ("night", bed_tonight, wake_tomorrow + 1440)
    elif s["siesta_on"] and hm(s["siesta_start"]) <= now < hm(s["siesta_end"]):
        st = ("siesta", hm(s["siesta_start"]), hm(s["siesta_end"]))
    elif now < wake_today + wake_dur:
        st = ("wake", wake_today, wake_today + wake_dur)
    elif now >= bed_tonight - routine_dur:
        st = ("routine", bed_tonight - routine_dur, bed_tonight)
    else:
        st = ("day", wake_today, bed_tonight)
    # nuit à montrer sur l'horloge : celle en cours, ou la prochaine
    if now < wake_today:
        night = (bed_prev % 1440, wake_today)
    else:
        night = (bed_tonight, wake_tomorrow)
    siesta = (hm(s["siesta_start"]), hm(s["siesta_end"])) if s["siesta_on"] else None
    return {"mode": st[0], "start": st[1], "end": st[2], "now": now,
            "bed": bed_tonight, "dusk": int(s["dusk_minutes"]), "dawn": int(s["dawn_minutes"]), "night": night, "siesta": siesta}


def progress(st):
    span = st["end"] - st["start"]
    return (st["now"] - st["start"]) / span if span > 0 else 1.0


def remaining_text(minutes):
    if minutes < 60:
        return "%d min" % minutes
    return "%dh%02d" % (minutes // 60, minutes % 60)


def hhmm(minutes):
    minutes %= 1440
    return "%02d:%02d" % (minutes // 60, minutes % 60)
