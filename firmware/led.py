# Veilleuse RGB en PWM.
from machine import Pin, PWM
import config


class Led:
    def __init__(self, inverted=True):
        self.inverted = inverted
        off = 1023 if inverted else 0
        self.pwm = [PWM(Pin(p), freq=1000, duty=off)
                    for p in (config.LED_R, config.LED_G, config.LED_B)]
        self.current = None

    def set(self, rgb, brightness=100):
        key = (rgb, brightness, self.inverted)
        if key == self.current:
            return
        self.current = key
        for p, v in zip(self.pwm, rgb):
            d = int(v * 1023 * brightness // (255 * 100))
            p.duty(1023 - d if self.inverted else d)

    def off(self):
        self.set((0, 0, 0), 0)
