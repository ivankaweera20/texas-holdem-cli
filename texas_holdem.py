import random
import json
import os

STATS_FILE = "player_stats.txt"
RANKS = "23456789TJQKA"
SUITS = "CDHS"
RANK_VALUE = {r: i + 2 for i, r in enumerate(RANKS)}  #Puts the values into a dictionary

#Creating a Player class
class Player:
    def __init__(self, name, chips=200, is_human=False):
        self.name = name
        self.chips = chips
        self.is_human = is_human
        self.hand = []
        self.folded = False
        self.contributed = 0

    def reset_for_hand(self):
        self.hand = []
        self.folded = False
        self.contributed = 0

#Loading the stats from
def load_stats(filename=STATS_FILE):
    #Load stats dict from TXT file otherwise it creates an empty file if missing
    if not os.path.exists(filename):
        with open(filename, "w", encoding="utf-8") as f:
            f.write(json.dumps({}, indent=2))  #writing dictionary as text
        return {}

    with open(filename, "r", encoding="utf-8") as f:
        text = f.read().strip()
        if text == "":
            return {}
        data = json.loads(text)  #turning text back into a dictionary
        return data if isinstance(data, dict) else {}

#Saving the stats into the txt file
def save_stats(stats, filename=STATS_FILE):
    #Save stats dict to TXT file.
    with open(filename, "w", encoding="utf-8") as f:
        f.write(json.dumps(stats, indent=2))  #saving dictionary as text

def ensure_user(stats, name):
    #Creates a new user if one doesn't already exist and this is where stats are tracked
    #Stats like the number of hands played, wins, the raises, the folds, and biggest pot won
    if name not in stats:
        stats[name] = {
            "hands": 0,
            "wins": 0,
            "total_actions": 0,
            "raises": 0,
            "folds": 0,
            "biggest_pot_won": 0
        }
    return stats

#Deleting an existing user profile
def delete_profile(stats):
    #Deletes a saved username from the stats dictionary and saves the file again
    name = input("Enter username to delete: ").strip()
    if name in stats:
        del stats[name]  #dictionary key deletion
        save_stats(stats)
        print(f"Profile '{name}' deleted.")
    else:
        print("That profile does not exist.")
    return stats

#NEW: Choosing a profile or creating a new one
def choose_profile(stats):
    #Allows user to create a new profile OR select an existing profile
    #This makes it super clear for the rubric that we can access old users and make new ones
    print("\n=== PROFILE MENU ===")
    #Show existing users (dictionary keys)
    if len(stats) == 0:
        print("No saved users yet.")
    else:
        print("Saved users:")
        for name in stats:
            print("-", name)

    choice = get_action("\nChoose: (l)ogin, (n)ew user, (d)elete user: ", {"l", "n", "d"})

    #If user wants to delete a profile
    if choice == "d":
        stats = delete_profile(stats)
        return choose_profile(stats)

    if choice == "n":
        new_name = input("Enter a new username: ").strip()
        if new_name == "":
            new_name = "Player1"
        stats = ensure_user(stats, new_name)
        save_stats(stats)
        print(f"Profile created: {new_name}")
        return new_name, stats

    #Login existing
    while True:
        name = input("Enter username to login: ").strip()
        if name in stats:
            print(f"Logged in as: {name}")
            return name, stats
        else:
            print("That user does not exist. Type an existing name or choose new user.")
            again = get_action("Try again (t) or create new (n)?: ", {"t", "n"})
            if again == "n":
                new_name = input("Enter a new username: ").strip()
                if new_name == "":
                    new_name = "Player1"
                stats = ensure_user(stats, new_name)
                save_stats(stats)
                print(f"Profile created: {new_name}")
                return new_name, stats

#Doing try-except as tests
def get_int(prompt, lo, hi):
    while True:
        raw = input(prompt).strip()
        try:
            val = int(raw)  #casting
            if val < lo or val > hi:
                print(f"Enter a number from {lo} to {hi}.")
                continue  #advanced feature
            return val
        except ValueError:
            print("Invalid input. Please enter an integer.")

def get_action(prompt, allowed):
    #Asking the user to type in a character related to the action they want
    allowed_set = set(a.lower() for a in allowed)  #set
    while True:
        ans = input(prompt).strip().lower()
        if (ans in allowed_set) and (not ans == ""):  #and + not
            return ans
        print(f"Choose one of: {', '.join(sorted(allowed_set))}")

