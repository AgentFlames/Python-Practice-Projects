import random, os,time,json
from colorama import Fore, Style, init
from abc import ABC, abstractmethod
import sys

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def sleep(x): 
    time.sleep(x)

# =================================================================================
#                                   PLAYER CLASSES
# =================================================================================

# ---------------- base class ----------------
class Player: 
    def __init__(self,name,class_type,health,attack,max_health):
        self.name = name
        self.class_type = class_type
        self.health = health
        self.attack =  attack
        self.max_health = max_health
        self.gold = 50
        self.inventory = []
        self.armour_upgrade = False
        self.sword_upgrade = False

    def __str__(self): 
        return f"\n{'-'*10} Player Status {'-'*10} \nname: {self.name} \nclass type: {self.class_type} \nhealth: {self.health} \nattack: {self.attack} \ngold: {self.gold} \ninventory: {self.inventory}"

    def take_damage(self,damage,enemy_name): 
        self.health -= damage
        print(f"The {enemy_name} hit you for {damage} (Your HP: {self.health}/{self.max_health})")
        
    def is_alive(self): 
        return self.health > 0

    def add_item(self,item): 
        self.inventory.append(item)

    def remove_item(self,item): 
        self.inventory.remove(item)

    def display_inventory(self): 
        for num,item in enumerate(self.inventory,start=1): 
            print(f"{num}. {item}")



# ---------------- warrior class ----------------
class warrior(Player): 
    def __init__(self,name):
        super().__init__(name, "warrior", health=120, attack=15 , max_health=120) 
        self.inventory.append(health_potion())
            


# ---------------- mage class ----------------
class mage(Player): 
    def __init__(self,name):
        super().__init__(name, "mage", health=70, attack=25, max_health=70) 
        self.inventory.append(health_potion())

# ---------------- archer class ----------------
class archer(Player): 
    def __init__(self,name):
        super().__init__(name, "archer", health=90, attack=20, max_health=90) 
        self.inventory.append(health_potion())



# =================================================================================
#                                   ENEMY CLASSES
# =================================================================================

# ---------------- enemy class ----------------
class enemy(ABC): 
    def __init__(self,name,health,attack,loot):
        self.name = name
        self.health = health
        self.attack = attack
        self.loot = loot
        self.base_health = self.health

    def take_damage(self,damage): 
            self.health -= damage
            print(f"You dealt {damage} to the {self.name}({self.name} HP: {self.health}/{self.base_health})")

    def is_alive(self): 
        return self.health > 0

# ---------------- goblin class ----------------
class goblin(enemy): 
    def __init__(self):
        super().__init__("goblin", health=40, attack=8, loot=10) 

# ---------------- skeleton class ----------------
class skeleton(enemy): 
    def __init__(self):
        super().__init__("skeleton", health=55, attack=12, loot=15) 

# ---------------- troll class ----------------
class troll(enemy): 
    def __init__(self):
        super().__init__("troll", health=80, attack=18, loot=25) 

# ---------------- bandit class ----------------
# class bandit(enemy): 
#     def __init__(self):
#         super().__init__("bandit", health=60, attack=14, loot=20) 

# ---------------- wolf class ----------------
class wolf(enemy): 
    def __init__(self):
        super().__init__("wolf", health=45, attack=10, loot=12) 

# ---------------- boss class ----------------
class boss(enemy): 
    def __init__(self):
        super().__init__(name = "boss", health = 100, attack = 15, loot = 150)
    

# =================================================================================
#                                    Item Classes                                          
# =================================================================================
class item(ABC): 
    def __init__(self,name,type,effect):
        self.name = name
        self.type = type
        self.effect = effect

class health_potion(item): 
    def __init__(self):
        super().__init__("health potion","potion",50)

    def use_item(self,player) :
        player.health = min(player.health + self.effect , player.max_health)
        print(f"You just healed, Your health is now :{player.health} / {player.max_health}")

    def __str__(self):
        return "health_potion"



        


# =================================================================================
#                                   PLAYER Functions
# =================================================================================

