from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.spinner import Spinner
from kivy.core.window import Window
from kivy.graphics import (Color, Rectangle, RoundedRectangle,
                            Line, Ellipse)
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.properties import (NumericProperty, ListProperty,
                               BooleanProperty, StringProperty)
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
import random, math

# ╔══════════════════════════════════════════════════════════════╗
# ║                     DESIGN TOKENS                           ║
# ╚══════════════════════════════════════════════════════════════╝
C = {
    'bg':          (.04, .04, .09, 1),
    'card':        (.10, .10, .18, .97),
    'card_lite':   (.14, .14, .24, .95),
    'blue':        (.00, .72, 1.00, 1),
    'blue_dim':    (.00, .36, .50, 1),
    'pink':        (1.00, .28, .58, 1),
    'pink_dim':    (.50, .14, .29, 1),
    'green':       (.08, .92, .55, 1),
    'green_dim':   (.04, .46, .28, 1),
    'gold':        (1.00, .80, .10, 1),
    'gold_dim':    (.50, .40, .05, 1),
    'text':        (.94, .97, 1.00, 1),
    'muted':       (.55, .60, .72, 1),
    'border':      (.22, .28, .42, .70),
    'win':         (.08, .92, .45, 1),
    'shadow':      (0,   0,   0,  .50),
}

EASING = {
    'snap':    'out_back',
    'smooth':  'in_out_quad',
    'elastic': 'out_elastic',
    'bounce':  'out_bounce',
}


