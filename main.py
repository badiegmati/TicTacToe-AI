from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.spinner import Spinner
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line, Ellipse
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.properties import NumericProperty, ListProperty, BooleanProperty, StringProperty
import random
import math

class AnimatedButton(Button):
    """Bouton avec animations"""
    scale = NumericProperty(1)
    ripple_alpha = NumericProperty(0)
    ripple_pos = ListProperty([0, 0])
    ripple_size = ListProperty([0, 0])
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(on_press=self.animate_press)
        
    def animate_press(self, *args):
        # Animation de pression
        anim = Animation(scale=0.95, duration=0.1, t='out_quad') + \
               Animation(scale=1, duration=0.1, t='out_quad')
        anim.start(self)
        
        # Effet ripple
        self.ripple_pos = self.center
        self.ripple_size = [0, 0]
        self.ripple_alpha = 0.5
        anim_ripple = Animation(ripple_size=[self.width*3, self.height*3], 
                               ripple_alpha=0, duration=0.3, t='out_quad')
        anim_ripple.start(self)

class GameCell(AnimatedButton):
    """Cellule de jeu avec animations spécifiques"""
    win_highlight = BooleanProperty(False)
    symbol_color = ListProperty([1, 1, 1, 1])
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.font_size = 0  # Sera animé
        self.background_color = (0.2, 0.2, 0.3, 0.9)
        
    def on_win_highlight(self, instance, value):
        if value:
            anim = Animation(background_color=(0.2, 0.8, 0.3, 1), duration=0.5) + \
                   Animation(background_color=(0.3, 0.9, 0.4, 1), duration=0.5)
            anim.repeat = True
            anim.start(self)
        else:
            Animation.cancel_all(self)
            self.background_color = (0.2, 0.2, 0.3, 0.9)

