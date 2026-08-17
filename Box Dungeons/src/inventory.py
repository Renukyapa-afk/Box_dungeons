#I created a parent class item here
class Item:
    def __init__(self, name, item_type):
        self.name = name
        self.item_type = item_type

#Weapon class 
class Weapon(Item):
    def __init__(self, name, damage):
        super().__init__(name, "Weapon")
        self.damage = damage

#Keycard class 
class Keycard(Item):
    def __init__(self, level):
        super().__init__(f"Level {level} Keycard", "Keycard")
        self.level = level

#Materials class
#room level will determine at which rooms the materials can be found at

class Material(Item):
    def __init__(self, name, room_level):
        super().__init__(name, "Material")
        self.room_level = room_level

#Inventory class items that the player picks up will be appended to the list 
class Inventory:
    def __init__(self):
        self.items = []

    def add_item(self, item):
        self.items.append(item)

    def remove_item(self, item):
        self.items.remove(item)

    def show_inventory(self):
        for item in self.items:
            print(item.name, "-", item.item_type)


#created some weapons here
diamond_sword = Weapon("Diamond sword", 30)
iron_sword = Weapon("Iron sword", 20)
stick = Weapon("Stick" , 10)

#materials
iron_ingot = Material("Iron ingot" , 1)
diamond = Material ("Diamond", 2)

#created a player class with an inventory (the player will always spawn with a stick, which he can upgrade later with materials he finds in other rooms)
class Player:
    def __init__(self):
        self.inventory = Inventory()

        self.inventory.add_item(stick)
        