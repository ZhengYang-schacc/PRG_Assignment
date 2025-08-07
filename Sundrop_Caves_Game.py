# --------------------------------------------------------------
# Name: Ang Zheng Yang
# Class: CICTP01
# Date: 7/8/2025
# --------------------------------------------------------------
# Description:
# Sundrop Caves is a mining adventure game where the player 
# explores a mine, collects ore, and returns to town to sell it. 
# The player can upgrade their pickaxe and backpack, and their 
# goal is to earn 500 GP to retire. The game includes features 
# such as fog of war, turn-based movement, ore selling, 
# equipment upgrades, and save/load functionality.
# --------------------------------------------------------------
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
    global MAP_WIDTH, MAP_HEIGHT

    map_struct.clear()
    max_width = 0

    try:
        with open(filename, 'r') as map_file:
            lines = [line.rstrip('\n') for line in map_file if line.strip()]
            max_width = max(len(line) for line in lines)

            for line in lines:
                # Pad the line with spaces to ensure all rows are the same length
                padded_row = list(line.ljust(max_width))
                map_struct.append(padded_row)

    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        return

    MAP_WIDTH = max_width
    MAP_HEIGHT = len(map_struct)

# This function clears the fog of war at the 3x3 square around the player
def clear_fog(fog, player):
    px, py = player['x'], player['y']
    for dy in range(-1, 2):  # -1, 0, 1
        for dx in range(-1, 2):
            x = px + dx
            y = py + dy
            if 0 <= y < len(fog) and 0 <= x < len(fog[y]):
                fog[y][x] = '.'  # revealed

def initialize_game(game_map, fog, player):
    # initialize map
    load_map("level1.txt", game_map)

    # Initialize fog with '?'
    fog.clear()
    for _ in range(MAP_HEIGHT):
        fog.append(['?' for _ in range(MAP_WIDTH)])
    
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
    print("+" + "-" * (width * 2) + "+")

    for y in range(height):
        row_str = "|"
        for x in range(width):
            if x == player['x'] and y == player['y']:
                row_str += "M "
            elif fog[y][x] == '?':
                row_str += "? "
            else:
                tile = game_map[y][x]
                if tile == ' ':
                    row_str += "  "
                elif tile == 'P':
                    if game_state == 'town':
                        row_str += 'P '
                    else:
                        row_str += '. '
                else:
                    row_str += tile + " "
        row_str += "|"
        print(row_str)

# This function draws the 3x3 viewport
def draw_view(game_map, fog, player):
    px = player['x']
    py = player['y']

    print("+---+")
    for dy in range(-1, 2):  # -1, 0, 1
        row_str = "|"
        for dx in range(-1, 2):
            x = px + dx
            y = py + dy

            if 0 <= y < len(game_map) and 0 <= x < len(game_map[y]):
                if x == px and y == py:
                    row_str += "M"
                else:
                    tile = game_map[y][x]
                    if tile == ' ':
                        row_str += " "
                    else:
                        row_str += tile
            else:
                row_str += " "
        row_str += "|"
        print(row_str)
    print("+---+")

# This function shows the information for the player
def show_information(player):
    print(" ----- Player Information -----")
    print(f"Name: {player.get('name', 'Unknown')}")
    print(f"Current position: ({player.get('x', 0)}, {player.get('y', 0)})")

    pickaxe_level = player.get('pickaxe', 1)
    pickaxe_names = {1: "copper", 2: "silver", 3: "gold"}
    pickaxe_name = pickaxe_names.get(pickaxe_level, "unknown")
    print(f"Pickaxe level: {pickaxe_level} ({pickaxe_name})")

    print(f"Gold: {player.get('gold', 0)}")
    print(f"Silver: {player.get('silver', 0)}")
    print(f"Copper: {player.get('copper', 0)}")
    print("------------------------------")

    load = player.get('copper', 0) + player.get('silver', 0) + player.get('gold', 0)
    print(f"Load: {load} / {player.get('backpack_limit', 10)}")
    print("------------------------------")
    print(f"GP: {player.get('GP', 0)}")
    print(f"Steps taken: {player.get('steps', 0)}")
    print("------------------------------")
    print(f"DAY {player.get('day', 0) + 1}")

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

    # Ensure fog matches map size
    for y in range(len(game_map)):
        if y >= len(fog):
            fog.append(['?' for _ in range(len(game_map[y]))])
        elif len(fog[y]) < len(game_map[y]):
            fog[y] += ['?' for _ in range(len(game_map[y]) - len(fog[y]))]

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

