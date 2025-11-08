import pygame
import sys
import os

# Inicializar Pygame
pygame.init()

# Configuraciones de pantalla
ANCHO, ALTO = 800, 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Juego con Personaje, Plataformas y Background")
reloj = pygame.time.Clock()

# Colores (por si acaso)
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)

# Cargar background (asumiendo un archivo llamado 'fondo.jpg' en la carpeta Background)
ruta_background = os.path.join("Background", "fondo.jpg")
background = pygame.image.load(ruta_background).convert()
orig_w, orig_h = background.get_size()  # Dimensiones originales: 339x652
scale = ALTO / orig_h  # Escalar para ajustar a la altura de la pantalla
scaled_bg = pygame.transform.scale(background, (int(orig_w * scale), ALTO))
tile_width = scaled_bg.get_width()

# Función para cargar animaciones desde una carpeta


def cargar_animaciones(carpeta, num_frames):
    animaciones = []
    for i in range(1, num_frames + 1):
        ruta = os.path.join("Personaje", carpeta, f"{i}.png")
        imagen = pygame.image.load(ruta).convert_alpha()
        animaciones.append(imagen)
    return animaciones

# Clase Personaje


class Personaje(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # Cargar animaciones (ajusta num_frames según tus sprites)
        self.anim_idle = cargar_animaciones("Idle", 6)  # Ej: 6 frames de idle
        self.anim_walk = cargar_animaciones("Walk", 4)  # Ej: 4 frames de walk
        self.anim_jump = cargar_animaciones("Jump", 3)  # Ej: 3 frames de jump

        self.anim_actual = self.anim_idle  # Animación inicial
        self.frame = 0
        self.image = self.anim_actual[self.frame]
        self.rect = self.image.get_rect()
        self.rect.bottom = ALTO  # Posición inicial en el suelo
        self.rect.x = ANCHO // 2

        # Variables de movimiento
        self.vel_x = 0
        self.vel_y = 0
        self.en_suelo = True
        self.direccion = 1  # 1: derecha, -1: izquierda
        self.estado = "idle"  # idle, walk, jump

        # Animación: velocidades (mayor número = más lento)
        self.anim_speeds = {
            "idle": 10,  # Más lento para idle
            "walk": 5,
            "jump": 8
        }
        self.current_speed = self.anim_speeds["idle"]
        self.anim_timer = 0

        # Constantes
        self.vel_caminar = 5
        self.vel_salto = -15  # Negativo para subir
        self.gravedad = 1

    def update(self):
        # Resetear en_suelo al inicio de cada update
        self.en_suelo = False

        # Aplicar gravedad
        self.vel_y += self.gravedad
        self.rect.y += self.vel_y

        # Movimiento horizontal
        self.rect.x += self.vel_x

        # Mantener dentro de la pantalla (lados)
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > ANCHO:
            self.rect.right = ANCHO

        # Suelo invisible en el borde inferior
        if self.rect.bottom >= ALTO:
            self.rect.bottom = ALTO
            self.vel_y = 0
            self.en_suelo = True
            if self.estado == "jump":
                self.cambiar_estado("idle")

        # Animación con temporizador para ralentizar
        self.anim_timer += 1
        if self.anim_timer >= self.current_speed:
            self.frame = (self.frame + 1) % len(self.anim_actual)
            self.anim_timer = 0

        imagen = self.anim_actual[self.frame]
        if self.direccion == -1:  # Voltear si va a la izquierda
            imagen = pygame.transform.flip(imagen, True, False)
        self.image = imagen

        # Resetear velocidad horizontal si no se mueve
        if self.vel_x == 0 and self.en_suelo:
            self.cambiar_estado("idle")

    def caminar(self, direccion):
        self.vel_x = self.vel_caminar * direccion
        self.direccion = direccion
        if self.en_suelo:
            self.cambiar_estado("walk")

    def parar_caminar(self):
        self.vel_x = 0

    def saltar(self):
        if self.en_suelo:
            self.vel_y = self.vel_salto
            self.en_suelo = False
            self.cambiar_estado("jump")

    def cambiar_estado(self, nuevo_estado):
        if self.estado != nuevo_estado:
            self.estado = nuevo_estado
            self.frame = 0
            self.anim_timer = 0
            self.current_speed = self.anim_speeds[nuevo_estado]
            if nuevo_estado == "idle":
                self.anim_actual = self.anim_idle
            elif nuevo_estado == "walk":
                self.anim_actual = self.anim_walk
            elif nuevo_estado == "jump":
                self.anim_actual = self.anim_jump

# Clase Plataforma


class Plataforma(pygame.sprite.Sprite):
    def __init__(self, x, y, ancho, alto, imagen_nombre="1.png"):
        super().__init__()
        # Cargar imagen de plataforma (desde Plataformas, con nombre especificado)
        ruta_plataforma = os.path.join("Plataformas", imagen_nombre)
        original_image = pygame.image.load(ruta_plataforma).convert_alpha()
        self.image = pygame.transform.scale(original_image, (ancho, alto))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y


# Grupos de sprites
todos_sprites = pygame.sprite.Group()
plataformas = pygame.sprite.Group()

# Crear personaje
personaje = Personaje()
todos_sprites.add(personaje)

# Crear plataformas de ejemplo
# Los valores de la clase plataforma son: posicion en X, en Y, ancho y alto
plataforma1 = Plataforma(200, 500, 200, 50, "1.png")
plataforma3 = Plataforma(400, 400, 200, 50, "9.png")
plataforma2 = Plataforma(680, 300, 150, 100, "12.png")

plataformas.add(plataforma1, plataforma3, plataforma2)
todos_sprites.add(plataformas)

# Loop principal del juego
ejecutando = True
while ejecutando:
    reloj.tick(30)  # FPS

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            ejecutando = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                personaje.saltar()
        elif event.type == pygame.KEYUP:
            if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                personaje.parar_caminar()

    # Controles continuos
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        personaje.caminar(-1)
    elif keys[pygame.K_RIGHT]:
        personaje.caminar(1)
    else:
        personaje.parar_caminar()

    # Actualizar sprites
    todos_sprites.update()

    # Colisiones con plataformas (sin resetear en_suelo aquí, ya se hace en update)
    hits = pygame.sprite.spritecollide(personaje, plataformas, False)
    for hit in hits:
        if personaje.vel_y > 0 and personaje.rect.bottom > hit.rect.top:
            personaje.rect.bottom = hit.rect.top
            personaje.vel_y = 0
            personaje.en_suelo = True
            if personaje.estado == "jump":
                personaje.cambiar_estado("idle")

    # Dibujar background tiled
    for x in range(0, ANCHO, tile_width):
        pantalla.blit(scaled_bg, (x, 0))

    todos_sprites.draw(pantalla)
    pygame.display.flip()

pygame.quit()
sys.exit()