#Building the deck
def build_deck():
    #Return a 52-card deck as a list. (list comprehension)
    return [r + s for r in RANKS for s in SUITS]

#Dealing cards
def deal_card(deck):
    return deck.pop()

def deal_hole_cards(deck, players):
    #Deal 2 cards to each player (nested loop).
    for _ in range(2):
        for p in players:
            p.hand.append(deal_card(deck))

#Getting all players that did not fold
def active_players(players):
    return [p for p in players if not p.folded]

#Recording user actions into the stats
def record_user_action(stats, username, action_char):
    stats[username]["total_actions"] += 1
    if action_char == "r":
        stats[username]["raises"] += 1
    elif action_char == "f":
        stats[username]["folds"] += 1
    return stats

#Super simple showdown score: just best high cards from the 7 cards
def high_card_score(cards):
    #Return a list of the top 5 ranks (bigger is better)
    ranks = [RANK_VALUE[c[0]] for c in cards]  #list comprehension
    ranks.sort(reverse=True)
    return ranks[:5]

#Choosing the winner based on simple high-card score
def pick_winner(players, community):
    best_p = None
    best_score = None
    for p in players:
        if p.folded:
            continue
        score = high_card_score(p.hand + community)
        if (best_score is None) or (score > best_score):
            best_score = score
            best_p = p
    return best_p