# ╔══════════════════════════════════════════════════════════════╗
# ║           BACKGROUND — DEEP SPACE FIELD                     ║
# ╚══════════════════════════════════════════════════════════════╝
class DeepSpaceBackground(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._stars = [{
            'x': random.random(), 'y': random.random(),
            'r': random.uniform(.4, 1.8),
            'spd': random.uniform(3e-5, 2e-4),
            'phi': random.uniform(0, math.tau),
            'base_a': random.uniform(.15, .85),
        } for _ in range(100)]

        self._nebs = [{
            'x': random.random(), 'y': random.random(),
            'vx': random.uniform(-2e-4, 2e-4),
            'vy': random.uniform(-2e-4, 2e-4),
            'sz': random.uniform(80, 200),
            'col': random.choice([C['blue'], C['pink'], C['green']]),
            'a': random.uniform(.025, .07),
        } for _ in range(6)]

        self._grid_phase = 0.0
        Clock.schedule_interval(self._tick, 1 / 60)
        self.bind(size=self._draw, pos=self._draw)

    def _tick(self, dt):
        for s in self._stars:
            s['y']  -= s['spd']
            s['phi'] += dt * (1.5 + s['r'])
            if s['y'] < 0:
                s['y'] = 1.0
                s['x'] = random.random()
        for n in self._nebs:
            n['x'] += n['vx']
            n['y'] += n['vy']
            if not (0 < n['x'] < 1): n['vx'] *= -1
            if not (0 < n['y'] < 1): n['vy'] *= -1
        self._grid_phase += dt * .4
        self._draw()

    def _draw(self, *_):
        self.canvas.clear()
        W, H = self.width, self.height
        if W < 1 or H < 1:
            return
        with self.canvas:
            Color(*C['bg'])
            Rectangle(pos=self.pos, size=self.size)

            # dégradé
            for col, a in [(C['blue'], .04), (C['pink'], .03),
                           (C['green'], .02)]:
                r, g, b, _ = col
                Color(r, g, b, a)
                Rectangle(pos=(self.x, self.y + H * .65),
                          size=(W, H * .35))

            # nébuleuses
            for n in self._nebs:
                r, g, b, _ = n['col']
                Color(r, g, b, n['a'])
                sz = n['sz']
                Ellipse(pos=(self.x + n['x']*W - sz/2,
                             self.y + n['y']*H - sz/2),
                        size=(sz, sz))

            # étoiles
            for s in self._stars:
                twk = .45 + .55 * math.sin(s['phi'])
                Color(.80, .90, 1.0, s['base_a'] * twk)
                rr = s['r'] * (.6 + .4*twk)
                px = self.x + s['x'] * W
                py = self.y + s['y'] * H
                Ellipse(pos=(px-rr, py-rr), size=(rr*2, rr*2))

            # grille holographique
            ga = .018 + .012 * math.sin(self._grid_phase)
            Color(.3, .8, 1.0, ga)
            step = 48
            for x in range(0, int(W)+step, step):
                Line(points=[self.x+x, self.y,
                              self.x+x, self.y+H], width=1)
            for y in range(0, int(H)+step, step):
                Line(points=[self.x, self.y+y,
                              self.x+W, self.y+y], width=1)


# ╔══════════════════════════════════════════════════════════════╗
# ║                    NEON SCANLINE                            ║
# ╚══════════════════════════════════════════════════════════════╝
class NeonScanline(Widget):
    _frac = NumericProperty(1.1)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(size=self._draw, pos=self._draw, _frac=self._draw)
        self._run()

    def _run(self):
        anim = Animation(_frac=-.05, duration=5.5, t='linear')
        anim.bind(on_complete=lambda *_: self._run())
        anim.start(self)

    def _draw(self, *_):
        self.canvas.clear()
        py = self.y + self._frac * self.height
        W  = self.width
        with self.canvas:
            Color(.0, .75, 1.0, .07)
            Rectangle(pos=(self.x, py-50), size=(W, 100))
            Color(.0, .85, 1.0, .18)
            Rectangle(pos=(self.x, py-10), size=(W, 20))
            Color(.0, .95, 1.0, .55)
            Rectangle(pos=(self.x, py-2),  size=(W, 4))
            Color(1.0, 1.0, 1.0, .80)
            Rectangle(pos=(self.x, py-.5), size=(W, 1))


# ╔══════════════════════════════════════════════════════════════╗
# ║              PARTICULES DE VICTOIRE                         ║
# ╚══════════════════════════════════════════════════════════════╝
class WinParticles(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._particles = []
        self._active    = False

    def burst(self, cx, cy, count=50):
        self._particles.clear()
        self._active = True
        colors = [C['blue'], C['pink'], C['green'],
                  C['gold'], (1, 1, 1, 1)]
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(120, 380)
            col   = random.choice(colors)
            size  = random.uniform(4, 12)
            self._particles.append({
                'x': cx, 'y': cy,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'col': col, 'sz': size,
                'life': 1.0,
                'decay': random.uniform(.55, .90),
                'gravity': random.uniform(-60, -180),
            })
        Clock.schedule_interval(self._tick, 1/60)

    def _tick(self, dt):
        if not self._active:
            return
        alive = False
        for p in self._particles:
            p['x']    += p['vx'] * dt
            p['y']    += p['vy'] * dt
            p['vy']   += p['gravity'] * dt
            p['life'] -= p['decay'] * dt
            if p['life'] > 0:
                alive = True
        if not alive:
            self._active = False
            Clock.unschedule(self._tick)
            self.canvas.clear()
            return
        self._draw()

    def _draw(self):
        self.canvas.clear()
        with self.canvas:
            for p in self._particles:
                if p['life'] <= 0:
                    continue
                r, g, b, _ = p['col']
                sz = p['sz'] * p['life']
                Color(r, g, b, min(1, p['life'] * 1.5))
                Ellipse(pos=(p['x']-sz/2, p['y']-sz/2),
                        size=(sz, sz))


# ╔══════════════════════════════════════════════════════════════╗
# ║            BOUTON NEON ANIMÉ                                ║
# ╚══════════════════════════════════════════════════════════════╝
class NeonButton(Button):
    _ripple_r = NumericProperty(0)
    _ripple_a = NumericProperty(0)
    _glow     = NumericProperty(0)
    _press_y  = NumericProperty(0)

    def __init__(self, accent=None, **kwargs):
        self._accent = accent or C['blue']
        kwargs.update(background_normal='', background_down='',
                      background_color=(0, 0, 0, 0))
        super().__init__(**kwargs)
        self._rx = self._ry = 0
        self.bind(
            size=self._repaint, pos=self._repaint,
            _ripple_r=self._repaint_ripple,
            _ripple_a=self._repaint_ripple,
            _glow=self._repaint,
            _press_y=self._repaint,
        )

    def _repaint(self, *_):
        self.canvas.before.clear()
        r, g, b, _ = self._accent
        py = self._press_y

        with self.canvas.before:
            # ombre
            Color(0, 0, 0, .40 * (1 - self._glow * .5))
            RoundedRectangle(pos=(self.x+3, self.y-6+py),
                             size=self.size, radius=[14])
            # fond
            Color(r*.18, g*.18, b*.18, .96)
            RoundedRectangle(pos=(self.x, self.y+py),
                             size=self.size, radius=[14])
            # surbrillance
            Color(r*.35, g*.35, b*.35, self._glow * .6)
            RoundedRectangle(pos=(self.x+4, self.y+py+4),
                             size=(self.width-8, self.height-8),
                             radius=[11])
            # bordure néon
            Color(r, g, b, .40 + .60 * self._glow)
            Line(width=1.8, rounded_rectangle=(
                self.x, self.y+py,
                self.width, self.height, 14))
            # reflet
            Color(1, 1, 1, .07 - .04 * self._glow)
            RoundedRectangle(
                pos=(self.x+6, self.y+py+self.height*.55),
                size=(self.width-12, self.height*.38),
                radius=[10])

    def _repaint_ripple(self, *_):
        self.canvas.after.clear()
        if self._ripple_r <= 0:
            return
        r, g, b, _ = self._accent
        with self.canvas.after:
            Color(r, g, b, self._ripple_a)
            Ellipse(pos=(self._rx - self._ripple_r,
                         self._ry - self._ripple_r),
                    size=(self._ripple_r*2, self._ripple_r*2))

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self._rx, self._ry = touch.pos
            self._ripple_r = 0
            self._ripple_a = .38
            max_r = math.hypot(self.width, self.height)
            Animation(_ripple_r=max_r, _ripple_a=0,
                      duration=.50, t='out_quad').start(self)
            Animation.cancel_all(self, '_press_y', '_glow')
            Animation(_press_y=-3, _glow=1,
                      duration=.10, t='out_quad').start(self)
        return super().on_touch_down(touch)

    def on_touch_up(self, touch):
        Animation(_press_y=0, _glow=0,
                  duration=.20, t=EASING['snap']).start(self)
        return super().on_touch_up(touch)


# ╔══════════════════════════════════════════════════════════════╗
# ║                   CELLULE DE JEU                            ║
# ╚══════════════════════════════════════════════════════════════╝
class GameCell(Widget):
    symbol     = StringProperty('')
    is_winning = BooleanProperty(False)
    _scale     = NumericProperty(0.0)
    _glow      = NumericProperty(0.0)
    _pulse     = NumericProperty(0.0)
    _idle      = NumericProperty(0.0)
    _hover_a   = NumericProperty(0.0)

    SYM_COL = {'X': C['blue'], 'O': C['pink']}

    def __init__(self, on_tap=None, **kwargs):
        super().__init__(**kwargs)
        self._tap_cb  = on_tap
        self._hovered = False
        props = ('size', 'pos', '_scale', '_glow',
                 '_pulse', '_idle', '_hover_a')
        self.bind(**{p: self._draw for p in props})
        self.bind(symbol=self._on_symbol, is_winning=self._on_win)
        self._start_idle()

    def _start_idle(self):
        idle = (Animation(_idle=.7, duration=1.9, t='in_out_sine') +
                Animation(_idle=.0, duration=1.9, t='in_out_sine'))
        idle.repeat = True
        idle.start(self)

    def _on_symbol(self, *_):
        if not self.symbol:
            return
        self._scale = 0
        (Animation(_scale=1.12, duration=.22, t='out_quad') +
         Animation(_scale=1.00, duration=.18, t='out_back')).start(self)
        (Animation(_glow=1.0, duration=.15) +
         Animation(_glow=.0,  duration=.40)).start(self)

    def _on_win(self, *_):
        if not self.is_winning:
            return
        pulse = (Animation(_pulse=1.0, duration=.40, t='in_out_sine') +
                 Animation(_pulse=.0,  duration=.40, t='in_out_sine'))
        pulse.repeat = True
        pulse.start(self)

    def _draw(self, *_):
        self.canvas.clear()
        W, H   = self.width, self.height
        cx, cy = self.center_x, self.center_y
        if W < 1 or H < 1:
            return

        with self.canvas:
            # halo victoire
            if self.is_winning:
                gr, gg, gb, _ = C['win']
                Color(gr, gg, gb, .12 + .28 * self._pulse)
                RoundedRectangle(pos=(self.x-6, self.y-6),
                                 size=(W+12, H+12), radius=[18])

            # ombre
            Color(*C['shadow'])
            RoundedRectangle(pos=(self.x+3, self.y-5),
                             size=(W, H), radius=[13])

            # fond
            lum = .16 + .07*self._hover_a + .08*self._pulse
            Color(lum, lum, lum+.10, .97)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[13])

            # reflet supérieur
            Color(1, 1, 1, .04 + .02*self._hover_a)
            RoundedRectangle(pos=(self.x+6, cy+2),
                             size=(W-12, H/2-8), radius=[9])

            # bordure
            if self._hovered and not self.symbol:
                Color(*C['blue'][:3], .85)
                lw = 2.2
            elif self.is_winning:
                Color(*C['win'][:3], .6 + .4*self._pulse)
                lw = 2.5
            else:
                br, bg_, bb_, _ = C['border']
                Color(br, bg_, bb_, .30 + .40*self._idle)
                lw = 1.4
            Line(width=lw,
                 rounded_rectangle=(self.x, self.y, W, H, 13))

            # croix fantôme au survol
            if self._hovered and not self.symbol:
                Color(*C['blue'][:3], .18)
                half = min(W, H) * .22
                Line(points=[cx-half, cy, cx+half, cy], width=1.5)
                Line(points=[cx, cy-half, cx, cy+half], width=1.5)

            # symbole
            if self.symbol and self._scale > 0:
                col = self.SYM_COL.get(self.symbol, (1, 1, 1, 1))
                if self.symbol == 'X':
                    self._draw_X(cx, cy, W, H, col)
                else:
                    self._draw_O(cx, cy, W, H, col)

    def _draw_X(self, cx, cy, W, H, col):
        r, g, b, _ = col
        sc   = self._scale
        arm  = min(W, H) * .31 * sc
        lw   = max(2.5, min(W, H) * .072 * sc)
        ga   = .20 + .60 * self._glow
        pts1 = [cx-arm, cy+arm, cx+arm, cy-arm]
        pts2 = [cx+arm, cy+arm, cx-arm, cy-arm]

        with self.canvas:
            # halo externe
            Color(r, g, b, ga * .25)
            Line(points=pts1, width=lw+9, cap='round')
            Line(points=pts2, width=lw+9, cap='round')
            # halo interne
            Color(r, g, b, ga * .50)
            Line(points=pts1, width=lw+4, cap='round')
            Line(points=pts2, width=lw+4, cap='round')
            # trait principal
            Color(r, g, b, .88 + .12 * self._glow)
            Line(points=pts1, width=lw, cap='round')
            Line(points=pts2, width=lw, cap='round')
            # reflet
            Color(1, 1, 1, .50)
            Line(points=[cx-arm*.65, cy+arm*.65,
                         cx+arm*.65, cy-arm*.65],
                 width=max(1, lw*.32), cap='round')

    def _draw_O(self, cx, cy, W, H, col):
        r, g, b, _ = col
        sc  = self._scale
        rad = min(W, H) * .27 * sc
        lw  = max(2.5, min(W, H) * .068 * sc)
        ga  = .20 + .60 * self._glow

        with self.canvas:
            # halo externe
            Color(r, g, b, ga * .20)
            Line(circle=(cx, cy, rad+lw*2.5), width=lw*3.5)
            # halo interne
            Color(r, g, b, ga * .45)
            Line(circle=(cx, cy, rad+lw*.8),  width=lw*2.0)
            # anneau principal
            Color(r, g, b, .88 + .12 * self._glow)
            Line(circle=(cx, cy, rad), width=lw)
            # reflet arc
            Color(1, 1, 1, .48)
            Line(ellipse=(cx-rad*.9, cy+rad*.1,
                          rad*1.8,   rad*.9, 30, 130),
                 width=max(1, lw*.28))

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos) and not self.symbol:
            if self._tap_cb:
                self._tap_cb(self)
            (Animation(_scale=.88, duration=.08) +
             Animation(_scale=1.0, duration=.20,
                       t=EASING['snap'])).start(self)
            return True
        return False

    def on_touch_move(self, touch):
        was = self._hovered
        self._hovered = (self.collide_point(*touch.pos)
                         and not self.symbol)
        if was != self._hovered:
            target = 1.0 if self._hovered else 0.0
            Animation(_hover_a=target, duration=.18).start(self)
        return False

    def on_touch_up(self, touch):
        if self._hovered:
            self._hovered = False
            Animation(_hover_a=0, duration=.22).start(self)
        return False

    def reset(self):
        Animation.cancel_all(self)
        self.symbol     = ''
        self.is_winning = False
        self._scale = self._glow = self._pulse = self._idle = 0
        self._hovered = False
        self._hover_a = 0
        self._start_idle()
        self._draw()


