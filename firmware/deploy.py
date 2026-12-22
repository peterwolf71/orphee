"""Copie l'application sur le réveil puis le redémarre.

Usage, depuis le PC (pip install pyserial) : python deploy.py COM4

Tout passe par une seule connexion : rouvrir le port redémarre l'ESP32 et
relance l'application.
"""
import base64
import os
import sys
import time

import serial

FILES = ("boot.py orphee.py face.py gfx.py icons.py weather.py web.py "
         "schedule.py settings.py clock.py epd.py led.py config.py").split()


def main(port):
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    s = serial.Serial()
    s.port, s.baudrate, s.timeout = port, 115200, 0.3
    s.dtr = s.rts = False
    s.open()

    # interrompre l'application, puis l'application d'origine
    for _ in range(30):
        s.write(b"\x03")
        time.sleep(0.3)
    s.read(4000)
    s.write(b"\x01")  # REPL brut
    time.sleep(0.5)
    if b"raw REPL" not in s.read(4000):
        sys.exit("Impossible d'atteindre le REPL : relance le script.")

    def run(code, wait=10):
        s.write(code.encode() + b"\x04")
        start, out = time.time(), b""
        while time.time() - start < wait:
            out += s.read(4000)
            if out.count(b"\x04") >= 2 and out.endswith(b">"):
                break
        if not out.startswith(b"OK") or out.split(b"\x04")[1]:
            sys.exit("Erreur sur le réveil : %r" % out[:300])

    run("import binascii")
    for name in FILES:
        with open(name, "rb") as f:
            data = f.read()
        run("f=open(%r,'wb')" % name)
        for i in range(0, len(data), 600):
            chunk = base64.b64encode(data[i:i + 600]).decode()
            run("f.write(binascii.a2b_base64(%r))" % chunk)
        run("f.close()")
        print("ok", name, len(data))
    s.write(b"import machine\r\nmachine.reset()\x04")
    time.sleep(1)
    s.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "COM4")
