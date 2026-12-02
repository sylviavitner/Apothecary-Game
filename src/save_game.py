import json
import os

FILENAME = "save.json"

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

def reinit_sprites(loaded_file, player):
    for k, v in loaded_file:
        match k:
            case "shop_name":
                player.shop_name = v
            case "coins":
                player.coins = v
            case "inventory":
                pass
            case "shop_sprites":
                pass
            case "map_sprites":
                pass
            case "all items":
                pass
    return player

        # TODO: finish load


    
    
