"""
Agar.io на Pygame
Клон популярной игры, где игрок собирает точки и растёт.

Автор: Диана
GitHub: https://github.com/dianaLoki
"""

import pygame
import random
import sys

# Инициализация Pygame
pygame.init()
pygame.mixer.init()


class Player:
    """Класс игрока. Управляет положением и размером круга."""

    def __init__(self, menu):
        self.menu = menu
        self.player_color = (253, 190, 242)  # Розовый цвет
        self.radius = 25  # Начальный радиус
        self.center = (menu.SIZE[0] / 2, menu.SIZE[1] / 2)
        self.x, self.y = self.center  # Начальная позиция — центр экрана

    def initialise_player(self):
        """Отрисовывает игрока на экране."""
        pygame.draw.circle(self.menu.SCREEN, self.player_color, (self.x, self.y), self.radius)


class MainMenuObject:
    """Базовый класс для всех объектов меню (кнопки, точки, текст)."""

    def __init__(self, screen, color, coords):
        self.screen = screen
        self.color = color
        self.coords = coords

    def draw(self):
        """Метод отрисовки. Переопределяется в дочерних классах."""
        pass


class Point(MainMenuObject):
    """Собираемая точка. При столкновении с игроком увеличивает его радиус."""

    def __init__(self, screen, color, coords):
        self.x, self.y = coords
        self.radius = 5  # Размер точки
        self.rect = pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )
        super().__init__(screen, color, coords)

    def draw(self):
        """Рисует точку как круг."""
        pygame.draw.circle(self.screen, self.color, (self.x, self.y), self.radius)

    def update_rect(self):
        """Обновляет прямоугольник коллизии после движения."""
        self.rect = pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )


class Button(MainMenuObject):
    """Кнопка интерфейса (прямоугольник)."""

    def __init__(self, screen, color, coords):
        self.size = (350, 55)  # Ширина и высота кнопки
        self.rect = pygame.Rect(
            coords[0] - (self.size[0] // 2),
            coords[1] - (self.size[1] // 2),
            self.size[0],
            self.size[1]
        )
        super().__init__(screen, color, coords)

    def draw(self):
        """Рисует кнопку как залитый прямоугольник."""
        pygame.draw.rect(self.screen, self.color, self.rect)


class MainMenuText(MainMenuObject):
    """Текст в меню."""

    def __init__(self, screen, coords, text, size=33, color=(0, 0, 0)):
        self.font = pygame.font.Font(None, size)
        self.surface = self.font.render(text, True, color)
        super().__init__(screen, color, coords)

    def draw(self):
        """Рисует текст на экране."""
        self.screen.blit(self.surface, self.coords)


class Menu:
    """Базовый класс для всех меню. Содержит настройки экрана."""

    SIZE = (1000, 820)  # Размер окна
    BACKGROUND_COLOR = (255, 255, 255)  # Белый фон
    SCREEN = pygame.display.set_mode(SIZE)
    POINT_COLORS = [
        (9, 0, 245), (227, 138, 255), (49, 140, 58),
        (255, 247, 15), (255, 141, 46), (152, 0, 245), (255, 36, 47)
    ]  # Цвета точек

    def initialize_display(self):
        """Очищает экран и обновляет дисплей."""
        self.SCREEN.fill(self.BACKGROUND_COLOR)
        pygame.display.update()


class MainMenu(Menu):
    """Главное меню игры."""

    BUTTON_COLOR = (122, 191, 255)  # Голубой цвет кнопки

    def __init__(self):
        # 70 случайных точек для фона
        self.points = [Point(self.SCREEN, random.choice(self.POINT_COLORS),
                             (random.randint(0, 1000), random.randint(0, 900))) for _ in range(70)]
        # Кнопка старта
        self.start_button = Button(self.SCREEN, self.BUTTON_COLOR, (self.SIZE[0] / 2, self.SIZE[1] / 2 + 130))
        # Текст на кнопке
        self.main_start_text = MainMenuText(self.SCREEN, (self.SIZE[0] / 2 - 159, self.SIZE[1] / 2 + 125),
                                            'Нажмите, чтобы начать игру', color=(255, 255, 255))
        # Заголовок игры
        self.title = MainMenuText(self.SCREEN, (self.SIZE[0] / 2 - 120, self.SIZE[1] / 2 - 150),
                                  'Agar.io', size=100, color=(122, 191, 255))

    def initialize_display(self):
        """Отрисовывает главное меню."""
        self.SCREEN.fill(self.BACKGROUND_COLOR)
        for point in self.points:
            point.draw()
        self.start_button.draw()
        self.main_start_text.draw()
        self.title.draw()


class GameMenu(Menu):
    """Игровой процесс."""

    def __init__(self):
        self.player = Player(self)  # Создаём игрока
        # 700 точек для сбора
        self.points = [Point(self.SCREEN, random.choice(self.POINT_COLORS),
                             (random.randint(0, 1000), random.randint(0, 900))) for _ in range(700)]
        self.generation_interval = 200  # Новая точка каждые 200 мс
        self.last_point_generation = 0

    def initialize_display(self):
        """Отрисовывает игровое поле."""
        self.SCREEN.fill(self.BACKGROUND_COLOR)
        for point in self.points:
            point.draw()
        self.player.initialise_player()

    def generate_new_point(self):
        """Создаёт новую точку с края экрана."""
        side = random.randint(0, 3)  # 0:верх, 1:право, 2:низ, 3:лево

        if side == 0:  # Верх
            x = random.randint(0, self.SIZE[0])
            y = -5
        elif side == 1:  # Право
            x = self.SIZE[0] + 5
            y = random.randint(0, self.SIZE[1])
        elif side == 2:  # Низ
            x = random.randint(0, self.SIZE[0])
            y = self.SIZE[1] + 5
        else:  # Лево
            x = -5
            y = random.randint(0, self.SIZE[1])

        new_point = Point(self.SCREEN, random.choice(self.POINT_COLORS), (x, y))
        self.points.append(new_point)

    def handle_player_move(self):
        """Обрабатывает движение игрока, коллизии и генерацию точек."""
        keys = pygame.key.get_pressed()
        speed = 1  # Скорость движения
        screen_width = self.SIZE[0]
        screen_height = self.SIZE[1]
        prev_x, prev_y = self.player.x, self.player.y

        # Движение с проверкой границ
        if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and self.player.x - speed > self.player.radius:
            self.player.x -= speed
        if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and self.player.x + speed < screen_width - self.player.radius:
            self.player.x += speed
        if (keys[pygame.K_UP] or keys[pygame.K_w]) and self.player.y - speed > self.player.radius:
            self.player.y -= speed
        if (keys[pygame.K_DOWN] or keys[pygame.K_s]) and self.player.y + speed < screen_height - self.player.radius:
            self.player.y += speed

        # Смещение всех точек при движении игрока (эффект камеры)
        dx = self.player.x - prev_x
        dy = self.player.y - prev_y

        for point in self.points:
            point.x -= dx
            point.y -= dy
            point.update_rect()

            # Телепортация точек при выходе за границы
            if point.x < -point.radius:
                point.x = screen_width + point.radius
            elif point.x > screen_width + point.radius:
                point.x = -point.radius
            if point.y < -point.radius:
                point.y = screen_height + point.radius
            elif point.y > screen_height + point.radius:
                point.y = -point.radius

        # Проверка столкновений (сбор точек)
        player_rect = pygame.Rect(
            self.player.x - self.player.radius,
            self.player.y - self.player.radius,
            self.player.radius * 2,
            self.player.radius * 2
        )

        points_to_remove = []
        for point in self.points:
            if player_rect.colliderect(point.rect):
                points_to_remove.append(point)
                self.player.radius += 0.1  # Увеличение радиуса

        # Удаление собранных точек
        for point in points_to_remove:
            if point in self.points:
                self.points.remove(point)

        # Генерация новых точек по таймеру
        current_time = pygame.time.get_ticks()
        if current_time - self.last_point_generation > self.generation_interval:
            self.generate_new_point()
            self.last_point_generation = current_time

        # Поддержание количества точек на уровне 700
        if len(self.points) < 700:
            points_to_generate = 700 - len(self.points)
            for _ in range(points_to_generate):
                self.generate_new_point()


class Main:
    """Главный класс игры. Управляет состояниями и игровым циклом."""

    def __init__(self):
        self.running = True
        self.state = 'main_menu'  # Текущее состояние: 'main_menu' или 'game_menu'
        self.main_menu = MainMenu()
        self.game_menu = GameMenu()
        self.clock = pygame.time.Clock()

    def handle_main_menu_events(self, event):
        """Обрабатывает события в главном меню."""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.main_menu.start_button.rect.collidepoint(event.pos):
                self.state = 'game_menu'  # Переход в игру

    def handle_game_menu_events(self, event):
        """Обрабатывает события в игре."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state = 'main_menu'  # Возврат в меню по ESC

    def start(self):
        """Главный игровой цикл."""
        while self.running:
            # Обработка событий
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if self.state == 'main_menu':
                    self.handle_main_menu_events(event)
                elif self.state == 'game_menu':
                    self.handle_game_menu_events(event)

            # Отрисовка текущего состояния
            if self.state == 'main_menu':
                self.main_menu.initialize_display()
            elif self.state == 'game_menu':
                self.game_menu.initialize_display()
                self.game_menu.handle_player_move()

            pygame.display.update()
            self.clock.tick(60)  # 60 кадров в секунду


# Запуск игры
if __name__ == "__main__":
    play = Main()
    play.start()
    pygame.quit()
    sys.exit()