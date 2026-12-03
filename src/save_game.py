import json
import os
from item import BloodBerry, Seed, SourBerry, BloodPotion, HealingPotion, PoisonPotion
from item_stand import ItemStand
from cauldron import Cauldron

FILENAME = "save.json"
ITEMS = ["blood_berry", "seed", "sour_berry", "red_berry", "purple_berry", "item_stand", "cauldron", "blood_potion", "healing_potion", "poison_potion"]

def get_inventory_dict(inventory):
    d = {}
    for i, item_slot in enumerate(inventory.slots):
        if item_slot.item:
            d[i] = (item_slot.item.name, item_slot.quantity)
        else:
            d[i] = None
    return d

def get_sprite_list(sprites):
    d = []
    if sprites:
        for sprite in sprites:
            if sprite.name == "cauldron" and sprite.items:
                d.append[sprite.name, [[sprite.rect.x, sprite.rect.y], [s.name for s in sprite.items]]]
            elif sprite.name == "item_stand" and sprite.item:
                d.append[sprite.name, [[sprite.rect.x, sprite.rect.y], sprite.item.name, sprite.quantity, sprite.price_per_unit]]
            else:
                d.append[sprite.name, [sprite.rect.x, sprite.rect.y]]
    return d

def save_game(player, inventory, shop_sprites, map_sprites, all_items):

    # data from player
    data = {
        "shop_name": player.shop_name,
        "coins": player.coins,
        "inventory": get_inventory_dict(inventory), # saves the slot of the item and quantity
        "shop_sprites": get_sprite_list(shop_sprites), # holds locations
        "map_sprites": get_sprite_list(map_sprites),
        "all_items": get_sprite_list(all_items)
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
        case "red_berry":
            item = BloodBerry()
        case "blood_berry":
            item = BloodBerry()
        case "seed":
            item = Seed()
        case "purple_berry":
            item = SourBerry()
        case "sour_berry":
            item = SourBerry()
        case "item_stand":
            item = ItemStand()
        case "cauldron":
            item = Cauldron()
        case "blood_potion":
            item = BloodPotion()
        case "red_potion":
            item = BloodPotion()
        case "healing_potion":
            item = HealingPotion()
        case "purple_potion":
            item = HealingPotion()
        case "poison_potion":
            item = PoisonPotion()
        case "green_potion":
            item = PoisonPotion()


    if inside_inventory and item:
        item.inside_inventory = True

    return item

def fill_inventory(file_dict, inventory, all_items):
    for s in file_dict["inventory"]:
        if s:
            if file_dict["inventory"][s]:
                item, amount = file_dict["inventory"][s]
            else:
                item, amount = None, 0
            s = int(s)
            to_add = create_item(item, inside_inventory=True)
            if to_add:
                to_add.inside_inventory = True
                to_add.slot_index = int(s)
                all_items.add(to_add)
                inventory.slots[s].item = to_add
                inventory.slots[s].quantity = amount


def fill_sprites(file_dict, sprites_list, sprites, all_items):
    for s in file_dict[sprites_list]:
        if s and s[0] in ITEMS:
            sprite = create_item(s[0])
            if s[0] == "cauldron":
                x, y = s[1][0]
                sprite.rect.x = int(x)
                sprite.rect.y = int(y)
                if len(s[1]) > 1:
                    # add each item of the cauldron back
                    for item_name in s[1][1]:
                        item = create_item(item_name)
                        item.allow_pickup = False
                        item.allow_click_to_move = False
                        item.inside_inventory = False
                        item.inside_cauldron = True
                        to_add = sprite.add_item(item)
                        sprites.add(sprite)
                        all_items.add(sprite)
                        sprites.add(to_add)
                        all_items.add(to_add)
                        sprite.item_counts[item_name] += 1

            # add item, amount, and price back to stands
            elif s[0] == "item_stand":
                x, y = s[1][0]
                sprite.rect.x = int(x)
                sprite.rect.y = int(y)
                if len(s[1]) > 2:
                    item_name = file_dict[sprites_list][1][1]
                    amount = file_dict[sprites_list][1][2]
                    ppu = file_dict[sprites_list][1][3]
                    item = create_item(item_name)
                    to_add = sprite.add_item(item)
                    sprites.add(sprite)
                    all_items.add(sprite)
                    sprites.add(to_add)
                    all_items.add(to_add)
                    sprite.quantity = amount
                    sprite.price_per_unit = int(ppu)

            else:
                x, y = s[1][0]
                sprite.rect.x = int(x)
                sprite.rect.y = int(y)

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
                inventory = fill_inventory(file_dict, inventory, all_items)
            case "shop_sprites":
                shop_sprites = fill_sprites(file_dict, "shop_sprites", shop_sprites, all_items)
            case "map_sprites":
                map_sprites = fill_sprites(file_dict, "map_sprites", map_sprites, all_items)
            case "all items":
                pass

    return player, start_screen, inventory, shop_sprites, map_sprites, all_items

        # TODO: finish load


    
    