# ---------------- Combat Decison ----------------
def combat_descision(player,enemy1): 
    while True: 
        try: 
            sleep(1)
            print("\n[Your turn]")
            print("1.attack  2.Item  3.Run ")
            dec = int(input())

            if dec == 1: 
                damage = random.randint(player.attack -3, player.attack + 3 )
                enemy1.take_damage(damage)


            elif dec == 2:
                for num,item in enumerate( player.inventory, start=1):
                    print(f"{num} : {item}  ", end="")
                item_dec = int(input())

                if item_dec <1 or item_dec >len(player.inventory):
                    print("ERROR: Invalid Item")
                    continue

                chosen_item = player.inventory[(item_dec)-1]
                player.remove_item(chosen_item)
                chosen_item.use_item(player)

                continue

            elif dec == 3: 
                print("You Ran Away")
                return False

            else: 
                print("ERROR: Invalid Input")
                continue

            return True

        except ValueError: 
            print("ERROR: Invalid Input")


# ------------------ Combat ---------------
def combat(player,enemy1):
    while combat_descision(player, enemy1) : 

        if enemy1.health <= 0: 
            sleep(1)
            print(f"you have defeated the {enemy1.name}")
            sleep(1)
            print(f"you recieved {enemy1.loot} gold")
            sleep(1)
            player.gold += enemy1.loot
            break

        else: 
            player_damage = random.randint(enemy1.attack -3 , enemy1.attack +3)
            player.take_damage(player_damage, enemy1.name) 

        if not player.is_alive():
            print("You are dead, Goodbye!")
            sys.exit()




# =================================================================================
#                                    The Map                                          
# =================================================================================


Map = {
    "forest" : {
        "dialogue" : ["You have entered a forest...." , "Your explore the forest ...", "you come across ..." , "A GOBLIN"],
        "enemies" : [goblin()], 
        "exits" : {"east" : "village", "west": "cave"},
        "defeated" : False
    },

    "cave" : {
        "dialogue" : ["Now you are entering a dark cave..." , "You light a torch ..." , "you hear something in the distance...", "you go to check it out ", "and you find" , "A SKELETON" ],
        "enemies" : [skeleton()],
        "exits" : {"north-east" : "forest", "south-east" : "village"},
        "defeated" : False
    },

    "village" : {
        "dialogue" : ["You have just entered the village"],
        "enemies" : [],
        "exits" : {"north" : "forest" , "west" : "cave", "south": "swamp"},
        "shops" : {
            "Bench" : {"price" : 15,"function" : "heals to full health"}, 
            "Black smith" : {"price" : 60 , "function" : "Upgrades weapon to do 20% more damamge"}, 
            "Armour smith" : {"price" : 60, "function" : "Gives magic amour that gives you 30 extra health"} ,
            "Potion Brewer" : {"price" : 20 , "function": "Gives Healing potion"}
        },
        "defeated" : None
    },

    "swamp" : {
        "dialogue" : ["You have just entered the swamp", "It is very wet and damp here", "you hear a howl...", "A WOLF JUMPS INFRONT OF YOU !"],
        "enemies" : [wolf()],
        "exits" : {"north" : "village", "east": "ruins"},
        "defeated" : False
    },

    "ruins" : {
        "dialogue" : ["you have entered...", "the RUINS", "You look around and see bunch of old moss" , "you see old writing in carved out stone", "the floor rumbles ...." , "rocks fall from the ceiling... ", "You see red eyes coming from a dark part of ruins....", "there comes ....." ,"THE TROLL"],
        "enemies" : [troll()] ,
        "exits" : {"west": "swamp" , "north" : "dungeon"},
        "defeated" : False
    },

    "dungeon" : {
        "dialogue" : ["You enter the DUNGEON" , "Paths over lava..", "If you make one mistep you might DIE", "You continue forward", "You see something shining in the distance" , "you check it out... ", "you find a BROKEN METAL CHAIN !", "You discover that the it was tied to the leg of a creature...", "you see they have big legs...", "you hear rumble in the distance", "you see something comout of a gate...","MADE OUT OF LAVA!!", "THE FINAL BOSS"],
        "enemies" : [boss()],
        "exits" : {"south" :"ruins", "west" : "village"},
        "defeated" : False
    }
}

