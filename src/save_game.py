import json
import os
import pygame
from item import BloodBerry, Seed, SourBerry, BloodPotion, HealingPotion, PoisonPotion
from item_stand import ItemStand
from cauldron import Cauldron
from bush import Bush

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
                d.append([[sprite.name], [sprite.rect.x, sprite.rect.y], [s.name for s in sprite.items]])
            elif sprite.name == "item_stand" and sprite.item:
                d.append([[sprite.name], [sprite.rect.x, sprite.rect.y], [sprite.item.name, sprite.quantity, sprite.price_per_unit]])
            else:
                d.append([[sprite.name], [sprite.rect.x, sprite.rect.y]])
    return d

def save_game(player, inventory, shop_sprites, map_sprites, all_items, bushes):

    shop_x, shop_y = get_shop_position(map_sprites)
    bush_data = get_sprite_list(bushes)
    for b in bush_data:
        b[1][0] -= shop_x
        b[1][1] -= shop_y

    data = {
        "shop_name": player.shop_name,
        "coins": player.coins,
        "inventory": get_inventory_dict(inventory), # saves the slot of the item and quantity
        "shop_sprites": get_sprite_list(shop_sprites), # holds locations
        "map_sprites": get_sprite_list(map_sprites),
        "all_items": get_sprite_list(all_items),
        "bushes": bush_data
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
    return inventory


def get_shop_position(map_sprites):
    for sprite in map_sprites:
        if sprite.name == "shop":
            return sprite.rect.x, sprite.rect.y
    return 0,0


def fill_sprites(file_dict, sprites_list, sprites, all_items):

    for s in file_dict[sprites_list]:
        if not s:
            continue

        if s[0][0] == "bush":
            if sprites_list == "bushes":
                bush = Bush()
                x, y = s[1][0], s[1][1]
                bush.rect.x = int(x)
                bush.rect.y = int(y)
                sprites.add(bush)
            continue

        # create the item (or bush)
        if s[0][0] in ITEMS:
            sprite = create_item(s[0][0])
            if sprite is None:
                print("create_item returned None for:", s)
                continue

            if s[0][0] == "cauldron":
                x, y = s[1][0], s[1][1]
                sprite.rect.x = int(x)
                sprite.rect.y = int(y)
                sprites.add(sprite)
                all_items.add(sprite)
                if len(s) > 2:
                    # add each item of the cauldron back
                    for item_name in s[2]:
                        item = create_item(item_name)
                        item.allow_pickup = False
                        item.allow_click_to_move = False
                        item.inside_inventory = False
                        item.inside_cauldron = True
                        to_add = sprite.add_item(item)
                        sprites.add(to_add)
                        all_items.add(to_add)
                        sprite.item_counts[item_name] += 1

            # add item, amount, and price back to stands
            elif s[0][0] == "item_stand":
                x, y = s[1][0], s[1][1]
                sprite.rect.x = int(x)
                sprite.rect.y = int(y)
                sprites.add(sprite)
                all_items.add(sprite)
                if len(s) > 2:
                    item_name, amount, ppu = s[2]
                    item = create_item(item_name)
                    to_add = sprite.add_item(item)
                    to_add.for_sale = True
                    to_add.allow_click_to_move = False
                    sprites.add(to_add)
                    all_items.add(to_add)
                    sprite.quantity = amount
                    sprite.price_per_unit = int(ppu)

            else:
                x, y = s[1][0], s[1][1]
                sprite.rect.x = int(x)
                sprite.rect.y = int(y)
                sprites.add(sprite)
                all_items.add(sprite)
    return sprites


def set_sprites(file_dict, player, start_screen, inventory, shop_sprites, map_sprites, all_items, bushes):
    if file_dict is None:
        return player, start_screen, inventory, shop_sprites, map_sprites, all_items, bushes
    
    print("keys:", list(file_dict.keys()))
    print("inventory:", file_dict.get("inventory"))
    print("map:", file_dict.get("map_sprites"))
    print("bushes:", file_dict.get("bushes"))
    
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
            case "bushes":
                old_groups = set()
                if file_dict["bushes"]:
                    for old in bushes.sprites():
                        old_groups.update(old.groups())
                        old.kill()
                bushes = fill_sprites(file_dict, "bushes", bushes, all_items)
                shop_x, shop_y = get_shop_position(map_sprites)
                for bush in bushes:
                    bush.rect.x += shop_x
                    bush.rect.y += shop_y
                for group in old_groups:
                    group.add(bushes)
                map_sprites.add(bushes)

    return player, start_screen, inventory, shop_sprites, map_sprites, all_items, bushes

    


    
    
