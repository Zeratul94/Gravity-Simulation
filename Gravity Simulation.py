import pygame as pg
from mpmath import *

big_G = mpf("6.67430e-11")

class Vec2:
    def __init__(self, x, y):
        self.x = mpf(x)
        self.y = mpf(y)
    
    def dot(self, other) -> mpf:
        return(self.x*other.x + self.y*other.y)
    
    def __add__(self, other):
        """Overrides the + operator for vector addition."""
        if isinstance(other, Vec2):
            return Vec2(self.x + other.x, self.y + other.y)
        else:
            raise TypeError("Operand must be a Vec2")
    def __sub__(self, other):
        """Overrides the + operator for vector addition."""
        if isinstance(other, Vec2):
            return Vec2(self.x - other.x, self.y - other.y)
        else:
            raise TypeError("Operand must be a Vec2")
    def __mul__(self, other) -> mpf:
        """Overrides the + operator for vector addition."""
        if isinstance(other, Vec2):
            return self.dot(other)
        return Vec2(self.x * other, self.y * other)
    def __truediv__(self, other):
        if isinstance(other, Vec2):
            return Vec2(self.x / other.x, self.y / other.y)
        return Vec2(self.x / other, self.y / other)
    
    @classmethod
    def zero(cls):
        return cls(0, 0)

class GravBody(object):
    def __init__(self, mass, position: Vec2, velocity: Vec2, color=(255, 0, 0)):
        self.mass = mpf(mass)
        self.position = position
        self.velocity = velocity
        self.acceleration = Vec2.zero()
        self.color = color
    
    def update_accel(self, scope: list):
        self.acceleration = Vec2.zero()
        for body in scope:
            if body != self:
                dist_squared = (body.position.x - self.position.x)**2 + (body.position.y - self.position.y)**2
                if dist_squared >= 0.1:
                    new_accel_mag = (big_G * body.mass)/dist_squared
                    new_accel_dir = (body.position - self.position)/sqrt(dist_squared)
                    self.acceleration += new_accel_dir * new_accel_mag
    
    def draw(self, screen):
        pg.draw.circle(screen, self.color, pos_to_screen_coord(self.position), mass_to_px_radius(self.mass))

screenctr = (400, 300)
zoom_factor = mpf("100000000")
panning = False
def pos_to_screen_coord(pos: Vec2) -> tuple[int, int]:
    return (int(screenctr[0] + pos.x/(6*zoom_factor)), int(screenctr[1] - pos.y/(6*zoom_factor)))

def mass_to_px_radius(mass: mpf) -> int:
    return int(((mass/4)**(1/3))/(zoom_factor/10)) if log10(mass) <= 27 else int((mass/4)**(1/3)/zoom_factor)

timestep_Hz: int = 60
display_fps: int = 30
timesteps_per_frame: float = float(timestep_Hz)/float(display_fps)
dt: float = mpf(10000.0)#/timestep_Hz)

pg.init()
pg.display.set_caption("Gravity!")

sun = GravBody("1.989e30", Vec2.zero(), Vec2.zero(), color=(255, 255, 0)) # 1.989e30 kg, treat as stationary and at origin since we're simulating a solar system.
earth = GravBody("5.97e24", Vec2("150e9", 0), Vec2(0, "30e3"), color=(0, 0, 255)) # 5.97e24 kg, 150 million km from the sun, 30 km/s tangential speed
moon = GravBody("7.34767309e22", Vec2("384400e3", 0) + earth.position, Vec2(0, "1.02e3") + earth.velocity, color=(180, 180, 180))
venus = GravBody("4.867e24", Vec2("108e9", 0), Vec2(0, "35e3"), color=(90, 255, 0)) # 5.97e24 kg, 150 million km from the sun, 30 km/s tangential speed

bodies: list[GravBody] = [sun, earth, venus]#, moon]
earth_positions = []

screen = pg.display.set_mode((800, 600), pg.RESIZABLE)
clock = pg.time.Clock()
timesteps_elapsed: int = 0
running: bool = True
while running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False
        elif event.type == pg.VIDEORESIZE:
            screenctr = (event.w // 2, event.h // 2)
        # TODO: make zooming center on cursor
        elif event.type == pg.MOUSEWHEEL:
            adjusted_zoom_delta = (-101 - 10*event.precise_y + sqrt((10*event.precise_y)**2-(1980*event.precise_y) + 101**2))/(-20)
            zoom_factor -= adjusted_zoom_delta*10000000
        elif event.type == pg.MOUSEBUTTONDOWN:
            if event.button == 2:
                panning = True
        elif event.type == pg.MOUSEBUTTONUP:
            if event.button ==2:
                panning = False
        elif event.type == pg.MOUSEMOTION and panning:
            screenctr = (screenctr[0] + event.rel[0], screenctr[1] + event.rel[1])
        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_ESCAPE:
                running = False
    
    #earth_positions.append(earth.position)
    for body in bodies:
        body.update_accel(bodies)
    for body in bodies:
        body.velocity += body.acceleration * dt
    for body in bodies:
        body.position += body.velocity * dt
    
    for body in bodies:
        body.position -= sun.position

    # Timestep and screen flip
    clock.tick(timestep_Hz)
    timesteps_elapsed+=1
    if timesteps_elapsed >= timesteps_per_frame:
        timesteps_elapsed -= int(timesteps_per_frame)
        screen.fill((0, 0, 0))
        #earth_screenposes = [pos_to_screen_coord(pos) for pos in earth_positions]
        #pg.draw.lines(screen, earth.color, False, earth_screenposes, 3)
        pg.draw.circle(screen, venus.color, pos_to_screen_coord(Vec2("1e6", 0)), 10)
        for body in bodies:
            body.draw(screen)
        pg.display.flip()

pg.quit()