# =================================================================================
#                                    The Shop                                           
# =================================================================================
# ------------------ base shop class ---------------
class shop(ABC): 
    def __init__(self,name,price):
        self.name = name
        self.price = price

    @abstractmethod
    def add_item(self,player):
        pass 
    
    def buy_item(self,player):
        if player.gold >= self.price :
            player.gold -= self.price
            self.add_item(player)

        else :
            print("Not enough gold")
            print(f"you have {player.gold} you need {self.price-player.gold} more gold")

# ------------------ health potion shop ---------------
class Health_potion_shop(shop):
    def __init__(self):
        super().__init__(name = "potion brewer", price = 20)

    def add_item(self, player):
        player.add_item(health_potion())
        print("you bought a health potion")
        print(f"Now you have {player.gold} gold")

# ------------------ heal bench ---------------
class Bench(shop): 
    def __init__(self):
        super().__init__(name = "bench", price = 15)

    def add_item(self, player):
        player.health = player.max_health
        print(f"You now have {player.max_health}/{player.max_health} HP")
        print(f"Now you have {player.gold} gold")

# ------------------ Black smith ---------------

class black_smith(shop):
    def __init__(self):
        super().__init__(name = "Black Smith", price = 60)

    def add_item(self, player):
        player.attack += int(player.attack*0.2)
        print(f"Your attack is now {player.attack}")
        print(f"Now you have {player.gold} gold")
        player.sword_upgrade = True

# ------------------ Armour smith ---------------

class Armour_smith(shop): 
    def __init__(self):
        super().__init__(name = "armour smith", price = 60)

    def add_item(self, player):
        player.max_health += 30
        print(f"Your health is now {player.health} / {player.max_health}")
        player.armour_upgrade = True

#-------------------- defining the shops -----------------
bench = Bench()
black_smith_shop = black_smith()
armour_smith_shop = Armour_smith()
potion_shop = Health_potion_shop()
# ------------------ display shop ---------------
def display_shop(player):
    print("-"*20 , "The village", "-"*20)
    while True: 
        print()
        try:
            for num,(item_name, details) in enumerate(Map["village"]["shops"].items(),start=1):
                print(f"{num}.{item_name} - {details['price']} gold - {details['function']}")

            print(f"{num+1}: View Gold")
            print(f"{num+2}. Exit")

            dec_shop = int(input()) 
    
            if dec_shop == 1: 
                confirm = input("Are you sure you want to sit on the bench (yes/no)?: ").lower().strip()
                if confirm == "yes": 
                    bench.buy_item(player)

                else : 
                    continue


            elif dec_shop == 2: 
                
                if player.sword_upgrade: 
                    print("Weapon Already upgraded")
                    continue
                                  
                confirm = input("Are you sure you want to upgrade your weapon (yes/no)?: ").lower().strip()
                if confirm == "yes": 
                        black_smith_shop.buy_item(player)
                else: 
                    continue

            elif dec_shop == 3: 
                if player.armour_upgrade: 
                    print("Item already bought")
                    continue
                confirm = input("Are you sure you want to buy magic amrour (yes/no)?:").lower().strip()
                if confirm == "yes": 
                        armour_smith_shop.buy_item(player)
                else: 
                    continue

            elif dec_shop == 4: 
                confirm = input("Are you sure you want to buy a health potion (yes/no)?:").lower().strip()
                if confirm == "yes": 
                        potion_shop.buy_item(player)
                else: 
                    continue

            elif dec_shop == 5: 
                print(f"You have {player.gold} gold")

            elif dec_shop == 6: 
                break

            else:
                print("Invalid Number")



        except ValueError:
            print("ERROR: Invalid input")


#=================================================================================
#                                    Save / Load                                          
#=================================================================================

def save_game(player,current_room): 
    data = {
        "player" : {
            "health" : player.health,
            "class_type" : player.class_type,
            "name" : player.name,
            "attack" : player.attack,
            "max_health" : player.max_health,
            "gold" : player.gold,
            "inventory": [str(item) for item in player.inventory],
            "current_room" : current_room,
            "armour_upgrade" : player.armour_upgrade,
            "sword_upgrade" : player.sword_upgrade
        },
        "map" : { 
            "defeated_rooms" : {room_name: Map[room_name]["defeated"] for room_name in Map}
        }
    }
    with open("data.json", "w") as file: 
        json.dump(data,file, indent=4)


