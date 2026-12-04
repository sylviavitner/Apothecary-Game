import pygame
from item import Item, BloodPotion, HealingPotion, PoisonPotion

# cauldron
class Cauldron(Item):
    def __init__(self, size=32, x=0, y=0, inside_inventory=False):
        super().__init__("assets/cauldron.png", "cauldron", x=x, y=y, stack_size=1, inside_inventory=inside_inventory, size=size)
        self.market_price = 100 # shop price and reccomended selling price
        self.name = "cauldron"
        self.rect.x = x # fix if time. can't figure out why sprite isn't setting it
        self.rect.y = y
        self.potions = ["red_potion", "purple_potion", "green_potion"]
        self.items = pygame.sprite.Group()
        self.item_counts = {
            "red_berry": 0,
            "purple_berry": 0,
            "seed": 0
        }
        self.recipes = self.get_recipes()
        self.to_remove = [] # for sprites to remove after crafting
        self.display_name = "Cauldron"

    def get_recipes(self):
        potions = pygame.sprite.Group(BloodPotion(), HealingPotion(), PoisonPotion())
        recipes = {}
        for p in potions:
            recipes[p.name] = p.recipe
            p.kill()
        return recipes

    #def count_sprite_collisions(self, sprites):
        #self.sprites = pygame.sprite.Group() # reset every time so when player picks up it won't stay in the list
        #for s in sprites:
            #if not s.is_ingredient:
                #continue
            #elif pygame.sprite.collide_rect(self, s):
                #self.item_counts[s.name] += 1

    def craft_potion(self, sprites, all_items):
        for recipe in self.recipes:
            can_craft = True
            to_remove = {}
            #self.count_sprite_collisions() # recount each time so items aren't reused
            for item in self.recipes[recipe]:
                if self.item_counts[item] >= self.recipes[recipe][item]:
                    to_remove[item] = self.recipes[recipe][item]
                else:
                    to_remove = {}
                    can_craft = False
                    continue

            if can_craft:
                match recipe:
                    case "red_potion":
                        potion = BloodPotion(self.rect.x + self.size*self.scale, self.rect.y)
                    case "purple_potion":
                        potion = HealingPotion(self.rect.x + self.size*self.scale, self.rect.y)
                    case "green_potion":
                        potion = PoisonPotion(self.rect.x + self.size*self.scale, self.rect.y)

                for itm in to_remove:
                    self.remove_item(itm, to_remove[item])
                    self.item_counts[item] -= 1
                
                sprites.add(potion)
                all_items.add(potion)

    def add_item(self, to_add, quantity=1):
        if to_add:
            item = to_add.make_copy()
            if item.name in ["red_berry", "purple_berry", "seed"]:
                item.inside_inventory = False
                item.inside_cauldron = True
                item.allow_pickup = False
                item.set_position(self.rect.x, self.rect.y - (item.size * item.scale // 2)) # stack on top for now 
                self.item_counts[to_add.name] += quantity
                self.items.add(item)
                return item
        return None

    def remove_item(self, to_remove, amount=1):
        remaining = amount
        for item in self.items:
            if item.name == to_remove:
                self.item_counts[item.name] -= 1
                item.kill()
                remaining -= 1
            if remaining <= 0:
                return

    def make_copy(self):
        return Cauldron(x=self.rect.x, y=self.rect.y, inside_inventory=self.inside_inventory)