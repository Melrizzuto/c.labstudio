"""Mappa della Calabria disegnata in SVG, nello stile del brand (filetti oro, carta, rombo di liquirizia su Rossano).
Coordinate della costa approssimate (lon, lat): è un'illustrazione, non una carta geografica."""
import math

COSTA = [(15.78, 39.90), (15.79, 39.81), (15.94, 39.52), (16.04, 39.36), (16.08, 39.13), (16.20, 38.88), (16.16, 38.73),
         (15.90, 38.68), (15.83, 38.62), (15.90, 38.42), (15.72, 38.25), (15.65, 38.11), (15.75, 37.92), (16.06, 37.92),
         (16.15, 38.09), (16.26, 38.24), (16.40, 38.32), (16.57, 38.45), (16.55, 38.69), (16.62, 38.82), (16.86, 38.94),
         (17.02, 38.91), (17.10, 38.92), (17.20, 39.03), (17.13, 39.08), (17.16, 39.40), (17.13, 39.37), (17.05, 39.40),
         (16.95, 39.50), (16.67, 39.63), (16.55, 39.65), (16.48, 39.75), (16.53, 39.87), (16.58, 40.11), (16.20, 39.97),
         (15.98, 39.95), (15.78, 39.90)]
IONIA = COSTA[15:34]                      # da Capo Spartivento a Rocca Imperiale: la costa ionica
ROSSANO = (16.63, 39.60)
K = 300; LON0, LAT0 = 15.45, 40.25; CX = math.cos(math.radians(39))
W, H = 560, 760
def xy(p): return ((p[0] - LON0) * K * CX + 40, (LAT0 - p[1]) * K + 40)
def path(pts, close=True):
    s = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in map(xy, pts)); return s + (' Z' if close else '')

def svg(ink='#1A1513', oro='#B8893A', terra='#F3EBDD', mare='#52B8A2', label=True):
    rx, ry = xy(ROSSANO)
    sila = xy((16.55, 39.30)); asp = xy((16.10, 38.25))
    rombo = f'M{rx:.1f},{ry - 15:.1f} L{rx + 11:.1f},{ry:.1f} L{rx:.1f},{ry + 15:.1f} L{rx - 11:.1f},{ry:.1f} Z'
    t = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="La Calabria: la costa ionica e Rossano">',
         f'<path d="{path(COSTA)}" fill="{terra}" stroke="{oro}" stroke-width="1.6"/>',
         f'<path d="{path(COSTA)}" fill="none" stroke="{oro}" stroke-width=".7" transform="translate(5 5)" opacity=".55"/>',
         f'<path d="{path(IONIA, False)}" fill="none" stroke="{ink}" stroke-width="4" stroke-dasharray="1 9" stroke-linecap="round"/>',
         # la Sila e l'Aspromonte, come colline a tratteggio
         ''.join(f'<path d="M{x - 26 + i * 13:.1f},{y + 6:.1f} q 6.5,-12 13,0" fill="none" stroke="{oro}" stroke-width="1.3"/>' for (x, y) in (sila, asp) for i in range(4)),
         f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="30" fill="none" stroke="{oro}" stroke-width="1" stroke-dasharray="2 5"/>',
         f'<path d="{rombo}" fill="{ink}" stroke="{oro}" stroke-width="1.5"/>']
    if label:
        f1 = "font-family:Bodoni,serif;font-weight:900"; f2 = "font-family:Caslon,Georgia,serif;font-style:italic"; f3 = "font-family:Bodoni,serif;font-weight:700;letter-spacing:.28em"
        t += [f'<text x="{rx + 30:.1f}" y="{ry - 40:.1f}" style="{f1};font-size:26px" fill="{ink}">Rossano</text>',
              f'<text x="{rx + 30:.1f}" y="{ry - 18:.1f}" style="{f2};font-size:16px" fill="{ink}">Contrada Amarelli, dal 1731</text>',
              f'<text x="{xy((16.95, 38.15))[0]:.1f}" y="{xy((16.95, 38.15))[1]:.1f}" style="{f3};font-size:12px" fill="{oro}">MAR IONIO</text>',
              f'<text x="{xy((15.42, 38.95))[0]:.1f}" y="{xy((15.42, 38.95))[1]:.1f}" style="{f3};font-size:12px" fill="{oro}">MAR TIRRENO</text>',
              f'<text x="{sila[0] - 18:.1f}" y="{sila[1] + 26:.1f}" style="{f2};font-size:14px" fill="{ink}">Sila</text>',
              f'<text x="{asp[0] - 38:.1f}" y="{asp[1] + 26:.1f}" style="{f2};font-size:14px" fill="{ink}">Aspromonte</text>',
              f'<text x="{xy((16.95, 38.75))[0]:.1f}" y="{xy((16.95, 38.75))[1] + 34:.1f}" style="{f2};font-size:15px" fill="{ink}">la costa ionica,</text>',
              f'<text x="{xy((16.95, 38.75))[0]:.1f}" y="{xy((16.95, 38.75))[1] + 54:.1f}" style="{f2};font-size:15px" fill="{ink}">dove cresce la radice</text>']
    t.append('</svg>')
    return '\n'.join(t)

if __name__ == '__main__':
    open('/tmp/mappa.svg', 'w').write(svg())