# ╔══════════════════════════════════════════════════════════════╗
# ║                   CARTE DE SCORE                            ║
# ╚══════════════════════════════════════════════════════════════╝
class ScoreCard(BoxLayout):
    def __init__(self, name, accent, **kwargs):
        kwargs.update(orientation='vertical', padding=(10, 8), spacing=2)
        super().__init__(**kwargs)
        self._accent = accent
        self._score  = 0
        self._bg_rect  = None
        self._brd_line = None
        self._build(name)

    def _build(self, name):
        r, g, b, _ = self._accent
        with self.canvas.before:
            Color(r*.12, g*.12, b*.12, .92)
            self._bg_rect  = RoundedRectangle(pos=self.pos,
                                               size=self.size, radius=[13])
            Color(r, g, b, .45)
            self._brd_line = Line(width=1.5, rounded_rectangle=(
                self.x, self.y, self.width, self.height, 13))
        self.bind(pos=self._upd_card, size=self._upd_card)

        self._lbl_n = Label(
            text=name, font_size=12, bold=True,
            color=(*self._accent[:3], .75),
            halign='center', valign='middle')
        self._lbl_n.bind(size=self._lbl_n.setter('text_size'))

        self._lbl_s = Label(
            text='0', font_size=36, bold=True,
            color=self._accent,
            halign='center', valign='middle')
        self._lbl_s.bind(size=self._lbl_s.setter('text_size'))

        self.add_widget(self._lbl_n)
        self.add_widget(self._lbl_s)

    def _upd_card(self, *_):
        if self._bg_rect:
            self._bg_rect.pos  = self.pos
            self._bg_rect.size = self.size
        if self._brd_line:
            self._brd_line.rounded_rectangle = (
                self.x, self.y, self.width, self.height, 13)

    def update(self, name=None, score=None):
        if name is not None:
            self._lbl_n.text = name
        if score is not None and score != self._score:
            self._score      = score
            self._lbl_s.text = str(score)
            (Animation(font_size=46, duration=.14, t='out_back') +
             Animation(font_size=36, duration=.18)).start(self._lbl_s)


