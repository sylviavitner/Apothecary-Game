import pygame
from sprite import Sprite

class Item(Sprite):
    def __init__(self, img, name, x=0, y=0, stack_size=100, inside_inventory=True, size=32, num_frames=2):
        super().__init__(img, size, num_frames=num_frames, x_pos=x, y_pos=x, scale=3)
        self.name = name # red_berry, seed, purple_berry, item_stand, flask, cauldron
        self.stack_size = stack_size
        self.inside_inventory = inside_inventory
        self.slot_index = -1 # -1 for not in inventory, 0-29  for slots
        self.allow_click_to_move = False
        self.allow_pickup = False
        self.is_ingredient = False # only berry and seeds
        self.market_price = 10 # default in case
        self.display_name = ""

    def make_copy(self):
        try:
            return self.make_copy()
        except Exception:
            print(f"make_copy not implemented for {self.name}")


    # creates a new instance of the item and adds the amount to inventory
    def add_to_inventory(self, inventory, amount=1):
        item = self.make_copy()
        inventory.add(item, amount)
        return item

    # set x and y coords of item
    def set_position(self, x, y):
        self.rect.x = x
        self.rect.y = y

    # for clicking items and moving them (in or out of inventory/map)
    def handle_event(self, event, inventory, player, sprites, growables, all_items):

        # for getting input for item stand price and quantity
        if event.type == pygame.KEYDOWN:
            if self.name != "item_stand":
                return sprites
            else:
                self.handle_text_input(event, inventory, player, all_items)

        if event.type != pygame.MOUSEBUTTONDOWN:
            return sprites

        # left click
        elif event.button == 1:

            # moving an item inside inventory
            if self.inside_inventory:
                # toggle allow click to move and interaction frame
                if self.rect.collidepoint(event.pos):
                    if not self.allow_click_to_move:
                        self.allow_click_to_move = True
                        self.set_frame(1)
                    else:
                        self.allow_click_to_move = False
                        self.set_frame(0)

                # if an item is clicked
                elif self.allow_click_to_move:
                    for item in all_items:
                        if item.rect.collidepoint(event.pos) and item.inside_inventory:
                            self.allow_click_to_move = False
                            self.set_frame(0)
                            return sprites
                            # will need to swap items in inventory

                    # Placing items from inventory onto map (or shop)
                    new_item = self.make_copy()
                    new_item.inside_inventory = False
                    new_item.time_placed = pygame.time.get_ticks()
                    new_item.set_position(event.pos[0] - self.size, event.pos[1] - self.size)
                    sprites.add(new_item)
                    all_items.add(new_item)
                    inventory.remove(self, 1)

                    if new_item.name == "seed":
                        growables.add(new_item)
                    
                    self.allow_click_to_move = False
                    self.set_frame(0) # set back to original frame

        return sprites



# Individual (less complicated) items:
# blood berry, seed, sour berry, potions


# red berry
class BloodBerry(Item):
    def __init__(self):
        super().__init__("assets/red_berry.png", "red_berry")
        self.market_price = 10
        self.is_ingredient = True
        self.display_name = "Blood Berry"

    def make_copy(self):
        return BloodBerry()

import bush as bush

# seed
class Seed(Item):

    def __init__(self):
        super().__init__("assets/seed.png", "seed")
        self.cooldown = 3000
        self.market_price = 15
        self.is_ingredient = True
        self.display_name = "Seed"

    def make_copy(self):
        return Seed()

    def grow_bush(self, current_time):
        if not self.inside_inventory and current_time - self.time_placed >= self.cooldown:
            b = bush.Bush("assets/bush.png", self.rect.x - self.size, self.rect.y - self.size)
            b.last_harvested = current_time
            b.has_berries = False
            b.can_harvest = False
            b.set_frame(0)
            return b
        return None


# purple berry
class SourBerry(Item):
    def __init__(self):
        super().__init__("assets/purple_berry.png", "purple_berry")
        self.market_price = 25
        self.is_ingredient = True
        self.display_name = "Sour Berry"

    def make_copy(self):
        return SourBerry()

# blood potion
class BloodPotion(Item):
    def __init__(self, x=0, y=0, inside_inventory=False):
        super().__init__("assets/red_potion.png", "red_potion", x=x, y=y, inside_inventory=inside_inventory)
        self.market_price = 100
        self.recipe = {"red_berry": 3}
        self.display_name = "Blood Potion"
    
    def make_copy(self):
        return BloodPotion(inside_inventory=self.inside_inventory)

# healing potion
class HealingPotion(Item):
    def __init__(self, x=0, y=0, inside_inventory=False):
        super().__init__("assets/purple_potion.png", "purple_potion", x=x, y=y, inside_inventory=inside_inventory)
        self.market_price = 150
        self.recipe = {"red_berry": 1, "purple_berry": 2}
        self.display_name = "Healing Potion"

    def make_copy(self):
        return HealingPotion(inside_inventory=self.inside_inventory)

# poison potion
class PoisonPotion(Item):
    def __init__(self, x=0, y=0, inside_inventory=False):
        super().__init__("assets/green_potion.png", "green_potion", x=x, y=y, inside_inventory=inside_inventory)
        self.market_price = 200
        self.recipe = {"red_berry": 1, "purple_berry": 1, "seed": 1}
        self.display_name = "Poison Potion"

    def make_copy(self):
        return PoisonPotion(inside_inventory=self.inside_inventory)