while True:
    if game_state == 'main':
# while game_state == 'main':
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
    elif game_state == 'town':

# --- Town Menu ---
# while True:
#     if game_state != 'town':
#         break  # Exit the town loop if state has changed

        if player.get("just_arrived", True):
            sell_ore(player)
        player["just_arrived"] = False
        if player['GP'] >= WIN_GP:
            print("-" * 61)
            print(f"Woo-hoo! Well done, {player['name']}, you have {player['GP']} GP!")
            print("You now have enough to retire and play video games every day.")
            print(f"And it only took you {player['day']} days and {player['steps']} steps! You win!")
            print("-" * 61)
            game_state = 'main'
            continue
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
            game_state = 'mine'
        elif town_choice == 'V':
            save_game(game_map, fog, player)
            print("Game saved.")
        elif town_choice == 'Q':
            print("Returning to main menu...")
            game_state = 'main'
        else:
            print("Invalid choice. Please enter one of the options.")
    elif game_state == 'mine':
# while True:
    # if game_state != 'mine':
        # break  # Exit the mine loop if state has changed

        print("-" * 51)
        print(f"{'DAY ' + str(player['day'] + 1):^51}")
        print("-" * 51)

        draw_view(game_map, fog, player)

        total_load = player['copper'] + player['silver'] + player['gold']
        print(f"Turns left: {player['turns']}    Load: {total_load} / {player['backpack_limit']}    Steps: {player['steps']}")
        print("(WASD) to move")
        print("(M)ap, (I)nformation, (P)ortal, (Q)uit to main menu")

        action = input("Action? ").strip().upper()

        dx, dy = 0, 0
        if action == 'W':
            dy = -1
        elif action == 'S':
            dy = 1
        elif action == 'A':
            dx = -1
        elif action == 'D':
            dx = 1
        elif action == 'M':
            draw_map(game_map, fog, player)
            continue
        elif action == 'I':
            show_information(player)
            continue
        elif action == 'P':
            game_map[player['y']][player['x']] = 'P'
            print("You place your portal stone here and zap back to town.")
            player['x'] = 0
            player['y'] = 0
            player['just_arrived'] = True
            player['turns'] = TURNS_PER_DAY
            player['day'] += 1
            clear_fog(fog, player)
            game_state = 'town'
            continue
        elif action == 'Q':
            player['day'] += 1
            game_state = 'town'
            continue
        else:
            print("Invalid action.")
            continue

        # Movement
        new_x = player['x'] + dx
        new_y = player['y'] + dy

        player['turns'] -= 1

        if 0 <= new_x < MAP_WIDTH and 0 <= new_y < MAP_HEIGHT:
            target_tile = game_map[new_y][new_x]
            load = player['copper'] + player['silver'] + player['gold']

            if target_tile in ['C', 'S', 'G'] and load >= player['backpack_limit']:
                print("You can't carry any more, so you can't go that way.")
            else:
                if target_tile == 'T' and new_x == 0 and new_y == 0:
                    player['x'], player['y'] = 0, 0
                    player['just_arrived'] = True
                    game_state = 'town'
                    continue

                player['x'] = new_x
                player['y'] = new_y
                player['steps'] += 1

                if target_tile in ['C', 'S', 'G']:
                    mineral = mineral_names[target_tile]
                    required_pickaxe = minerals.index(mineral) + 1

                    if player['pickaxe'] >= required_pickaxe:
                        if mineral == 'copper':
                            pieces = randint(1, 5)
                        elif mineral == 'silver':
                            pieces = randint(1, 3)
                        elif mineral == 'gold':
                            pieces = randint(1, 2)

                        space_left = player['backpack_limit'] - load
                        if pieces > space_left:
                            print(f"You mined {pieces} piece(s) of {mineral}.")
                            print(f"...but you can only carry {space_left} more piece(s)!")
                            pieces = space_left
                        else:
                            print(f"You mined {pieces} piece(s) of {mineral}.")
                        player[mineral] += pieces
                        game_map[new_y][new_x] = ' '
                    else:
                        print(f"Your pickaxe isn't strong enough to mine {mineral}.")
                clear_fog(fog, player)
        else:
            print("You can't move there.")

        if player['turns'] <= 0:
            print("You are exhausted.")
            print("You place your portal stone here and zap back to town.")
            player['x'], player['y'] = 0, 0
            player['just_arrived'] = True
            player['turns'] = TURNS_PER_DAY
            player['day'] += 1
            clear_fog(fog, player)
            game_state = 'town'
