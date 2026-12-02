import pygame
from item import Item

# item stand
class ItemStand(Item):
    def __init__(self, size=32, x=0, y=0, inside_inventory=False):
        super().__init__("assets/item_stand.png", "item_stand", stack_size=1, inside_inventory=inside_inventory, size=size)
        self.stack_size = 1
        self.rect.x = x
        self.rect.y = y
        self.market_price = 50 # shop price and reccomended selling price
        self.name = "item_stand"
        self.item = None
        self.quantity = 0
        self.price_per_unit = 0
        self.font = pygame.font.SysFont("opensans", 20)
        self.prompt_active = False
        self.price_input_active = False
        self.quantity_input_active = False
        self.display_name = "Item Stand"

    def handle_text_input(self, event, inventory, player, all_items):
        if not self.prompt_active:
            return

        # cast to string for input handling
        self.price_per_unit = str(self.price_per_unit)
        self.quantity = str(self.quantity)
        self.start_quantity = self.quantity

        if event.key == pygame.K_BACKSPACE:
            if self.price_input_active:
                self.price_per_unit = self.price_per_unit[:-1]
            elif self.quantity_input_active:
                self.quantity = self.quantity[:-1]

        elif event.key == pygame.K_RETURN or event.key == pygame.K_x:
            # get price input
            if self.price_input_active:
                self.price_input_active = False
                if not self.price_per_unit:
                    self.price_per_unit = 0
                self.price_per_unit = int(self.price_per_unit) # back to int
                self.quantity_input_active = True
            # get quantity input
            elif self.quantity_input_active:
                self.quantity_input_active = False
                if not self.quantity:
                    self.quantity = 1
                self.quantity = int(self.quantity) # back to int
                if self.quantity > inventory.get_item_quantity(self.item.name) + 1:
                    self.quantity = 1
                elif self.quantity == 0:
                    player.pickup_item(self.item, inventory, all_items)
                    self.clear()
                else:
                    inventory.remove_item_by_name(self.item.name, amount=self.quantity - 1) # already removed 1
                
                self.prompt_active = False

        elif event.unicode.isdigit():
            if self.price_input_active:
                self.price_per_unit += event.unicode
            elif self.quantity_input_active:
                self.quantity += event.unicode

    def prompt_user(self):
        self.prompt_active = True
        self.price_input_active = True

    def add_item(self, to_add, quantity=1):
        if to_add:
            item = to_add.make_copy()
            item.inside_inventory = False
            item.for_sale = True
            item.allow_pickup = False
            item.set_position(self.rect.x, self.rect.y - (item.size * item.scale // 2))
            self.item = item
            self.quantity += quantity
            return self.item

    def clear(self):
        self.item = None
        self.quantity = 0
        self.price_per_unit = 0
        self.prompt_active = False
        self.price_input_active = False
        self.quantity_input_active = False

    def draw(self, screen):
        if self.show:
            screen.blit(self.image, (self.rect.x, self.rect.y))

            # draw item and text above
            if self.item:

                current_time = pygame.time.get_ticks()
                cursor = "_" if (current_time // 500) % 2 == 0 else ""

                if self.price_input_active:
                    ppu_string = f"{self.price_per_unit}{cursor}"
                    q_string = f"{self.quantity}"
                elif self.quantity_input_active:
                    ppu_string = f"{self.price_per_unit}"
                    q_string = f"{self.quantity}{cursor}"
                else:
                    ppu_string = f"{self.price_per_unit}"
                    q_string = f"{self.quantity}"    

                quantity_text = self.font.render(f"Quantity: {q_string}", True, (255, 255, 235))
                price_text = self.font.render(f"Price: {ppu_string}", True, (255, 255, 235))
                market_price_text = self.font.render(f"{self.item.display_name} market price: {self.item.market_price}", True, (255, 255, 235))

                # when input is submitted change opacity :)
                if not self.prompt_active:
                    quantity_text.set_alpha(127)
                    price_text.set_alpha(127)

                text_x = self.rect.x
                text_y = self.rect.y - (self.size * self.scale + 50)
                if self.prompt_active:
                    screen.blit(market_price_text, (text_x, text_y))
                screen.blit(price_text, (text_x, text_y + 50))
                screen.blit(quantity_text, (text_x, text_y + 75))

    def make_copy(self):
        return ItemStand(inside_inventory=self.inside_inventory)