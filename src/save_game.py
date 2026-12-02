import json
import os
from item import BloodBerry, Seed, SourBerry, BloodPotion, HealingPotion, PoisonPotion
from item_stand import ItemStand
from cauldron import Cauldron

FILENAME = "save.json"
ITEMS = ["blood_berry", "seed", "sour_berry", "item_stand", "cauldron", "blood_potion", "healing_potion", "poison_potion"]

def get_inventory_dict(inventory):
    d = {}
    for i, item_slot in enumerate(inventory.slots):
        if item_slot.item:
            d[i] = (item_slot.item.name, item_slot.quantity)
        else:
            d[i] = None
    return d

def get_sprite_dict(sprites):
    d = {}
    for sprite in sprites:
        d[sprite.name] = (sprite.rect.x, sprite.rect.y)
    return d

def save_game(player, inventory, shop_sprites, map_sprites, all_items):

    # data from player
    data = {
        "shop_name": player.shop_name,
        "coins": player.coins,
        "inventory": get_inventory_dict(inventory), # saves the slot of the item and quantity
        "shop_sprites": get_sprite_dict(shop_sprites), # holds locations
        "map_sprites": get_sprite_dict(map_sprites),
        "all_items": get_sprite_dict(all_items)
    }

    with open("save.json", "w") as f:
        json.dump(data, f)

    print("Saved game")

def load_game():

    if not os.path.exists(FILENAME):
        print("No save")
        return None

    with open(FILENAME, "r") as f:
        return json.load(f)

def create_item(item_name, inside_inventory=False):
   
    item = None

    match item_name:
        case "blood_berry":
            item = BloodBerry()
        case "seed":
            item = Seed()
        case "sour_berry":
            item = SourBerry()
        case "item_stand":
            item = ItemStand()
        case "cauldron":
            item = Cauldron()
        case "blood_potion":
            item = BloodPotion()
        case "healing_potion":
            item = HealingPotion()
        case "poison_potion":
            item = PoisonPotion()

    if inside_inventory and item:
        item.inside_inventory = True

    return item

def fill_inventory(file_dict, inventory):
    for s in file_dict["inventory"]:
        if s:
            if file_dict["inventory"][s]:
                item, amount = file_dict["inventory"][s]
            else:
                item, amount = None, 0
            s = int(s)
            inventory.slots[s].item = create_item(item, inside_inventory=True)
            inventory.slots[s].quantity = amount

def fill_sprites(file_dict, sprites_dict, sprites, all_items):
    for s in file_dict[sprites_dict]:
        if s and s in ITEMS: # dont move non item sprites

            # account for item stands and cauldrons with items**

            x, y = file_dict[sprites_dict][s]
            sprite = create_item(s)
            sprite.rect.x = x
            sprite.rect.y = y
            sprites.add(sprite)
            all_items.add(sprite)


def set_sprites(file_dict, player, start_screen, inventory, shop_sprites, map_sprites, all_items):
    for key in file_dict:
        match key:
            case "shop_name":
                player.shop_name = file_dict[key]
                start_screen.name_submitted = True
            case "coins":
                player.coins = file_dict[key]
            case "inventory":
                inventory = fill_inventory(file_dict, inventory)
            case "shop_sprites":
                shop_sprites = fill_sprites(file_dict, "shop_sprites", shop_sprites, all_items)
            case "map_sprites":
                map_sprites = fill_sprites(file_dict, "map_sprites", map_sprites, all_items)
            case "all items":
                pass

    return player, start_screen, inventory, shop_sprites, map_sprites, all_items

        # TODO: finish load


    
    
