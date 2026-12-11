"""White House hall plan, drawn to scale from the organiser's layout (white_house_07, Dec 2026).
Hall 49.5 x 19.5 m. 24 Standard booths (3 x 3 m) on the two long walls, 6 Prime booths (6 x 6 m)
down the centre, stage at the far end, food and drinks beside it.
Writes plan30_en.svg / plan30_th.svg and plan30_layout.json (hotspots, % of the image) next to this file.
Render the SVGs to property/assets/v5/plan30-{en,th}.webp at 1820 x 720 (see README).
Usage: python3 -I plan30.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
W, H, S, OX, OY = 1820, 720, 32.0, 150.0, 48.0
L, D = 49.5, 19.5

def X(m): return OX + m * S
def Y(m): return OY + (D - m) * S          # model y runs south (0) to north (19.5); the plan puts north on top

# (label, x0, y0, width, depth) in metres, x from the entrance wall, y from the south wall
north = [('WH%02d' % (i + 1), 2.5 + 3 * i) for i in range(11)] + [('WH13', 38.0), ('WH14', 41.0)]
south = [('WH%02d' % (31 - i), 2.5 + 3 * i) for i in range(8)] + [('WH22', 29.4), ('WH21', 32.4), ('WH20', 35.4)]
std = [(n, x, 14.5, 3, 3, 'N') for n, x in north] + [(n, x, 1.7, 3, 3, 'S') for n, x in south]
prime = [('P%d' % (i + 1), 1.5 + 6.25 * i, 6.6, 6, 5.95) for i in range(6)]
stage = (45.3, 7.6, 4.0, 7.0)
fnb = (40.4, 1.65, 3.0, 5.85)
seats = [(40.6 + r * 1.0, 9.1 + c * 0.75) for r in range(3) for c in range(6)]

T = {
 'en': dict(title='Plan of the White House hall', desc='24 Standard booths of 3 by 3 metres along the two long walls, 6 Prime booths of 6 by 6 metres down the centre, the stage at the far end and food and drinks beside it. Entrance on the short side.',
            entrance='Entrance', stage='Stage', fnb='Food & drinks', seats='Seating', std='Standard 3 × 3 m', prime='Prime 6 × 6 m', scale='10 m'),
 'th': dict(title='ผังฮอลล์ White House', desc='บูธ Standard ขนาด 3 × 3 เมตร 24 บูธตามผนังยาวสองฝั่ง บูธ Prime ขนาด 6 × 6 เมตร 6 บูธกลางฮอลล์ เวทีอยู่ท้ายฮอลล์ และจุดอาหารเครื่องดื่มอยู่ข้างเวที ทางเข้าอยู่ด้านสั้น',
            entrance='ทางเข้า', stage='เวที', fnb='อาหารและเครื่องดื่ม', seats='ที่นั่ง', std='Standard 3 × 3 ม.', prime='Prime 6 × 6 ม.', scale='10 ม.'),
}
INK, TEAL, BRASS, LINE, SAND = '#10272B', '#1F5C58', '#A27B3A', '#CBD3CE', '#E9DCBC'

def rect(x0, y0, w, d, **a):
    at = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in a.items())
    return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" %s/>' % (X(x0), Y(y0 + d), w * S, d * S, at)

def svg(lang):
    t = T[lang]; o = []
    font = "Anuphan, 'IBM Plex Sans Thai', system-ui, sans-serif"
    o.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" font-family="%s"><title>%s</title><desc>%s</desc>' % (W, H, W, H, font, t['title'], t['desc']))
    o.append('<rect width="%d" height="%d" fill="#F7F8F5"/>' % (W, H))
    o.append(rect(0, 0, L, D, fill='#FFFFFF', stroke=INK, stroke_width=3))
    # entrance: 6 m opening in the middle of the west wall
    o.append('<rect x="%.1f" y="%.1f" width="10" height="%.1f" fill="%s"/>' % (X(0) - 5, Y(12.75), 6 * S, TEAL))
    o.append('<text x="%.1f" y="%.1f" font-size="17" font-weight="600" fill="%s" text-anchor="end">%s</text>' % (X(0) - 18, Y(9.75) - 12, INK, t['entrance']))
    o.append('<path d="M%.1f %.1f H%.1f m-10 -7 l10 7 l-10 7" fill="none" stroke="%s" stroke-width="2.5"/>' % (X(0) - 112, Y(9.75) + 6, X(0) - 16, TEAL))
    for n, x0, y0, w, d, row in std:
        o.append(rect(x0, y0, w, d, fill='#FFFFFF', stroke=INK, stroke_width=1.6))
        yb = Y(y0 + d) + 1.5 if row == 'N' else Y(y0) - 1.5          # backdrop line on the wall side
        o.append('<path d="M%.1f %.1f H%.1f" stroke="%s" stroke-width="3.5"/>' % (X(x0) + 4, yb, X(x0 + w) - 4, BRASS))
        o.append('<text x="%.1f" y="%.1f" font-size="17" font-weight="600" fill="%s" text-anchor="middle">%s</text>' % (X(x0 + w / 2), Y(y0 + d / 2) + 6, INK, n))
    for n, x0, y0, w, d in prime:
        o.append(rect(x0, y0, w, d, fill=SAND, stroke=INK, stroke_width=1.6))
        o.append('<path d="M%.1f %.1f V%.1f" stroke="%s" stroke-width="4"/>' % (X(x0 + w) - 12, Y(y0 + d) + 20, Y(y0) - 20, BRASS))
        o.append('<text x="%.1f" y="%.1f" font-size="26" font-weight="600" fill="%s" text-anchor="middle">%s</text>' % (X(x0 + w / 2) - 6, Y(y0 + d / 2) + 9, INK, n))
    x0, y0, w, d = stage
    o.append(rect(x0, y0, w, d, fill=INK))
    o.append('<text transform="translate(%.1f %.1f) rotate(-90)" font-size="19" font-weight="600" fill="#EEF0EC" text-anchor="middle">%s</text>' % (X(x0 + w / 2) + 6, Y(y0 + d / 2), t['stage']))
    for sx, sy in seats:
        o.append('<rect x="%.1f" y="%.1f" width="15" height="15" rx="2" fill="none" stroke="%s" stroke-width="1.4"/>' % (X(sx), Y(sy) - 15, TEAL))
    x0, y0, w, d = fnb
    o.append(rect(x0, y0, w, d, fill='#DCE5E1', stroke=INK, stroke_width=1.6))
    o.append('<text transform="translate(%.1f %.1f) rotate(-90)" font-size="15" font-weight="600" fill="%s" text-anchor="middle">%s</text>' % (X(x0 + w / 2) + 5, Y(y0 + d / 2), INK, t['fnb']))
    # legend and scale bar, under the hall
    ly = Y(0) + 30
    o.append('<rect x="%.1f" y="%.1f" width="18" height="18" fill="#FFFFFF" stroke="%s" stroke-width="1.6"/><text x="%.1f" y="%.1f" font-size="15" fill="%s">%s</text>' % (X(0), ly - 14, INK, X(0) + 28, ly, '#3E5053', t['std']))
    o.append('<rect x="%.1f" y="%.1f" width="18" height="18" fill="%s" stroke="%s" stroke-width="1.6"/><text x="%.1f" y="%.1f" font-size="15" fill="%s">%s</text>' % (X(0) + 210, ly - 14, SAND, INK, X(0) + 238, ly, '#3E5053', t['prime']))
    o.append('<path d="M%.1f %.1f v6 h%.1f v-6" fill="none" stroke="%s" stroke-width="1.6"/><text x="%.1f" y="%.1f" font-size="15" fill="%s" text-anchor="middle">%s</text>' % (X(L) - 10 * S, ly - 3, 10 * S, INK, X(L) - 5 * S, ly - 6, '#3E5053', t['scale']))
    o.append('</svg>')
    return ''.join(o)

def layout():
    m = []
    def add(label, x0, y0, w, d, kind):
        m.append([label, round(X(x0 + w / 2) / W * 100, 3), round(Y(y0 + d / 2) / H * 100, 3), kind, round(w * S / W * 100, 3), round(d * S / H * 100, 3)])
    for n, x0, y0, w, d, row in std: add(n, x0, y0, w, d, 's')
    for n, x0, y0, w, d in prime: add(n, x0, y0, w, d, 'p')
    return {'v': 2, 'm': m}

if __name__ == '__main__':
    for lang in ('en', 'th'):
        open(os.path.join(HERE, 'plan30_%s.svg' % lang), 'w', encoding='utf-8').write(svg(lang))
    json.dump(layout(), open(os.path.join(HERE, 'plan30_layout.json'), 'w'), separators=(',', ':'))
    print('standard', len(std), 'prime', len(prime))
