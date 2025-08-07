from random import randint

player = {}
game_map = []
fog = []

MAP_WIDTH = 0
MAP_HEIGHT = 0

TURNS_PER_DAY = 20
WIN_GP = 500

minerals = ['copper', 'silver', 'gold']
mineral_names = {'C': 'copper', 'S': 'silver', 'G': 'gold'}
pickaxe_price = [50, 150]

prices = {}
prices['copper'] = (1, 3)
prices['silver'] = (5, 8)
prices['gold'] = (10, 18)

# This function loads a map structure (a nested list) from a file
# It also updates MAP_WIDTH and MAP_HEIGHT
def load_map(filename, map_struct):
    global MAP_WIDTH
    global MAP_HEIGHT

    map_struct.clear()

    try:
        with open(filename, 'r') as map_file:
            for line in map_file:
                row = list(line.strip())
                if row:
                    map_struct.append(row)
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        return

    # Make sure map is not empty before assigning width/height
    if map_struct:
        MAP_WIDTH = len(map_struct[0])
        MAP_HEIGHT = len(map_struct)
    else:
        print("Error: Map file is empty.")

# This function clears the fog of war at the 3x3 square around the player
def clear_fog(fog, player):
    return

def initialize_game(game_map, fog, player):
    # initialize map
    load_map("level1.txt", game_map)

    # TODO: initialize fog
    
    # TODO: initialize player
    #   You will probably add other entries into the player dictionary
    player['x'] = 0
    player['y'] = 0
    player['copper'] = 0
    player['silver'] = 0
    player['gold'] = 0
    player['GP'] = 0
    player['day'] = 0
    player['steps'] = 0
    player['turns'] = TURNS_PER_DAY
    player['backpack_limit'] = 10
    player['pickaxe'] = 1


    clear_fog(fog, player)
    
# This function draws the entire map, covered by the fof
def draw_map(game_map, fog, player):
    height = len(game_map)
    width = max(len(row) for row in game_map) if game_map else 0

    print("+" + "-" * (width * 2) + "+")  # top border

    for y in range(height):
        row_str = "|"
        for x in range(width):
            if x == player['x'] and y == player['y']:
                row_str += "M "
            elif x == 7 and y == 1:  # portal position
                row_str += "P "
            else:
                if x < len(game_map[y]):
                    tile = game_map[y][x]
                else:
                    tile = ' '  # fill missing spaces for short rows

                if tile == ' ':
                    row_str += "  "
                else:
                    row_str += tile + " "
        row_str += "|"
        print(row_str)

    print("+" + "-" * (width * 2) + "+")  # bottom border

# This function draws the 3x3 viewport
def draw_view(game_map, fog, player):
    return

# This function shows the information for the player
def show_information(player):
    print(" ----- Player Information -----")
    print(f"Name: {player.get('name', 'Unknown')}")
    print(f"Portal position: ({player.get('x', 0)}, {player.get('y', 0)})")

    pickaxe_level = player.get('pickaxe', 1)
    if pickaxe_level == 1:
        pickaxe_name = "copper"
    elif pickaxe_level == 2:
        pickaxe_name = "silver"
    elif pickaxe_level == 3:
        pickaxe_name = "gold"
    else:
        pickaxe_name = "unknown"

    print(f"Pickaxe level: {pickaxe_level} ({pickaxe_name})")
    load = player.get('copper', 0) + player.get('silver', 0) + player.get('gold', 0)
    print(f"Load: {load} / {player.get('backpack_limit', 10)}")
    print("------------------------------")
    print(f"GP: {player.get('GP', 0)}")
    print(f"Steps taken: {player.get('steps', 0)}")
    print("------------------------------")

# This function saves the game
def save_game(game_map, fog, player):
    # Save map
    with open("save_map.txt", "w") as f:
        for row in game_map:
            f.write("".join(row) + "\n")
    
    # Save fog
    with open("save_fog.txt", "w") as f:
        for row in fog:
            f.write("".join(row) + "\n")

    # Save player info
    with open("save_player.txt", "w") as f:
        for key in player:
            f.write(f"{key}:{player[key]}\n")
        
# This function loads the game
def load_game(game_map, fog, player):
    # Load map
    with open("save_map.txt", "r") as f:
        game_map.clear()
        for line in f:
            game_map.append(list(line.strip()))

    # Load fog
    with open("save_fog.txt", "r") as f:
        fog.clear()
        for line in f:
            fog.append(list(line.strip()))

    # Load player info
    with open("save_player.txt", "r") as f:
        player.clear()
        for line in f:
            key, value = line.strip().split(":")
            if key in ['x', 'y', 'GP', 'copper', 'silver', 'gold', 'day', 'steps', 'turns','backpack_limit','pickaxe']:
                player[key] = int(value)
            else:
                player[key] = value