def load_data(): 
    global Map
    try: 
        with open("data.json", "r") as file:
            data = json.load(file)

            if data["player"]["class_type"] == "warrior": 
                player = warrior(data["player"]["name"])

            if data["player"]["class_type"] == "archer": 
                 player = archer(data["player"]["name"])

            if data["player"]["class_type"] == "mage": 
                 player = mage(data["player"]["name"])


            player.health = data["player"]["health"]
            player.class_type = data["player"]["class_type"]
            player.name = data["player"]["name"]
            player.attack = data["player"]["attack"]
            player.max_health = data["player"]["max_health"]
            player.gold = data["player"]["gold"]
            player.armour_upgrade = data["player"]["armour_upgrade"]
            player.sword_upgrade = data["player"]["sword_upgrade"]
            player.inventory = []

            for item_name in data["player"]["inventory"]: 
                if item_name == "health_potion": 
                    player.inventory.append(health_potion())

            defeated_room = data["map"]["defeated_rooms"]
            for name,is_room_defeated in defeated_room.items(): 
                Map[name]["defeated"] = is_room_defeated

    
    except FileNotFoundError: 
        return None, "forest"

    return player, data["player"]["current_room"]


# =================================================================================
#                                    Player creation                                          
# =================================================================================
clear_screen()
print("="*49, f"\n{" "*15} WELCOME TO SHADOWVEIL RPG{" "*15}\n", "="*49)


def player_creation(): 
    while True: 
        try: 
            user = input("Enter your desired username: ")
            if len(user) >16: 
                print("ERROR: Username too long")
                continue

            elif len(user) < 3: 
                print("ERROR: Username too short")
                continue

            elif " " in user: 
                print("ERROR: No spaces are allowed")
                continue

            else: 
                pass
            
            print("\n1.Warrior (Health: 120 , Attack: 15, Potion: Health Potion)")
            print("2.Mage (Health: 70 , Attack: 25, Potion: Mana Potion)")
            print("3.Archer (Health: 90 , Attack: 20, Potion: Health Potion)")
            charachter_selection = input("Enter the desired character: ").strip().lower()

            if charachter_selection == "1":  
                player = warrior(user)
                print(f"Welcome {user} Now you are a warrior\n")

            elif charachter_selection == "2":  
                player = mage(user)
                print(f"Welcome {user} Now you are a mage\n")

            elif charachter_selection == "3":  
                player = archer(user)
                print(f"Welcome {user} Now you are a archer\n")

            else: 
                print("ERROR: Invalid Input")
                continue

            break

        except ValueError: 
            print("ERROR: Invalid Input")

    return player

# =================================================================================
#                                    The gameplay                                           
# =================================================================================

clear_screen()
print("="*49, f"\n{" "*15} WELCOME TO SHADOWVEIL RPG{" "*15}\n", "="*49)

while True: 
    option = input("Would You like to load a saved game (yes/no) ? ").lower().strip()
    if option == "yes": 
        player, current_room = load_data()

    elif option == "no": 
        player = player_creation()
        clear_screen()
        current_room = "forest"

    else: 
        print("Invalid Input")
        continue

    break

if not player: 
    player = player_creation()
    current_room = "forest"

while True: 
    room = Map[current_room]

    if not room["defeated"]:
        for dialogue in room["dialogue"]:
            print(dialogue)
            sleep(1.5)

    if room["enemies"] and not room["defeated"]:   
        combat(player=player , enemy1= room["enemies"][0])
        room["defeated"] = True

    if current_room == "village": 
        option = input("Would you like to go to the village shops (yes/no)? :  ").lower().strip()

        if option == "yes": 
            display_shop(player)

        elif option == "no": 
            pass

        else:
            print("ERROR: Invalid Input")


    if current_room == "dungeon" and room["defeated"]:
            print("Congratulations, you saved the realm!")
            sys.exit()
    
    while True: 
        print()
        for direction,exit in room["exits"].items() : 
            print(f"{direction} : {exit}")

        dec_exit = input("Enter The Direction You Wanna Go: ").lower().strip()

        if dec_exit in room["exits"]: 
            current_room = room["exits"][dec_exit]
            print(f"Going to {current_room}")
            break

        else:
            print("ERROR: Invalid Input") 
        
    save_game(player,current_room)
    clear_screen()


