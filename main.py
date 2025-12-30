import random

# ================= DATA =================
TYPES = {
    "fire": ["water", "ground", "rock"], "water": ["grass", "electric"],
    "grass": ["fire"], "ground": ["water"], "rock": ["water"],
    "electric": ["rock", "ground"], "poison": ["ground", "psychic"],
    "ghost": ["dark", "ghost"], "psychic": ["bug", "ghost", "dark"],
    "dragon": ["ice", "dragon"], "fairy": ["poison", "steel"],
    "dark": ["bug", "fairy", "fighting"], "bug": ["fire", "flying", "rock"],
    "normal": ["fighting"], "fighting": ["flying", "psychic", "fairy"],
    "flying": ["electric", "ice", "rock"], "ice": ["fire", "fighting", "rock", "steel"]
}

ATTACK_MOVES = ["tackle", "quick attack"]
STATUS_MOVES = ["burn", "shock", "hypnosis", "poison", "confuse"]
SELF_MOVES = ["rest"]
ALL_MOVES = ATTACK_MOVES + STATUS_MOVES + SELF_MOVES

# ================= NAME GENERATOR =================
def generate_crazy_name():
    prefixes = ["sir", "pika", "enemy", "silly", "pog", "super", "mega", "ultra"]
    middles = ["-guy", "-gal", "chu", "-noob", "mon", "bat", "tron", "lord"]
    suffixes = [" the manski", "-ette", " man", "; destroyer of worlds", " x", " v2"]
    return (random.choice(prefixes) + random.choice(middles) + random.choice(suffixes)).title()

# ================= ENGINE =================
class Pokemon:
    def __init__(self, name, hp, atk):
        self.name = name
        self.max_hp = hp
        self.hp = hp
        self.atk = atk
        self.poketype = random.choice(list(TYPES.keys()))
        self.moves = random.sample(ALL_MOVES, 4)
        self.status = None
        self.sleep_turns = 0

    def is_alive(self): return self.hp > 0
    def __repr__(self): 
        stat_map = {"burned": "BRN", "poisoned": "PSN", "asleep": "SLP", "paralyzed": "PAR", "confused": "CONF"}
        status_label = f" [{stat_map[self.status]}]" if self.status else ""
        return f"({self.poketype.upper()}) {self.name} - {self.hp}/{self.max_hp} HP{status_label}"

def handle_status(pkmn):
    if not pkmn.is_alive(): return False
    
    if pkmn.status == "burned":
        dmg = max(1, pkmn.max_hp // 10); pkmn.hp = max(0, pkmn.hp - dmg)
        print(f"STATUS: {pkmn.name} hurt by burn (-{dmg} HP)")
    elif pkmn.status == "poisoned":
        dmg = max(1, pkmn.max_hp // 8); pkmn.hp = max(0, pkmn.hp - dmg)
        print(f"STATUS: {pkmn.name} hurt by poison (-{dmg} HP)")
    
    if not pkmn.is_alive(): return False

    if pkmn.status == "asleep":
        pkmn.sleep_turns -= 1
        if pkmn.sleep_turns <= 0:
            pkmn.status = None; print(f"STATUS: {pkmn.name} woke up!")
        else: print(f"STATUS: {pkmn.name} is asleep..."); return False
            
    if pkmn.status == "paralyzed" and random.random() < 0.25:
        print(f"STATUS: {pkmn.name} is paralyzed!"); return False
        
    if pkmn.status == "confused":
        if random.random() < 0.33:
            dmg = pkmn.atk // 2; pkmn.hp = max(0, pkmn.hp - dmg)
            print(f"STATUS: {pkmn.name} hurt itself in confusion! (-{dmg} HP)"); return False
            
    return True

def execute_move(attacker, defender, move):
    if not handle_status(attacker): return
    print(f"\nACTION: {attacker.name} used {move.upper()}!")
    
    if move in ATTACK_MOVES:
        mult = 2.0 if attacker.poketype in TYPES.get(defender.poketype, []) else (0.5 if defender.poketype in TYPES.get(attacker.poketype, []) else 1.0)
        dmg = int(attacker.atk * mult)
        defender.hp = max(0, defender.hp - dmg)
        if mult > 1: print("RESULT: Super effective!")
        elif mult < 1: print("RESULT: Not very effective...")
        print(f"DAMAGE: {dmg} dealt.")
    elif move in STATUS_MOVES:
        status_map = {"burn": "burned", "shock": "paralyzed", "hypnosis": "asleep", "poison": "poisoned", "confuse": "confused"}
        if defender.status is None:
            defender.status = status_map[move]
            if move == "hypnosis": defender.sleep_turns = random.randint(1, 3)
            print(f"EFFECT: {defender.name} is now {defender.status}!")
    elif move == "rest":
        attacker.hp = attacker.max_hp; attacker.status = "asleep"; attacker.sleep_turns = 2
        print(f"ACTION: {attacker.name} healed to full and fell asleep!")

# ================= GAMEPLAY =================
def start_battle():
    pool = [Pokemon(generate_crazy_name(), random.randint(70, 110), random.randint(25, 45)) for _ in range(20)]
    print("\n=== DRAFT YOUR TEAM OF 6 ===")
    for i, p in enumerate(pool): print(f"{i}: {p}")
    
    player_team = [pool[int(input(f"Pick Mon {i+1}/6: "))] for i in range(6)]
    bot_team = random.sample([p for p in pool if p not in player_team], 6)
    
    potions = 3
    p_idx = e_idx = 0
    
    while p_idx < 6 and e_idx < 6:
        p, e = player_team[p_idx], bot_team[e_idx]
        print(f"\nMATCH: {p} vs {e}")
        
        # --- PLAYER TURN ---
        print(f"\nWHAT WILL {p.name.upper()} DO? (Potions left: {potions})")
        print(" [0-3] Use Move  [P] Use Potion")
        for idx, m in enumerate(p.moves): print(f"  {idx}: {m.title()}")
        
        choice = input("Select: ").lower()
        if choice == 'p' and potions > 0:
            heal = 50
            p.hp = min(p.max_hp, p.hp + heal)
            potions -= 1
            print(f"ITEM: Used Potion! {p.name} healed {heal} HP.")
        else:
            try:
                move = p.moves[int(choice)]
                execute_move(p, e, move)
            except: 
                print("Invalid! You fumbled the turn."); handle_status(p)

        if not e.is_alive():
            print(f"!!! Enemy {e.name} fainted!"); e_idx += 1
            continue 

        # --- BOT TURN ---
        execute_move(e, p, random.choice(e.moves))
        if not p.is_alive():
            print(f"!!! Your {p.name} fainted!"); p_idx += 1

    print("\n" + ("*** VICTORY! ***" if p_idx < 6 else "*** DEFEAT ***"))

if __name__ == "__main__":
    start_battle()