# ╔══════════════════════════════════════════════════════════════╗
# ║                  BANNER DE STATUT                           ║
# ╚══════════════════════════════════════════════════════════════╝
class StatusBanner(BoxLayout):
    def __init__(self, **kwargs):
        kwargs.update(orientation='horizontal',
                      padding=(16, 6), spacing=0)
        super().__init__(**kwargs)
        self._bg_rect  = None
        self._bar_rect = None
        self._bar_col  = None

        with self.canvas.before:
            Color(*C['card'])
            self._bg_rect = RoundedRectangle(pos=self.pos,
                                              size=self.size, radius=[10])
            self._bar_col = Color(*C['green'])
            self._bar_rect = Rectangle(pos=(self.x, self.y+4),
                                        size=(4, self.height-8))
        self.bind(pos=self._upd_bg, size=self._upd_bg)

        self._lbl = Label(
            text='', font_size=20, bold=True,
            color=C['green'],
            halign='center', valign='middle')
        self._lbl.bind(size=self._lbl.setter('text_size'))
        self.add_widget(self._lbl)

    def _upd_bg(self, *_):
        if self._bg_rect:
            self._bg_rect.pos  = self.pos
            self._bg_rect.size = self.size
        if self._bar_rect:
            self._bar_rect.pos  = (self.x+2, self.y+4)
            self._bar_rect.size = (4, self.height-8)

    def set(self, text, accent):
        self._lbl.text  = text
        self._lbl.color = accent
        if self._bar_col:
            r, g, b, _ = accent
            self._bar_col.r = r
            self._bar_col.g = g
            self._bar_col.b = b
        (Animation(opacity=.35, duration=.06) +
         Animation(opacity=1.0,  duration=.16)).start(self._lbl)

    def blink(self, accent):
        bk = (Animation(opacity=.25, duration=.38) +
              Animation(opacity=1.0,  duration=.38))
        bk.repeat = True
        bk.start(self._lbl)
        self._lbl.color = accent

    def stop_blink(self):
        Animation.cancel_all(self._lbl, 'opacity')
        self._lbl.opacity = 1.0


