"""Lectura local de SDL. No escribe en el dispositivo ni emula entradas."""
from i18n import tr
import math
from dataclasses import dataclass
import time
from sdl_identity import SDLIdentity

@dataclass
class Snapshot:
    key: int
    name: str
    guid: str
    axes: tuple
    buttons: tuple
    hats: tuple = ()
    identity: str | None = None

class SDLBackend:
    def __init__(self):
        import os
        os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
        os.environ.setdefault("SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS", "1")
        import pygame
        self.pg = pygame
        pygame.display.init()
        pygame.joystick.init()
        self.devices = {}
        self.identities = {}
        self.identity_reader = SDLIdentity()
        self.next_scan = 0

    def poll(self):
        pg = self.pg
        pg.event.pump()
        events = pg.event.get()
        for event in events:
            if event.type == pg.JOYDEVICEREMOVED:
                old = self.devices.pop(event.instance_id, None)
                self.identities.pop(event.instance_id,None)
                if old:
                    old.quit()
            if event.type in (pg.JOYDEVICEADDED, pg.JOYDEVICEREMOVED):
                self.next_scan = 0
        now = time.monotonic()
        if now >= self.next_scan:
            self.next_scan = now + 1
            for index in range(pg.joystick.get_count()):
                try:
                    j = pg.joystick.Joystick(index)
                    j.init()
                    key = j.get_instance_id()
                    self.devices.setdefault(key, j)
                    if key not in self.identities or self.identities[key] is None:
                        self.identities[key] = self.identity_reader.get(index,j.get_guid())
                except pg.error:
                    continue
        output = []
        for key, j in list(self.devices.items()):
            try:
                if not j.get_init():
                    self.devices.pop(key, None)
                    self.identities.pop(key,None)
                    continue
                axes = tuple(max(-1., min(1., j.get_axis(i))) for i in range(j.get_numaxes()))
                buttons = tuple(i + 1 for i in range(j.get_numbuttons()) if j.get_button(i))
                name=j.get_name()
                if "vjoy" in name.lower():
                    continue
                hats=tuple(j.get_hat(i) for i in range(j.get_numhats()))
                output.append(Snapshot(key, name, j.get_guid(), axes, buttons, hats, self.identities.get(key)))
            except pg.error:
                self.devices.pop(key, None)
                self.identities.pop(key,None)
                self.next_scan = 0
        return output

    def close(self):
        self.devices.clear()
        self.identities.clear()
        self.pg.joystick.quit()
        self.pg.display.quit()

class DemoBackend:
    """Simulación explícita: dos T.16000M ficticios, segundo con deriva en giro."""
    def __init__(self):
        self.start = time.monotonic()
        self.mode = "Reposo"
    def poll(self):
        t = time.monotonic() - self.start
        result = []
        for index in range(2):
            if self.mode == "Movimiento":
                x = math.sin(t * 1.7 + index)
                y = math.cos(t * 1.9 + index)
                z = math.sin(t * 2.2 + index)
            else:
                x, y, z = .001 * math.sin(t*23), -.002, .025 * index + .004 * math.sin(t*14)
            result.append(Snapshot(index, tr('T.16000M simulado {0}', index + 1), "SIMULADO",
                                   (x, y, z, math.sin(t*.2)), (1,) if self.mode == "Movimiento" else (), ((1,1),) if self.mode == "Movimiento" else ((0,0),)))
        return result
    def close(self):
        pass
