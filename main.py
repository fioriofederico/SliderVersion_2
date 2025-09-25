import sys
import os
import random
import time
import pygame
from PIL import Image
from PyQt5.QtWidgets import QApplication, QFileDialog

# === CONFIGURAZIONE ===
TEMPO_MOSTRA = 3     # secondi per ogni immagine
FPS = 60
INTERVALLO_SCAN = 5  # ogni quanti secondi controllare nuove immagini


# === FUNZIONI UTILI ===
def scegli_cartella():
    """Apre un dialogo Qt5 per scegliere la cartella immagini."""
    app = QApplication(sys.argv)
    cartella = QFileDialog.getExistingDirectory(None, "Seleziona la cartella delle immagini")
    app.exit()
    return cartella if cartella else None


def carica_immagini(cartella, viste):
    nuove = []
    for file in sorted(os.listdir(cartella)):
        if file.lower().endswith((".webp", ".png", ".jpg", ".jpeg", ".bmp", ".gif")):
            path = os.path.join(cartella, file)
            if path not in viste:  # solo immagini nuove
                try:
                    img = Image.open(path)
                    nuove.append((path, img.copy()))
                    viste.add(path)
                except Exception as e:
                    print(f"Errore con {path}: {e}")
    return nuove


def pygame_image_from_pil(pil_image, screen_size):
    pil_image.thumbnail(screen_size, Image.LANCZOS)
    mode = pil_image.mode
    size = pil_image.size
    data = pil_image.tobytes()
    return pygame.image.fromstring(data, size, mode)


def effetto_dissolvenza(screen, img_surface, tempo, clock):
    for alpha in range(0, 256, 10):
        screen.fill((0, 0, 0))
        temp = img_surface.copy()
        temp.set_alpha(alpha)
        screen.blit(temp, (screen.get_width() // 2 - temp.get_width() // 2,
                           screen.get_height() // 2 - temp.get_height() // 2))
        pygame.display.flip()
        clock.tick(FPS)
    pygame.time.wait(int(tempo * 1000))


def effetto_zoom(screen, img_surface, tempo, clock):
    w, h = img_surface.get_size()
    for scale in range(50, 110, 2):  # zoom dal 50% al 110%
        screen.fill((0, 0, 0))
        new_size = (w * scale // 100, h * scale // 100)
        zoomed = pygame.transform.smoothscale(img_surface, new_size)
        screen.blit(zoomed, (screen.get_width() // 2 - new_size[0] // 2,
                             screen.get_height() // 2 - new_size[1] // 2))
        pygame.display.flip()
        clock.tick(FPS)
    pygame.time.wait(int(tempo * 1000))


def effetto_rotazione(screen, img_surface, tempo, clock):
    for angle in range(0, 361, 10):
        screen.fill((0, 0, 0))
        rotated = pygame.transform.rotate(img_surface, angle)
        rect = rotated.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2))
        screen.blit(rotated, rect)
        pygame.display.flip()
        clock.tick(FPS)
    pygame.time.wait(int(tempo * 1000))


# === MAIN ===
def slideshow(cartella):
    pygame.init()
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    clock = pygame.time.Clock()

    viste = set()
    immagini = []
    ultimo_scan = 0

    running = True
    try:
        while running:
            # controllo eventi (ESC o Q per uscire)
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                        running = False

            # ogni INTERVALLO_SCAN secondi, cerco nuove immagini
            if time.time() - ultimo_scan > INTERVALLO_SCAN:
                nuove = carica_immagini(cartella, viste)
                immagini.extend([img for _, img in nuove])
                ultimo_scan = time.time()

            # se ci sono immagini, mostro la prossima
            if immagini:
                img = immagini.pop(0)
                surf = pygame_image_from_pil(img, screen.get_size())
                effetto = random.choice([effetto_dissolvenza, effetto_zoom, effetto_rotazione])
                effetto(screen, surf, TEMPO_MOSTRA, clock)
            else:
                pygame.time.wait(500)

    except KeyboardInterrupt:
        print("\n⏹️ Slideshow interrotto manualmente.")
    finally:
        pygame.quit()


if __name__ == "__main__":
    cartella = scegli_cartella()
    if cartella:
        slideshow(cartella)
    else:
        print("❌ Nessuna cartella selezionata. Uscita.")