# ╔══════════════════════════════════════════════════════════════╗
# ║                   SPINNER STYLÉ                             ║
# ╚══════════════════════════════════════════════════════════════╝
def styled_spinner(values, default, accent=None):
    accent = accent or C['blue']
    sp = Spinner(
        text=default, values=values,
        font_size=16, bold=True,
        background_normal='', background_down='',
        background_color=(*C['card_lite'][:3], 1),
        color=C['text'],
    )
    with sp.canvas.before:
        ar, ag, ab, _ = accent
        Color(ar, ag, ab, .35)
        sp._brd = Line(width=1.3, rounded_rectangle=(
            sp.x, sp.y, sp.width, sp.height, 9))

    def _upd(*_):
        sp._brd.rounded_rectangle = (
            sp.x, sp.y, sp.width, sp.height, 9)

    sp.bind(pos=_upd, size=_upd)
    return sp


# ╔══════════════════════════════════════════════════════════════╗
# ║                          IA                                 ║
# ╚══════════════════════════════════════════════════════════════╝
class TicTacToeAI:
    def __init__(self, level='easy', ai_symbol='O'):
        self.level        = level
        self.ai_symbol    = ai_symbol
        self.human_symbol = 'X' if ai_symbol == 'O' else 'O'

    def get_move(self, board):
        empty = [(i, j) for i in range(3)
                          for j in range(3) if board[i][j] == '']
        if not empty:
            return None
        if self.level == 'easy':
            return random.choice(empty)
        if self.level == 'difficult':
            return self._smart(empty, board)
        return self._minimax_move(board)

    def _smart(self, empty, board):
        for sym in (self.ai_symbol, self.human_symbol):
            for i, j in empty:
                board[i][j] = sym
                win = self._win(board, sym)
                board[i][j] = ''
                if win:
                    return (i, j)
        if (1, 1) in empty:
            return (1, 1)
        corners = [c for c in [(0,0),(0,2),(2,0),(2,2)]
                   if c in empty]
        return random.choice(corners or empty)

    def _minimax_move(self, board):
        best = -999
        move = None
        for i in range(3):
            for j in range(3):
                if board[i][j] == '':
                    board[i][j] = self.ai_symbol
                    s = self._mm(board, 0, False)
                    board[i][j] = ''
                    if s > best:
                        best, move = s, (i, j)
        return move or random.choice(
            [(i,j) for i in range(3)
                   for j in range(3) if board[i][j] == ''])

    def _mm(self, board, depth, mx):
        if self._win(board, self.ai_symbol):    return 10 - depth
        if self._win(board, self.human_symbol): return depth - 10
        if all(board[i][j] for i in range(3)
                            for j in range(3)):
            return 0
        best = -999 if mx else 999
        sym  = self.ai_symbol if mx else self.human_symbol
        for i in range(3):
            for j in range(3):
                if board[i][j] == '':
                    board[i][j] = sym
                    s = self._mm(board, depth+1, not mx)
                    board[i][j] = ''
                    best = max(best, s) if mx else min(best, s)
        return best

    def _win(self, board, sym):
        for i in range(3):
            if all(board[i][j] == sym for j in range(3)): return True
            if all(board[j][i] == sym for j in range(3)): return True
        if all(board[i][i]   == sym for i in range(3)):   return True
        if all(board[i][2-i] == sym for i in range(3)):   return True
        return False