def show_main_menu():
    print()
    print("--- Main Menu ----")
    print("(N)ew game")
    print("(L)oad saved game")
#    print("(H)igh scores")
    print("(Q)uit")
    print("------------------")

def show_town_menu():
    print()
    # TODO: Show Day
    print("----- Sundrop Town -----")
    print("(B)uy stuff")
    print("See Player (I)nformation")
    print("See Mine (M)ap")
    print("(E)nter mine")
    print("Sa(V)e game")
    print("(Q)uit to main menu")
    print("------------------------")

def sell_ore(player):
    total_earned = 0

    for mineral in ['copper', 'silver', 'gold']:
        quantity = player[mineral]
        if quantity > 0:
            min_price, max_price = prices[mineral]
            unit_price = randint(min_price, max_price)
            total = quantity * unit_price
            player['GP'] += total
            total_earned += total
            print(f"Sold {quantity} {mineral} for {unit_price} GP each: +{total} GP")
            player[mineral] = 0

    if total_earned > 0:
        print(f"Total earned: {total_earned} GP")
    
def show_shop(player):
    while True:
        next_capacity = player['backpack_limit'] + 2
        upgrade_cost = player['backpack_limit'] * 2
        pickaxe_level = player.get('pickaxe', 1)

        print("----------------------- Shop Menu -------------------------")
        pickaxe_level = player.get('pickaxe', 1)
        if pickaxe_level == 1:
            print("(P)ickaxe upgrade to Level 2 to mine silver ore for 50 GP")
        elif pickaxe_level == 2:
            print("(P)ickaxe upgrade to Level 3 to mine gold ore for 150 GP")

        print(f"(B)ackpack upgrade to carry {next_capacity} items for {upgrade_cost} GP")
        print("(L)eave shop")
        print("-----------------------------------------------------------")
        print(f"GP: {player['GP']}")
        print("-----------------------------------------------------------")

        choice = input("Your choice? ").strip().upper()
        
        if choice == 'B':
            if player['GP'] >= upgrade_cost:
                player['GP'] -= upgrade_cost
                player['backpack_limit'] = next_capacity
                print(f"Congratulations! You can now carry {next_capacity} items!")
        
        elif choice == 'P':
            if pickaxe_level == 1 and player['GP'] >= 50:
                player['pickaxe'] = 2
                player['GP'] -= 50
                print("Your pickaxe is now Level 2 (silver)!")
            elif pickaxe_level == 2 and player['GP'] >= 150:
                player['pickaxe'] = 3
                player['GP'] -= 150
                print("Your pickaxe is now Level 3 (gold)!")
            elif pickaxe_level >= 3:
                print("Your pickaxe is already at the highest level.")
            else:
                print("Not enough GP.")

        elif choice == 'L':
            print("Leaving shop...")
            break
        else:
            print("Invalid choice.")
       

#--------------------------- MAIN GAME ---------------------------
game_state = 'main'
print("---------------- Welcome to Sundrop Caves! ----------------")
print("You spent all your money to get the deed to a mine, a small")
print("  backpack, a simple pickaxe and a magical portal stone.")
print()
print("How quickly can you get the 500 GP you need to retire")
print("  and live happily ever after?")
print("-----------------------------------------------------------")

while game_state == 'main':
    show_main_menu()
    choice = input("Your choice? ").strip().upper()

    if choice == 'N':
        name = input("Greetings, miner! What is your name? ").strip()
        player['name'] = name
        print(f"Pleased to meet you, {name}. Welcome to Sundrop Town!")
        initialize_game(game_map, fog, player)
        game_state = 'town'

    elif choice == 'L':
        print("Loading saved game...")
        try:
            load_game(game_map, fog, player)
            print(f"Welcome back, {player['name']}!")
            game_state = 'town'
        except FileNotFoundError:
            print("No saved game found.")

    elif choice == 'Q':
        print("Thanks for playing Sundrop Caves. Goodbye!")
        break

    else:
        print("Invalid choice. Please enter N, L, or Q.")

# --- Town Menu ---
while game_state == 'town':
    if player.get("just_arrived", True):  # Default to True on first load
        sell_ore(player)
    player["just_arrived"] = False  # So we don’t sell every loop
    print(f"\nDAY {player['day'] + 1}", end=' ')
    show_town_menu()
    town_choice = input("Your choice? ").strip().upper()

    if town_choice == 'B':
        show_shop(player)
    elif town_choice == 'I':
        show_information(player)
    elif town_choice == 'M':
        draw_map(game_map, fog, player)
    elif town_choice == 'E':
        print("You enter the mine. (Mine logic not yet implemented.)")
    elif town_choice == 'V':
        save_game(game_map, fog, player)
        print("Game saved.")
    elif town_choice == 'Q':
        print("Returning to main menu...")
        game_state = 'main'
    else:
        print("Invalid choice. Please enter one of the options.")

