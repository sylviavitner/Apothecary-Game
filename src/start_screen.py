import pygame
from button import Button

class StartScreen():
    def __init__(self, screen):
        self.font = pygame.font.SysFont("opensans", 49)
        self.start = True
        self.name_submitted = False
        self.text = self.font.render("Enter shop name: ", True, (255, 255, 235))
        self.offset = 200
        self.rect = self.text.get_rect(center=screen.get_rect().center)
        self.rect.y -= self.offset

        self.or_text = self.font.render("OR", True, (255, 255, 235))
        self.or_rect = self.or_text.get_rect(center=screen.get_rect().center)
        self.or_rect.y -= self.offset // 4

        self.load_button = Button(img="assets/load.png", x_pos=self.rect.x, 
                                  y_pos=self.rect.y + self.offset * 2, 
                                  type="load", scale=4, num_frames=1)
        self.load_button.show = True
        self.load_button.rect = self.load_button.image.get_rect(center=(screen.get_rect().centerx, 
                                                               self.load_button.rect.y))
        

    def draw(self, screen, player, current_time):
        cursor = "_" if (current_time // 500) % 2 == 0 else ""
        self.rect = self.text.get_rect(center=screen.get_rect().center)
        self.rect.y -= self.offset
        self.text = self.font.render(f"Enter shop name: {player.shop_name}{cursor}", True, (255, 255, 235))
        # load text and image
        screen.blit(self.text, self.rect)
        screen.blit(self.or_text, self.or_rect)
        screen.blit(self.load_button.image, self.load_button.rect)