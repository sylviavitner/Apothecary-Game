# player class

import pygame

class Player(pygame.sprite.Sprite):
    def __init__(self, img, screen):
        pygame.sprite.Sprite.__init__(self)

        # player vars
        self.images = {
            "right": pygame.image.load(img).convert_alpha(),
            "left": pygame.transform.flip(pygame.image.load(img).convert_alpha(), True, False) # flip img for going left
        }
        self.size = 32
        self.num_frames = 4
        self.moving = False
        self.direction = "right"
        self.scale = 3
        self.speed = 5
        self.frames_list = self.get_frames()
        self.frame_cooldown = 250
        self.rect = self.frames_list[0].get_rect()
        self.map_position = screen.get_rect().center # center sprite
        self.rect.center = self.map_position
        self.frame = 0
        self.image = self.frames_list[self.frame]
        self.last_update = pygame.time.get_ticks()
        
        # to keep track of player movement relative to other objects.
        # other sprites on map move by -dx, -dy * player speed
        self.dx = 0
        self.dy = 0
        # should probably be changed and set in specific item classes
        self.obtainable_items = ["red_berry", "seed", "purple_berry", 
                                 "item_stand", "empty_flask", "cauldron",
                                 "red_potion", "purple_potion", "green_potion"]

        # Shop variables
        self.allow_shop_entry = False
        self.inside_shop = False
        self.shop_open = False
        self.shop_input_active = True
        self.shop_name = ""
        self.max_name_length = 20

        # coins
        self.coins = 150
        self.font = pygame.font.SysFont("opensans", 36)


    # gets an img from sprite sheet
    def get_image(self, w, h, frame, scale):
        img = pygame.Surface((w, h), pygame.SRCALPHA).convert_alpha()
        img.blit(self.images[self.direction], (0, 0), (frame * w, 0, w, h))
        img = pygame.transform.scale(img, (w * scale, h * scale))
        return img

    # puts the individual frames in a list
    def get_frames(self):
        frames = []
        for i in range(self.num_frames):
            self.direction = "right"
            frame = self.get_image(self.size, self.size, i, self.scale)
            frames.append(frame)
        return frames

    # update the animation frame when the player mpves
    def update_frame(self, current_time):
        if self.moving:
            if current_time - self.last_update >= self.frame_cooldown:
                self.last_update = current_time
                self.frame +=1
                if self.frame >= self.num_frames:
                    self.frame = 0
        else:
            self.frame = 0

        self.image = self.frames_list[self.frame]

        # update image to face left
        if self.direction == "left":
            self.image = pygame.transform.flip(self.image, True, False)

    # detect key presses and change dx/dy to simulate player movement
    def move(self, current_time, screen): # eventually list of sprites instead of just shop
        keys = pygame.key.get_pressed()
        self.moving = False
        self.dx = 0
        self.dy = 0
        if not self.shop_input_active:
            if not self.inside_shop:
                self.rect.center = screen.get_rect().center
            # movement
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.direction = "right"
                self.moving = True
                if self.inside_shop and self.rect.x < screen.get_rect().width - (self.size*self.scale):
                    self.rect.x += 1 * self.speed
                else:
                    self.dx += 1

            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.direction = "left"
                self.moving = True
                if self.inside_shop and self.rect.x > 0:
                    self.rect.x -= 1 * self.speed
                else:
                    self.dx -= 1
                    
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                self.moving = True
                if self.inside_shop and self.rect.y > 0:
                    self.rect.y -= 1 * self.speed
                else:
                    self.dy -= 1
    
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                self.moving = True  
                if self.inside_shop and self.rect.y < screen.get_rect().height - (self.size*self.scale):
                    self.rect.y += 1 * self.speed
                else:
                    self.dy += 1 

        elif self.inside_shop:  
            self.rect.x = screen.get_rect().left + 200
            self.direction = "right"
        
        self.update_frame(current_time)

    # checks for collision between player and other sprites
    def check_collisions(self, m_sprites, s_sprites, text_handler):

        # reset interaction text
        text_handler.clear_text()

        # check for collisions with shop sprites
        for s in s_sprites:
            if self.inside_shop:
                s.set_state(1)
                if pygame.sprite.collide_rect(self, s):
                    # display interaction text
                    text_handler.update_text(s)
                    if s.name in self.obtainable_items and not s.for_sale and not s.inside_cauldron:
                        s.set_frame(1)
                        s.allow_pickup = True
                elif s.name in self.obtainable_items:
                    s.set_frame(0)
                    s.allow_pickup = False
            else:
                s.set_state(0) # only visible inside shop

        # check for collisions with map sprites
        for s in m_sprites:
            if self.inside_shop:
                s.set_state(0)
            else:
                s.set_state(1)
                if pygame.sprite.collide_rect(self, s):
                    text_handler.update_text(s)
                # allow shop entry when interacting with shop sprite
                if s.name == "shop":
                    if pygame.sprite.collide_rect(self, s):
                        self.allow_shop_entry = True
                        s.set_frame(1)
                    else:
                        self.allow_shop_entry = False
                        s.set_frame(0)
                # allow harvest when interacting with bush sprite
                if s.name == "bush":
                    if pygame.sprite.collide_rect(self, s):
                        if s.has_berries:
                            s.set_frame(3)
                            s.can_harvest = True
                    else:
                        s.can_harvest = False
                        if s.has_berries:
                            s.set_frame(2)
                        else:
                            s.set_frame(0)

                # set frame for interactions with items
                if s.name in self.obtainable_items and not s.for_sale and not s.inside_cauldron:
                    if pygame.sprite.collide_rect(self, s):
                        s.set_frame(1)
                        s.allow_pickup = True
                    else:
                        s.set_frame(0)
                        s.allow_pickup = False

    def find_first_sellable(self, inventory):
        for slot in inventory.slots:
            if slot.item and slot.item.name != "item_stand":
                return slot.item
        return None

    def find_first_craftable(self, inventory):
        for slot in inventory.slots:
            if slot.item and slot.item.name in ["red_berry", "purple_berry", "seed"]:
                return slot.item
        return None

    def place_on_stand(self, item_stand, inventory, sprites, all_items):
        to_add = self.find_first_sellable(inventory)
        if to_add is None or not self.inside_shop: # no stands outside of shop (text issues)
            return
        item = item_stand.add_item(to_add)
        inventory.remove(to_add, 1)
        sprites.add(item)
        all_items.add(item)
        item_stand.prompt_user()

    def place_in_cauldron(self, cauldron, inventory, sprites, all_items):
        to_add = self.find_first_craftable(inventory)
        if to_add is None or not pygame.sprite.collide_rect(self, cauldron):
            return
        item = cauldron.add_item(to_add)
        inventory.remove(to_add, 1)
        sprites.add(item)
        all_items.add(item)
        cauldron.craft_potion(sprites, all_items)
        ### Todo finish this method and others needed in cauldron

    def pickup_item(self, s, inventory, all_items, amount=1):
        s.set_frame(0)
        s.allow_pickup = False
        s.inside_inventory = True # in case for item stands
        item = s.add_to_inventory(inventory, amount)
        all_items.add(item)
        s.kill()

    # handle events and interactions with other sprites
    def handle_event(self, event, background, shop, m_sprites, s_sprites, inventory, all_items):
        # get shop name input
        if event.type != pygame.KEYDOWN:
            return
        
        if self.shop_input_active:
            if event.key == pygame.K_BACKSPACE:
                self.shop_name = self.shop_name[:-1]
            elif event.key == pygame.K_RETURN:
                if self.shop_name.strip():
                    self.shop_input_active = False
                    shop.shop_name = self.shop_name
            elif len(self.shop_name) < self.max_name_length and event.unicode.isprintable():
                self.shop_name += event.unicode

        # setting states for sprite interactions
        elif event.key == pygame.K_e:
            if not self.inside_shop and self.allow_shop_entry:
                self.inside_shop = True
                background.set_state(1) # changes color
                # collisions with sprites on map (outside of shop)
                for s in m_sprites:
                    s.set_state(0) # hide all map sprites

            elif not self.inside_shop and not self.allow_shop_entry:
                
                for s in m_sprites:

                    # harvest bush when player presses e
                    if s.name == "bush" and s.can_harvest:
                        s.harvest(inventory, all_items)

                    elif s.for_sale or s.inside_cauldron:
                        pass

                    elif s.name == "cauldron":
                        self.place_in_cauldron(s, inventory, m_sprites, all_items)

                    # for item pickup / interaction (from map)
                    # changed to allow for normal item stand pickup when outside shop
                    elif s.name in self.obtainable_items and s.allow_pickup:
                        self.pickup_item(s, inventory, all_items)
                        
            # collisions with sprites when inside shop
            elif self.inside_shop:
                for s in s_sprites:
                    if s.name == "customer" or s.for_sale:
                        pass # ignore customers and items on stands
                    elif s.name in self.obtainable_items and s.allow_pickup:
                        
                        # item stand interactions
                        if s.name == "item_stand":
                            if s.item is None:
                                self.place_on_stand(s, inventory, s_sprites, all_items)

                        elif s.name == "cauldron":
                            self.place_in_cauldron(s, inventory, s_sprites, all_items)

                        # items that are picked up normally
                        else:
                            self.pickup_item(s, inventory, all_items)

        elif event.key == pygame.K_x: # X will remove items and item stands and add to inventory
            for s in all_items:
                if s.for_sale or s.inside_cauldron:
                    continue
                elif s.name in self.obtainable_items and s.allow_pickup:
                    # clear item stand first, then return items to inventory
                    if s.name == "item_stand" and s.item:
                        self.pickup_item(s.item, inventory, all_items, amount=s.quantity)
                        s.clear()
                    elif s.name == "cauldron" and s.items:
                        for itm in s.items:
                            self.pickup_item(itm, inventory, all_items, amount=1)
                    elif s.name == "item_stand" or s.name == "cauldron":
                        s.inside_inventory = True
                        self.pickup_item(s, inventory, all_items)
                    else:
                        self.pickup_item(s, inventory, all_items)
                        
    def get_shop_name(self):
        self.shop_input_active = True

    def draw(self, screen):
        screen.blit(self.image, (self.rect.x, self.rect.y))

        # also display player coins
        text = self.font.render(f"{self.coins} coins", True, (255, 255, 235))
        rect = text.get_rect(topleft=(50, 50))
        screen.blit(text, rect)