class GradientLabel(Label):
    """Label avec dégradé de couleur"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

class ParticleEffect:
    """Effet de particules pour les victoires"""
    def __init__(self, widget):
        self.widget = widget
        self.particles = []
        
    def create_particles(self, count=20):
        self.particles = []
        for _ in range(count):
            particle = {
                'pos': [self.widget.center_x, self.widget.center_y],
                'velocity': [random.uniform(-5, 5), random.uniform(-5, 5)],
                'size': random.randint(5, 20),
                'color': random.choice([
                    (0.4, 0.8, 1, 1),
                    (1, 0.4, 0.6, 1),
                    (0, 0.9, 0.5, 1),
                    (1, 0.8, 0, 1)
                ]),
                'life': 1.0
            }
            self.particles.append(particle)
        
    def update(self, dt):
        for particle in self.particles[:]:
            particle['pos'][0] += particle['velocity'][0]
            particle['pos'][1] += particle['velocity'][1]
            particle['life'] -= dt * 0.5
            
            if particle['life'] <= 0:
                self.particles.remove(particle)
        
        self.widget.canvas.after.clear()
        with self.widget.canvas.after:
            for particle in self.particles:
                Color(*particle['color'], particle['life'])
                Ellipse(
                    pos=(particle['pos'][0] - particle['size']/2, 
                         particle['pos'][1] - particle['size']/2),
                    size=(particle['size'], particle['size'])
                )

class TicTacToeAI:
    def __init__(self, level='easy', ai_symbol='O'):
        self.level = level
        self.ai_symbol = ai_symbol
        self.human_symbol = 'X' if ai_symbol == 'O' else 'O'
    
    def get_move(self, board):
        """Retourne les coordonnées (row, col) du meilleur mouvement selon le niveau"""
        empty_cells = [(i, j) for i in range(3) for j in range(3) if board[i][j] == ""]
        
        if not empty_cells:
            return None
            
        if self.level == 'easy':
            return self.easy_move(empty_cells)
        elif self.level == 'difficult':
            return self.difficult_move(empty_cells, board)
        else:  # très difficile
            return self.minimax_move(board)
    
    def easy_move(self, empty_cells):
        """Niveau facile : mouvement aléatoire"""
        return random.choice(empty_cells)
    
    def difficult_move(self, empty_cells, board):
        """Niveau difficile : essaie de gagner ou bloquer"""
        # Essaie de gagner
        for i, j in empty_cells:
            board[i][j] = self.ai_symbol
            if self.check_win(board, self.ai_symbol):
                board[i][j] = ""
                return (i, j)
            board[i][j] = ""
        
        # Essaie de bloquer l'adversaire
        for i, j in empty_cells:
            board[i][j] = self.human_symbol
            if self.check_win(board, self.human_symbol):
                board[i][j] = ""
                return (i, j)
            board[i][j] = ""
        
        # Prend le centre si disponible
        if (1, 1) in empty_cells:
            return (1, 1)
        
        # Prend un coin si disponible
        corners = [(0, 0), (0, 2), (2, 0), (2, 2)]
        available_corners = [c for c in corners if c in empty_cells]
        if available_corners:
            return random.choice(available_corners)
        
        # Sinon mouvement aléatoire
        return random.choice(empty_cells)
    
    def minimax_move(self, board):
        """Niveau très difficile : algorithme Minimax"""
        best_score = -float('inf')
        best_move = None
        
        for i in range(3):
            for j in range(3):
                if board[i][j] == "":
                    board[i][j] = self.ai_symbol
                    score = self.minimax(board, 0, False)
                    board[i][j] = ""
                    
                    if score > best_score:
                        best_score = score
                        best_move = (i, j)
        
        return best_move if best_move else random.choice(
            [(i, j) for i in range(3) for j in range(3) if board[i][j] == ""]
        )
    
    def minimax(self, board, depth, is_maximizing):
        """Algorithme Minimax récursif"""
        if self.check_win(board, self.ai_symbol):
            return 10 - depth
        if self.check_win(board, self.human_symbol):
            return depth - 10
        if self.is_board_full(board):
            return 0
        
        if is_maximizing:
            best_score = -float('inf')
            for i in range(3):
                for j in range(3):
                    if board[i][j] == "":
                        board[i][j] = self.ai_symbol
                        score = self.minimax(board, depth + 1, False)
                        board[i][j] = ""
                        best_score = max(score, best_score)
            return best_score
        else:
            best_score = float('inf')
            for i in range(3):
                for j in range(3):
                    if board[i][j] == "":
                        board[i][j] = self.human_symbol
                        score = self.minimax(board, depth + 1, True)
                        board[i][j] = ""
                        best_score = min(score, best_score)
            return best_score
    
    def check_win(self, board, symbol):
        """Vérifie si un symbole gagne"""
        # Lignes
        for i in range(3):
            if all(board[i][j] == symbol for j in range(3)):
                return True
        
        # Colonnes
        for j in range(3):
            if all(board[i][j] == symbol for i in range(3)):
                return True
        
        # Diagonales
        if all(board[i][i] == symbol for i in range(3)):
            return True
        if all(board[i][2-i] == symbol for i in range(3)):
            return True
        
        return False
    
    def is_board_full(self, board):
        """Vérifie si le plateau est plein"""
        return all(board[i][j] != "" for i in range(3) for j in range(3))

class TicTacToeApp(App):
    bg_color = ListProperty([0.08, 0.08, 0.12, 1])
    accent_color = ListProperty([0.0, 0.7, 1.0, 1])
    
    def build(self):
        # Configuration de la fenêtre
        Window.size = (600, 850)
        Window.clearcolor = self.bg_color
        
        # Effet de particules
        self.particle_effect = None
        
        # Layout principal avec fond gradient
        self.root = BoxLayout(orientation='vertical', padding=15, spacing=15)
        with self.root.canvas.before:
            Color(*self.bg_color)
            Rectangle(pos=self.root.pos, size=self.root.size)
            
            # Gradient overlay
            Color(0.15, 0.15, 0.2, 0.3)
            Rectangle(pos=self.root.pos, size=self.root.size)
        
        # En-tête avec animation
        header = BoxLayout(size_hint=(1, 0.12))
        with header.canvas.before:
            Color(0.15, 0.15, 0.25, 0.9)
            RoundedRectangle(pos=header.pos, size=header.size, radius=[(0, 0, 20, 20)])
            
            # Ligne décorative
            Color(0, 0.7, 1, 0.8)
            Line(width=2, rounded_rectangle=(header.x, header.y, header.width, header.height, 20))
        
        title_label = GradientLabel(
            text="TIC-TAC-TOE PRO",
            font_size=36,
            font_name='Roboto',
            bold=True,
            color=(0, 0.8, 1, 1),
            outline_color=(0, 0.2, 0.4, 1),
            outline_width=2,
            halign='center',
            valign='middle'
        )
        title_label.bind(size=title_label.setter('text_size'))
        header.add_widget(title_label)
        self.root.add_widget(header)
        
        # Animation du titre
        anim_title = Animation(font_size=38, duration=2, t='in_out_quad') + \
                     Animation(font_size=36, duration=2, t='in_out_quad')
        anim_title.repeat = True
        anim_title.start(title_label)
        
        # Panneau de configuration avec animation
        config_box = BoxLayout(size_hint=(1, 0.14), spacing=10, padding=5)
        with config_box.canvas.before:
            Color(0.18, 0.18, 0.28, 0.8)
            RoundedRectangle(pos=config_box.pos, size=config_box.size, radius=[15])
        
        # Sélecteur de symbole
        symbol_box = BoxLayout(orientation='vertical', size_hint=(0.35, 1), spacing=3)
        symbol_label = Label(
            text="VOTRE SYMBOLE",
            font_size=14,
            color=(0.8, 0.9, 1, 1),
            bold=True,
            halign='center'
        )
        symbol_label.bind(size=symbol_label.setter('text_size'))
        self.symbol_spinner = Spinner(
            text='X',
            values=('X', 'O'),
            font_size=22,
            background_color=(0.25, 0.25, 0.35, 1),
            color=(1, 1, 1, 1),
            background_normal='',
            background_down='',
            size_hint=(1, 0.7)
        )
        symbol_box.add_widget(symbol_label)
        symbol_box.add_widget(self.symbol_spinner)
        
        # Sélecteur de difficulté
        difficulty_box = BoxLayout(orientation='vertical', size_hint=(0.4, 1), spacing=3)
        difficulty_label = Label(
            text="DIFFICULTÉ IA",
            font_size=14,
            color=(0.8, 0.9, 1, 1),
            bold=True,
            halign='center'
        )
        difficulty_label.bind(size=difficulty_label.setter('text_size'))
        self.difficulty_spinner = Spinner(
            text='Facile',
            values=('Facile', 'Difficile', 'Très Difficile'),
            font_size=20,
            background_color=(0.25, 0.25, 0.35, 1),
            color=(1, 1, 1, 1),
            background_normal='',
            background_down='',
            size_hint=(1, 0.7)
        )
        difficulty_box.add_widget(difficulty_label)
        difficulty_box.add_widget(self.difficulty_spinner)
        
        # Bouton de configuration animé
        config_button = AnimatedButton(
            text="APPLIQUER",
            font_size=18,
            font_name='Roboto',
            bold=True,
            background_color=(0.2, 0.6, 0.9, 1),
            color=(1, 1, 1, 1),
            size_hint=(0.25, 1),
            background_normal='',
            on_press=self.apply_config
        )
        
        config_box.add_widget(symbol_box)
        config_box.add_widget(difficulty_box)
        config_box.add_widget(config_button)
        self.root.add_widget(config_box)
        
        # Label de statut avec animation
        self.status_label = Label(
            text="À VOUS DE JOUER!",
            font_size=24,
            font_name='Roboto',
            bold=True,
            size_hint=(1, 0.08),
            color=(0, 0.9, 0.5, 1),
            halign='center',
            valign='middle',
            outline_color=(0, 0.2, 0.1, 1),
            outline_width=1
        )
        self.status_label.bind(size=self.status_label.setter('text_size'))
        self.root.add_widget(self.status_label)
        
        # Plateau de jeu avec animation
        board_container = BoxLayout(size_hint=(1, 0.48), padding=15)
        with board_container.canvas.before:
            Color(0.15, 0.15, 0.22, 0.9)
            RoundedRectangle(pos=board_container.pos, size=board_container.size, radius=[25])
            
            # Effet de bordure
            Color(0, 0.6, 1, 0.3)
            Line(width=3, rounded_rectangle=(
                board_container.x, board_container.y,
                board_container.width, board_container.height, 25
            ))
        
        self.board_layout = GridLayout(cols=3, rows=3, spacing=8, padding=10)
        self.buttons = [[None for _ in range(3)] for _ in range(3)]
        
        for i in range(3):
            for j in range(3):
                button = GameCell(
                    text="",
                    font_name='Roboto',
                    bold=True,
                    on_press=self.on_button_press
                )
                self.buttons[i][j] = button
                self.board_layout.add_widget(button)
        
        board_container.add_widget(self.board_layout)
        self.root.add_widget(board_container)
        
        # Panneau de score avec animation
        score_box = BoxLayout(size_hint=(1, 0.08), spacing=20, padding=(30, 0))
        with score_box.canvas.before:
            Color(0.2, 0.2, 0.3, 0.7)
            RoundedRectangle(pos=score_box.pos, size=score_box.size, radius=[10])
        
        self.score_x_label = Label(
            text="JOUEUR X: 0",
            font_size=18,
            color=(0.4, 0.8, 1, 1),
            bold=True,
            halign='center'
        )
        self.score_x_label.bind(size=self.score_x_label.setter('text_size'))
        
        self.score_o_label = Label(
            text="IA O: 0",
            font_size=18,
            color=(1, 0.4, 0.6, 1),
            bold=True,
            halign='center'
        )
        self.score_o_label.bind(size=self.score_o_label.setter('text_size'))
        
        score_box.add_widget(self.score_x_label)
        score_box.add_widget(self.score_o_label)
        self.root.add_widget(score_box)
        
        # Boutons de contrôle
        button_box = BoxLayout(size_hint=(1, 0.1), spacing=15)
        
        restart_button = AnimatedButton(
            text="NOUVELLE PARTIE",
            font_size=18,
            font_name='Roboto',
            bold=True,
            background_color=(0.2, 0.7, 0.3, 1),
            color=(1, 1, 1, 1),
            background_normal='',
            on_press=self.restart_game
        )
        
        exit_button = AnimatedButton(
            text="QUITTER",
            font_size=18,
            font_name='Roboto',
            bold=True,
            background_color=(0.8, 0.2, 0.2, 1),
            color=(1, 1, 1, 1),
            background_normal='',
            on_press=self.exit_game
        )
        
        button_box.add_widget(restart_button)
        button_box.add_widget(exit_button)
        self.root.add_widget(button_box)
        
        # Initialisation du jeu
        self.init_game()
        
        # Animation d'entrée
        self.animate_entrance()
        
        return self.root
    
    def animate_entrance(self):
        """Animation d'entrée des éléments"""
        for i in range(3):
            for j in range(3):
                button = self.buttons[i][j]
                button.opacity = 0
                button.scale = 0.5
                delay = (i * 3 + j) * 0.05
                Clock.schedule_once(
                    lambda dt, b=button: self.animate_cell_entrance(b),
                    delay
                )
    
    def animate_cell_entrance(self, cell):
        """Animation d'entrée d'une cellule"""
        anim = Animation(opacity=1, scale=1, duration=0.3, t='out_back')
        anim.start(cell)
    
    def animate_symbol(self, button, symbol):
        """Animation d'apparition d'un symbole"""
        button.text = symbol
        button.font_size = 0
        anim = Animation(font_size=80, duration=0.3, t='out_back')
        anim.start(button)
    
    def init_game(self):
        """Initialise l'état du jeu"""
        self.current_player = "X"
        self.human_symbol = self.symbol_spinner.text
        self.ai_symbol = "O" if self.human_symbol == "X" else "X"
        
        # Conversion du niveau de difficulté
        difficulty_map = {
            'Facile': 'easy',
            'Difficile': 'difficult',
            'Très Difficile': 'très_difficile'
        }
        self.ai = TicTacToeAI(
            level=difficulty_map[self.difficulty_spinner.text],
            ai_symbol=self.ai_symbol
        )
        
        self.score_X = 0
        self.score_O = 0
        self.game_over = False
        self.update_display()
        
        # Si l'IA commence
        if self.current_player == self.ai_symbol:
            Clock.schedule_once(lambda dt: self.make_ai_move(), 0.5)
    
    def apply_config(self, instance):
        """Applique la nouvelle configuration avec animation"""
        # Animation du bouton
        anim = Animation(background_color=(0, 0.9, 0.5, 1), duration=0.2) + \
               Animation(background_color=(0.2, 0.6, 0.9, 1), duration=0.2)
        anim.start(instance)
        
        # Redémarrage avec délai
        Clock.schedule_once(lambda dt: self.restart_game(None), 0.4)
    
    def on_button_press(self, button):
        """Gère le clic sur une case avec animations"""
        if self.game_over or self.current_player != self.human_symbol:
            return
        
        # Trouver la case cliquée
        for i in range(3):
            for j in range(3):
                if self.buttons[i][j] == button and button.text == "":
                    # Animation de la cellule
                    self.animate_symbol(button, self.human_symbol)
                    button.color = (0.4, 0.8, 1, 1) if self.human_symbol == "X" else (1, 0.4, 0.6, 1)
                    
                    # Vérifier la victoire avec délai
                    Clock.schedule_once(lambda dt: self.check_move_result(i, j), 0.3)
                    break
    
    def check_move_result(self, i, j):
        """Vérifie le résultat du mouvement"""
        # Vérifier la victoire
        if self.check_win(self.human_symbol):
            self.handle_win(self.human_symbol)
            return
        
        # Vérifier le match nul
        if self.check_tie():
            self.handle_tie()
            return
        
        # Passer à l'IA
        self.current_player = self.ai_symbol
        self.update_display()
        
        # L'IA joue avec délai
        Clock.schedule_once(lambda dt: self.make_ai_move(), 0.5)
    
    def make_ai_move(self):
        """Fait jouer l'IA avec animation"""
        if self.game_over or self.current_player != self.ai_symbol:
            return
        
        # Animation "réflexion"
        self.status_label.text = "IA RÉFLÉCHIT..."
        anim_thinking = Animation(color=(0.8, 0.8, 0.2, 1), duration=0.5) + \
                       Animation(color=(1, 1, 0.5, 1), duration=0.5)
        anim_thinking.start(self.status_label)
        
        # Obtenir le mouvement de l'IA avec délai
        Clock.schedule_once(lambda dt: self.execute_ai_move(), 1)
    
    def execute_ai_move(self):
        """Exécute le mouvement de l'IA"""
        board_state = [[self.buttons[i][j].text for j in range(3)] for i in range(3)]
        move = self.ai.get_move(board_state)
        
        if move:
            i, j = move
            button = self.buttons[i][j]
            
            # Animation de l'IA
            self.animate_symbol(button, self.ai_symbol)
            button.color = (0.4, 0.8, 1, 1) if self.ai_symbol == "X" else (1, 0.4, 0.6, 1)
            
            # Vérifier le résultat
            Clock.schedule_once(lambda dt: self.check_ai_move_result(i, j), 0.3)
    
    def check_ai_move_result(self, i, j):
        """Vérifie le résultat du mouvement de l'IA"""
        # Vérifier la victoire
        if self.check_win(self.ai_symbol):
            self.handle_win(self.ai_symbol)
            return
        
        # Vérifier le match nul
        if self.check_tie():
            self.handle_tie()
            return
        
        # Passer au joueur humain
        self.current_player = self.human_symbol
        self.update_display()
    
    def check_win(self, symbol):
        """Vérifie si un symbole a gagné"""
        # Lignes
        for i in range(3):
            if all(self.buttons[i][j].text == symbol for j in range(3)):
                self.highlight_winning_cells([(i, 0), (i, 1), (i, 2)])
                return True
        
        # Colonnes
        for j in range(3):
            if all(self.buttons[i][j].text == symbol for i in range(3)):
                self.highlight_winning_cells([(0, j), (1, j), (2, j)])
                return True
        
        # Diagonales
        if all(self.buttons[i][i].text == symbol for i in range(3)):
            self.highlight_winning_cells([(0, 0), (1, 1), (2, 2)])
            return True
        if all(self.buttons[i][2-i].text == symbol for i in range(3)):
            self.highlight_winning_cells([(0, 2), (1, 1), (2, 0)])
            return True
        
        return False
    
    def highlight_winning_cells(self, cells):
        """Met en évidence les cases gagnantes avec animation"""
        for (i, j) in cells:
            button = self.buttons[i][j]
            button.win_highlight = True
            
            # Animation de pulsation
            anim = Animation(scale=1.1, duration=0.3) + \
                   Animation(scale=1, duration=0.3)
            anim.repeat = True
            anim.start(button)
    
    def check_tie(self):
        """Vérifie s'il y a match nul"""
        return all(self.buttons[i][j].text != "" for i in range(3) for j in range(3))
    
    def handle_win(self, winner):
        """Gère une victoire avec effets spéciaux"""
        self.game_over = True
        
        if winner == "X":
            self.score_X += 1
            winner_text = "JOUEUR X" if self.human_symbol == "X" else "IA X"
            color = (0.4, 0.8, 1, 1)
        else:
            self.score_O += 1
            winner_text = "JOUEUR O" if self.human_symbol == "O" else "IA O"
            color = (1, 0.4, 0.6, 1)
        
        # Animation de victoire
        self.status_label.text = f"{winner_text} GAGNE!"
        anim = Animation(color=color, font_size=28, duration=0.5, t='out_back') + \
               Animation(font_size=26, duration=0.5, t='out_back')
        anim.repeat = True
        anim.start(self.status_label)
        
        # Effet de particules
        self.create_victory_particles()
        
        self.update_score_display()
    
    def create_victory_particles(self):
        """Crée un effet de particules pour la victoire"""
        self.particle_effect = ParticleEffect(self.root)
        self.particle_effect.create_particles(30)
        Clock.schedule_interval(self.particle_effect.update, 1/60.)
        
        # Arrêter les particules après 3 secondes
        Clock.schedule_once(lambda dt: self.stop_particles(), 3)
    
    def stop_particles(self):
        """Arrête l'effet de particules"""
        if self.particle_effect:
            Clock.unschedule(self.particle_effect.update)
            self.root.canvas.after.clear()
    
    def handle_tie(self):
        """Gère un match nul avec animation"""
        self.game_over = True
        self.status_label.text = "MATCH NUL!"
        
        # Animation
        anim = Animation(color=(1, 0.8, 0, 1), duration=1, t='in_out_quad')
        anim.start(self.status_label)
    
    def update_display(self):
        """Met à jour l'affichage"""
        if not self.game_over:
            player_text = "À VOUS" if self.current_player == self.human_symbol else "À L'IA"
            self.status_label.text = f"{player_text} - TOUR: {self.current_player}"
            
            color = (0.4, 0.8, 1, 1) if self.current_player == "X" else (1, 0.4, 0.6, 1)
            Animation(color=color, duration=0.3).start(self.status_label)
    
    def update_score_display(self):
        """Met à jour l'affichage des scores avec animation"""
        human_score = self.score_X if self.human_symbol == "X" else self.score_O
        ai_score = self.score_O if self.ai_symbol == "O" else self.score_X
        
        self.score_x_label.text = f"JOUEUR {self.human_symbol}: {human_score}"
        self.score_o_label.text = f"IA {self.ai_symbol}: {ai_score}"
        
        # Animation des scores
        anim_x = Animation(font_size=22, duration=0.2) + Animation(font_size=18, duration=0.2)
        anim_o = Animation(font_size=22, duration=0.2) + Animation(font_size=18, duration=0.2)
        anim_x.start(self.score_x_label)
        anim_o.start(self.score_o_label)
    
    def restart_game(self, instance):
        """Redémarre une nouvelle partie avec animation"""
        # Animation de transition
        anim_container = Animation(opacity=0.5, duration=0.2) + \
                        Animation(opacity=1, duration=0.2)
        anim_container.start(self.board_layout)
        
        # Réinitialiser les cellules
        for i in range(3):
            for j in range(3):
                button = self.buttons[i][j]
                button.win_highlight = False
                Animation.cancel_all(button)
                button.text = ""
                button.font_size = 0
                button.background_color = (0.2, 0.2, 0.3, 0.9)
                button.color = (1, 1, 1, 1)
                button.scale = 1
        
        # Réinitialiser avec la configuration actuelle
        self.current_player = "X"
        self.human_symbol = self.symbol_spinner.text
        self.ai_symbol = "O" if self.human_symbol == "X" else "X"
        
        difficulty_map = {
            'Facile': 'easy',
            'Difficile': 'difficult',
            'Très Difficile': 'très_difficile'
        }
        self.ai = TicTacToeAI(
            level=difficulty_map[self.difficulty_spinner.text],
            ai_symbol=self.ai_symbol
        )
        
        self.game_over = False
        
        # Animation d'entrée des cellules
        Clock.schedule_once(lambda dt: self.animate_entrance(), 0.4)
        Clock.schedule_once(lambda dt: self.update_display(), 0.5)
        
        # Si l'IA commence
        if self.current_player == self.ai_symbol:
            Clock.schedule_once(lambda dt: self.make_ai_move(), 1)
    
    def exit_game(self, instance):
        """Quitte l'application avec animation"""
        # Animation de sortie
        anim = Animation(opacity=0, duration=0.5, t='in_out_quad')
        anim.start(self.root)
        Clock.schedule_once(lambda dt: App.get_running_app().stop(), 0.5)

if __name__ == "__main__":
    TicTacToeApp().run()