# ╔══════════════════════════════════════════════════════════════╗
# ║               APPLICATION PRINCIPALE                        ║
# ╚══════════════════════════════════════════════════════════════╝
class TicTacToeApp(App):

    def build(self):
        Window.size       = (520, 840)
        Window.clearcolor = C['bg']
        self.title        = 'TicTacToe PRO'

        self.score       = {'X': 0, 'O': 0}
        self.game_over   = False
        self.current_sym = 'X'
        self.human_sym   = 'X'
        self.ai_sym      = 'O'
        self.ai          = TicTacToeAI('easy', 'O')

        # ── layout racine ─────────────────────────────────────
        root = FloatLayout()

        self._bg   = DeepSpaceBackground(size_hint=(1,1), pos=(0,0))
        self._scan = NeonScanline(size_hint=(1,1), pos=(0,0))
        self._fx   = WinParticles(size_hint=(1,1), pos=(0,0))
        root.add_widget(self._bg)
        root.add_widget(self._scan)
        root.add_widget(self._fx)

        main = BoxLayout(orientation='vertical',
                         padding=(16, 18), spacing=10,
                         size_hint=(1, 1))
        root.add_widget(main)

        main.add_widget(self._mk_header())
        main.add_widget(self._mk_config())

        self._banner = StatusBanner(size_hint=(1, .072))
        main.add_widget(self._banner)

        main.add_widget(self._mk_board())
        main.add_widget(self._mk_scores())
        main.add_widget(self._mk_buttons())

        self._new_game()
        return root

    # ── HEADER ────────────────────────────────────────────────
    def _mk_header(self):
        box = BoxLayout(size_hint=(1, .10))

        # stocker dans self pour éviter le GC et accès dans callback
        self._hdr_bg   = None
        self._hdr_line = None

        with box.canvas.before:
            Color(*C['card'])
            self._hdr_bg   = RoundedRectangle(pos=box.pos,
                                               size=box.size, radius=[18])
            Color(*C['blue'][:3], .45)
            self._hdr_line = Line(width=1.7, rounded_rectangle=(
                box.x, box.y, box.width, box.height, 18))

        self._hdr_box = box
        box.bind(pos=self._upd_header, size=self._upd_header)

        lbl = Label(text='✦  TIC · TAC · TOE  PRO  ✦',
                    font_size=26, bold=True,
                    color=C['blue'],
                    halign='center', valign='middle')
        lbl.bind(size=lbl.setter('text_size'))
        box.add_widget(lbl)

        pulse = (Animation(color=list(C['blue']), duration=2.2) +
                 Animation(color=[.65, .95, 1., .95], duration=2.2))
        pulse.repeat = True
        pulse.start(lbl)
        return box

    def _upd_header(self, *_):
        b = self._hdr_box
        if self._hdr_bg:
            self._hdr_bg.pos  = b.pos
            self._hdr_bg.size = b.size
        if self._hdr_line:
            self._hdr_line.rounded_rectangle = (
                b.x, b.y, b.width, b.height, 18)

    # ── CONFIG ────────────────────────────────────────────────
    def _mk_config(self):
        box = BoxLayout(size_hint=(1, .12), spacing=10, padding=(10, 6))
        self._cfg_bg  = None
        self._cfg_box = box

        with box.canvas.before:
            Color(*C['card'])
            self._cfg_bg = RoundedRectangle(pos=box.pos,
                                             size=box.size, radius=[14])
        box.bind(pos=self._upd_config, size=self._upd_config)

        # — symbole
        sc = BoxLayout(orientation='vertical',
                       size_hint=(.28, 1), spacing=3)
        sc.add_widget(Label(text='SYMBOLE', font_size=11, bold=True,
                            color=C['muted'],
                            halign='center', valign='middle'))
        self._sp_sym = styled_spinner(('X', 'O'), 'X', C['blue'])
        sc.add_widget(self._sp_sym)

        # — difficulté
        dc = BoxLayout(orientation='vertical',
                       size_hint=(.44, 1), spacing=3)
        dc.add_widget(Label(text='DIFFICULTÉ', font_size=11, bold=True,
                            color=C['muted'],
                            halign='center', valign='middle'))
        self._sp_dif = styled_spinner(
            ('Facile', 'Difficile', 'Très Difficile'), 'Facile', C['gold'])
        dc.add_widget(self._sp_dif)

        # — bouton appliquer
        btn = NeonButton(text='APPLIQUER', font_size=14, bold=True,
                         color=C['text'], accent=C['green'],
                         size_hint=(.28, .75),
                         pos_hint={'center_y': .5},
                         on_press=self._apply)

        box.add_widget(sc)
        box.add_widget(dc)
        box.add_widget(btn)
        return box

    def _upd_config(self, *_):
        if self._cfg_bg:
            self._cfg_bg.pos  = self._cfg_box.pos
            self._cfg_bg.size = self._cfg_box.size

    # ── PLATEAU ───────────────────────────────────────────────
    def _mk_board(self):
        outer = BoxLayout(size_hint=(1, .52), padding=10)
        self._board_bg   = None
        self._board_line = None
        self._board_outer = outer

        with outer.canvas.before:
            Color(*C['card'])
            self._board_bg   = RoundedRectangle(pos=outer.pos,
                                                 size=outer.size, radius=[22])
            Color(*C['blue'][:3], .18)
            self._board_line = Line(width=2.0, rounded_rectangle=(
                outer.x, outer.y, outer.width, outer.height, 22))

        outer.bind(pos=self._upd_board, size=self._upd_board)

        grid = GridLayout(cols=3, rows=3, spacing=9, padding=9)
        self._cells = [[None]*3 for _ in range(3)]
        for i in range(3):
            for j in range(3):
                cell = GameCell(on_tap=self._on_tap)
                self._cells[i][j] = cell
                grid.add_widget(cell)

        outer.add_widget(grid)
        return outer

    def _upd_board(self, *_):
        o = self._board_outer
        if self._board_bg:
            self._board_bg.pos  = o.pos
            self._board_bg.size = o.size
        if self._board_line:
            self._board_line.rounded_rectangle = (
                o.x, o.y, o.width, o.height, 22)

    # ── SCORES ────────────────────────────────────────────────
    def _mk_scores(self):
        box = BoxLayout(size_hint=(1, .088), spacing=14, padding=(6, 3))
        self._sc_human = ScoreCard('JOUEUR X', C['blue'], size_hint=(.5, 1))
        self._sc_ai    = ScoreCard('IA O',     C['pink'], size_hint=(.5, 1))
        box.add_widget(self._sc_human)
        box.add_widget(self._sc_ai)
        return box

    # ── BOUTONS ───────────────────────────────────────────────
    def _mk_buttons(self):
        box = BoxLayout(size_hint=(1, .088), spacing=14)
        box.add_widget(NeonButton(
            text='⟳  NOUVELLE PARTIE', font_size=15, bold=True,
            color=C['text'], accent=C['green'],
            on_press=self._restart))
        box.add_widget(NeonButton(
            text='✕  QUITTER', font_size=15, bold=True,
            color=C['text'], accent=C['pink'],
            on_press=self._quit))
        return box

    # ── LOGIQUE DU JEU ────────────────────────────────────────
    def _new_game(self):
        self.game_over   = False
        self.human_sym   = self._sp_sym.text
        self.ai_sym      = 'O' if self.human_sym == 'X' else 'X'
        self.current_sym = 'X'

        lvl_map = {
            'Facile':         'easy',
            'Difficile':      'difficult',
            'Très Difficile': 'tres_difficile',
        }
        lvl = lvl_map.get(self._sp_dif.text, 'easy')
        self.ai = TicTacToeAI(lvl, self.ai_sym)

        self._sc_human.update(
            name=f'JOUEUR {self.human_sym}',
            score=self.score.get(self.human_sym, 0))
        self._sc_ai.update(
            name=f'IA {self.ai_sym}',
            score=self.score.get(self.ai_sym, 0))

        self._banner.stop_blink()
        self._upd_banner()

        if self.current_sym == self.ai_sym:
            Clock.schedule_once(lambda dt: self._ai_think(), .6)

    def _apply(self, *_):
        self.score = {'X': 0, 'O': 0}
        self._reset()
        Clock.schedule_once(lambda dt: self._new_game(), .25)

    def _restart(self, *_):
        self._reset()
        Clock.schedule_once(lambda dt: self._new_game(), .28)

    def _reset(self):
        for row in self._cells:
            for cell in row:
                cell.reset()

    # ── tour humain ───────────────────────────────────────────
    def _on_tap(self, cell):
        if self.game_over or self.current_sym != self.human_sym:
            return
        for i in range(3):
            for j in range(3):
                if self._cells[i][j] is cell and not cell.symbol:
                    cell.symbol = self.human_sym
                    Clock.schedule_once(
                        lambda dt, ii=i, jj=j:
                            self._after_move(ii, jj, human=True),
                        .38)
                    return

    def _after_move(self, i, j, human=True):
        res = self._find_winner()
        if res:
            self._handle_win(res)
            return
        if self._is_full():
            self._handle_tie()
            return
        if human:
            self.current_sym = self.ai_sym
            self._upd_banner()
            Clock.schedule_once(lambda dt: self._ai_think(), .50)
        else:
            self.current_sym = self.human_sym
            self._upd_banner()

    # ── tour IA ───────────────────────────────────────────────
    def _ai_think(self):
        if self.game_over:
            return
        self._banner.set('🤖  IA réfléchit…', C['gold'])
        Clock.schedule_once(lambda dt: self._ai_play(), .85)

    def _ai_play(self):
        if self.game_over:
            return
        board = [[self._cells[i][j].symbol for j in range(3)]
                  for i in range(3)]
        mv = self.ai.get_move(board)
        if mv:
            i, j = mv
            self._cells[i][j].symbol = self.ai_sym
            Clock.schedule_once(
                lambda dt, ii=i, jj=j:
                    self._after_move(ii, jj, human=False),
                .35)

    # ── résultats ─────────────────────────────────────────────
    def _find_winner(self):
        combos = (
            [[(i, j) for j in range(3)] for i in range(3)] +
            [[(i, j) for i in range(3)] for j in range(3)] +
            [[(0,0),(1,1),(2,2)], [(0,2),(1,1),(2,0)]]
        )
        for combo in combos:
            syms = [self._cells[i][j].symbol for i, j in combo]
            if syms[0] and syms[0] == syms[1] == syms[2]:
                return syms[0], combo
        return None

    def _is_full(self):
        return all(self._cells[i][j].symbol
                   for i in range(3) for j in range(3))

    def _handle_win(self, result):
        sym, combo = result
        self.game_over = True
        self.score[sym] = self.score.get(sym, 0) + 1

        for i, j in combo:
            self._cells[i][j].is_winning = True

        is_human = sym == self.human_sym
        msg    = (f'🏆  JOUEUR {sym} GAGNE!'
                  if is_human else f'🤖  IA {sym} GAGNE!')
        accent = C['green'] if is_human else C['pink']
        self._banner.set(msg, accent)
        self._banner.blink(accent)

        self._sc_human.update(
            score=self.score.get(self.human_sym, 0))
        self._sc_ai.update(
            score=self.score.get(self.ai_sym, 0))

        # particules
        o = self._board_outer
        self._fx.burst(o.center_x, o.center_y, 60)

    def _handle_tie(self):
        self.game_over = True
        self._banner.set('🤝  MATCH NUL!', C['gold'])
        self._banner.blink(C['gold'])

    def _upd_banner(self):
        if self.game_over:
            return
        if self.current_sym == self.human_sym:
            self._banner.set(
                f'👤  À VOUS — jouez  {self.human_sym}',
                C['blue'])
        else:
            self._banner.set(
                f"🤖  Tour de l'IA  ({self.ai_sym})",
                C['pink'])

    # ── quitter ───────────────────────────────────────────────
    def _quit(self, *_):
        main_widgets = [w for w in self.root.children
                        if isinstance(w, BoxLayout)]
        if main_widgets:
            Animation(opacity=0, duration=.40,
                      t='in_quad').start(main_widgets[0])
        Clock.schedule_once(
            lambda dt: App.get_running_app().stop(), .42)


# ════════════════════════════════════════════════════════════════
if __name__ == '__main__':
    TicTacToeApp().run()