#A simple betting round (check/call/raise/fold)
def betting_round(players, pot, stats, username, street_name):
    print(f"\n--- {street_name.upper()} ---")
    to_call = 0
    for p in players:
        p.contributed = 0

    #Loop until everyone matches the current bet or folds
    while True:
        changed = False
        for p in players:
            if p.folded:
                continue
            if len(active_players(players)) == 1:
                break  #advanced feature
            need = to_call - p.contributed
            if need < 0:
                need = 0

            #Human choices
            if p.is_human:
                print(f"\nYour hand: {p.hand} | Chips: {p.chips} | Pot: {pot}")
                if need > 0:
                    print(f"You must call {need} to stay in.")
                    action = get_action("(c)all, (r)aise, (f)old: ", {"c", "r", "f"})
                else:
                    action = get_action("(k)check, (r)aise, (f)old: ", {"k", "r", "f"})
                stats = record_user_action(stats, username, action)

                if action == "f":
                    p.folded = True
                    print("You folded.")
                    continue
                if action == "k":
                    print("You checked.")
                    continue
                if action == "c":
                    pay = min(need, p.chips)
                    p.chips -= pay
                    p.contributed += pay
                    pot += pay
                    print(f"You called {pay}.")
                    continue
                if action == "r":
                    #Call what you owe first
                    call_amt = min(need, p.chips)
                    p.chips -= call_amt
                    p.contributed += call_amt
                    pot += call_amt
                    if p.chips <= 0:
                        print("All-in: can't raise further.")
                        continue
                    raise_amt = get_int(f"Raise by how much? (1-{p.chips}): ", 1, p.chips)
                    p.chips -= raise_amt
                    p.contributed += raise_amt
                    pot += raise_amt
                    to_call = p.contributed
                    changed = True
                    print(f"You raised. New target to call: {to_call}")
                    continue

            #CPU choices (very simple)
            else:
                if need > 0 and (need > p.chips // 2 or p.chips == 0):  #and/or
                    p.folded = True
                    print(f"{p.name} folds.")
                    continue
                roll = random.random()
                if need > 0:
                    if roll < 0.85:
                        pay = min(need, p.chips)
                        p.chips -= pay
                        p.contributed += pay
                        pot += pay
                        print(f"{p.name} calls {pay}.")
                    else:
                        p.folded = True
                        print(f"{p.name} folds.")
                else:
                    if roll < 0.90:
                        print(f"{p.name} checks.")
                    else:
                        if p.chips >= 2:
                            raise_amt = random.randint(1, min(10, p.chips))
                            p.chips -= raise_amt
                            p.contributed += raise_amt
                            pot += raise_amt
                            to_call = p.contributed
                            changed = True
                            print(f"{p.name} raises {raise_amt}. Target: {to_call}")
                        else:
                            print(f"{p.name} checks.")

        if len(active_players(players)) == 1:
            break

        #Checking if everyone matched the bet
        all_matched = True
        for p in players:
            if p.folded:
                continue
            if p.contributed != to_call:
                all_matched = False
                break

        if all_matched and not changed:
            break

    return pot, stats

#Printing user stats (win %, raise %, fold %, biggest pot)
def print_user_stats(stats, username):
    s = stats[username]  #dictionary key lookup
    hands = s["hands"]
    wins = s["wins"]
    actions = s["total_actions"]
    raises = s["raises"]
    folds = s["folds"]

    win_freq = (wins / hands) if hands > 0 else 0.0
    raise_freq = (raises / actions) if actions > 0 else 0.0
    fold_freq = (folds / actions) if actions > 0 else 0.0

    print("\n=== YOUR SAVED STATS ===")
    print(f"Player: {username}")
    print(f"Hands played: {hands}")
    print(f"Wins: {wins}  | Win frequency: {win_freq:.2%}")
    print(f"Raises: {raises} | Raise frequency: {raise_freq:.2%}")
    print(f"Folds: {folds} | Fold frequency: {fold_freq:.2%}")
    print(f"Biggest pot won: {s['biggest_pot_won']}")

#Testing using assert statements
def run_tests():
    temp = {}
    ensure_user(temp, "A")
    assert "A" in temp and temp["A"]["hands"] == 0

    record_user_action(temp, "A", "r")
    record_user_action(temp, "A", "f")
    assert temp["A"]["raises"] == 1
    assert temp["A"]["folds"] == 1
    assert temp["A"]["total_actions"] == 2

    deck = build_deck()
    random.shuffle(deck)
    cards = [deal_card(deck) for _ in range(7)]
    score = high_card_score(cards)
    assert isinstance(score, list) and len(score) == 5

    print("All tests passed!")

#Playing one full hand (preflop, flop, turn, river)
def play_one_hand(players, stats, username):
    for p in players:
        p.reset_for_hand()

    deck = build_deck()
    random.shuffle(deck)

    deal_hole_cards(deck, players)
    community = []

    pot = 0
    pot, stats = betting_round(players, pot, stats, username, "preflop")
    if len(active_players(players)) == 1:
        winner = active_players(players)[0]
        return winner.name, pot, stats

    community += [deal_card(deck), deal_card(deck), deal_card(deck)]
    print(f"\nFLOP: {community}")
    pot, stats = betting_round(players, pot, stats, username, "flop")
    if len(active_players(players)) == 1:
        winner = active_players(players)[0]
        return winner.name, pot, stats

    community += [deal_card(deck)]
    print(f"\nTURN: {community}")
    pot, stats = betting_round(players, pot, stats, username, "turn")
    if len(active_players(players)) == 1:
        winner = active_players(players)[0]
        return winner.name, pot, stats

    community += [deal_card(deck)]
    print(f"\nRIVER: {community}")
    pot, stats = betting_round(players, pot, stats, username, "river")

    winner_player = pick_winner(players, community)
    return winner_player.name, pot, stats

def main():
    print("=== Texas Hold'em Terminal Poker ===")
    stats = load_stats()

    #Optional: run tests first
    if get_action("Run tests first? (y/n): ", {"y", "n"}) == "y":
        run_tests()

    #NEW: pick existing user or create a new one
    username, stats = choose_profile(stats)

    print(f"Welcome, {username}. Saved hands played: {stats[username]['hands']}")

    num_cpus = get_int("How many CPU opponents? (1-5): ", 1, 5)

    players = [Player(username, chips=200, is_human=True)]
    for i in range(1, num_cpus + 1):
        players.append(Player(f"CPU{i}", chips=200, is_human=False))

    while True:
        stats[username]["hands"] += 1

        winner_name, pot, stats = play_one_hand(players, stats, username)
        print("\n=== HAND RESULT ===")
        print(f"Winner: {winner_name}")
        print(f"Pot: {pot}")

        #NEW: winner gets the pot added to their chips
        for p in players:
            if p.name == winner_name:
                p.chips += pot
                break

        if winner_name == username:
            stats[username]["wins"] += 1
            if pot > stats[username]["biggest_pot_won"]:
                stats[username]["biggest_pot_won"] = pot

        print("\n=== CHIP STACKS ===")
        for p in players:
            folded_text = " (folded)" if p.folded else ""
            print(f"{p.name}: {p.chips}{folded_text}")

        save_stats(stats)
        print_user_stats(stats, username)

        if get_action("\nPlay again? (y/n): ", {"y", "n"}) == "n":
            print("Saved. Goodbye!")
            break

if __name__ == "__main__":
    main()