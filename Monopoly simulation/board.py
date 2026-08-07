"""Board and card data for Monopoly: The Mega Edition.

THIS IS THE ONLY FILE TO EDIT when swapping in verified card text or
adjusting the board. engine.py reads cards purely through their
"effect" / "target" / "amount" fields and never looks at "id" or "desc",
so replacing a deck wholesale requires no engine changes.

CAVEAT: the Chance and Community Chest decks below are APPROXIMATED from
standard Monopoly. They are NOT verified Mega Edition text. The speed die
face layout is likewise an assumption.
"""

BOARD = [
    {"idx": 0,  "name": "GO",                   "type": "corner"},
    {"idx": 1,  "name": "Old Kent Road",         "type": "property", "group": "Brown",     "price": 60},
    {"idx": 2,  "name": "Community Chest",       "type": "community_chest"},
    {"idx": 3,  "name": "The Whitechapel",       "type": "property", "group": "Brown",     "price": 60},
    {"idx": 4,  "name": "Elephant And Castle",   "type": "property", "group": "Brown",     "price": 60},
    {"idx": 5,  "name": "Income Tax",            "type": "tax", "amount": 200},
    {"idx": 6,  "name": "King's Cross Station",  "type": "railroad"},
    {"idx": 7,  "name": "The Angel Islington",   "type": "property", "group": "LightBlue", "price": 100},
    {"idx": 8,  "name": "Euston Road",           "type": "property", "group": "LightBlue", "price": 100},
    {"idx": 9,  "name": "Chance",                "type": "chance"},
    {"idx": 10, "name": "Gas Company",           "type": "utility"},
    {"idx": 11, "name": "Pentonville",           "type": "property", "group": "LightBlue", "price": 120},
    {"idx": 12, "name": "Edgware Road",          "type": "property", "group": "LightBlue", "price": 120},
    {"idx": 13, "name": "In Jail/Just Visiting", "type": "corner_jail"},
    {"idx": 14, "name": "Auction",               "type": "special_auction"},
    {"idx": 15, "name": "Pall Mall",             "type": "property", "group": "Pink",      "price": 140},
    {"idx": 16, "name": "Whitehall",             "type": "property", "group": "Pink",      "price": 140},
    {"idx": 17, "name": "Electric Company",      "type": "utility"},
    {"idx": 18, "name": "Northumberland Avenue", "type": "property", "group": "Pink",      "price": 160},
    {"idx": 19, "name": "Downing Street",        "type": "property", "group": "Pink",      "price": 160},
    {"idx": 20, "name": "Marylebone Station",    "type": "railroad"},
    {"idx": 21, "name": "Bow Street",            "type": "property", "group": "Orange",    "price": 180},
    {"idx": 22, "name": "Community Chest",       "type": "community_chest"},
    {"idx": 23, "name": "Marlborough Street",    "type": "property", "group": "Orange",    "price": 180},
    {"idx": 24, "name": "Vine Street",           "type": "property", "group": "Orange",    "price": 200},
    {"idx": 25, "name": "High Holborn",          "type": "property", "group": "Orange",    "price": 200},
    {"idx": 26, "name": "Free Parking",          "type": "corner"},
    {"idx": 27, "name": "Strand",                "type": "property", "group": "Red",       "price": 220},
    {"idx": 28, "name": "Chance",                "type": "chance"},
    {"idx": 29, "name": "Fleet Street",          "type": "property", "group": "Red",       "price": 220},
    {"idx": 30, "name": "Trafalgar Square",      "type": "property", "group": "Red",       "price": 240},
    {"idx": 31, "name": "Aldwych",               "type": "property", "group": "Red",       "price": 240},
    {"idx": 32, "name": "Bus Ticket",            "type": "special_bus_ticket"},
    {"idx": 33, "name": "Fenchurch St Station",  "type": "railroad"},
    {"idx": 34, "name": "Leicester Square",      "type": "property", "group": "Yellow",    "price": 260},
    {"idx": 35, "name": "Coventry Street",       "type": "property", "group": "Yellow",    "price": 260},
    {"idx": 36, "name": "Water Works",           "type": "utility"},
    {"idx": 37, "name": "Piccadilly",            "type": "property", "group": "Yellow",    "price": 280},
    {"idx": 38, "name": "Shaftesbury Avenue",    "type": "property", "group": "Yellow",    "price": 280},
    {"idx": 39, "name": "Go To Jail",            "type": "corner_go_to_jail"},
    {"idx": 40, "name": "Regent Street",         "type": "property", "group": "Green",     "price": 300},
    {"idx": 41, "name": "Oxford Street",         "type": "property", "group": "Green",     "price": 300},
    {"idx": 42, "name": "Bond Street",           "type": "property", "group": "Green",     "price": 300},
    {"idx": 43, "name": "Community Chest",       "type": "community_chest"},
    {"idx": 44, "name": "Savile Row",            "type": "property", "group": "Green",     "price": 320},
    {"idx": 45, "name": "Liverpool St Station",  "type": "railroad"},
    {"idx": 46, "name": "Chance",                "type": "chance"},
    {"idx": 47, "name": "Birthday Gift",         "type": "special_birthday"},
    {"idx": 48, "name": "Park Lane",             "type": "property", "group": "DarkBlue",  "price": 350},
    {"idx": 49, "name": "Mayfair",               "type": "property", "group": "DarkBlue",  "price": 350},
    {"idx": 50, "name": "Bank Deposit",          "type": "special_bank_deposit", "amount": 100},
    {"idx": 51, "name": "Knightsbridge",         "type": "property", "group": "DarkBlue",  "price": 400},
]

# ---------------------------------------------------------------------------
# Derived lookups. Built once at import. Do not edit by hand -- these follow
# from BOARD above, so editing BOARD is enough.
# ---------------------------------------------------------------------------

NUM_SPACES = len(BOARD)                 # 52
JAIL_IDX = 13
GO_TO_JAIL_IDX = 39
IN_JAIL_SLOT = NUM_SPACES               # slot 52: forcibly jailed
NUM_SLOTS = NUM_SPACES + 1              # 53

STREETS = tuple(s["idx"] for s in BOARD if s["type"] == "property")
RAILROADS = tuple(s["idx"] for s in BOARD if s["type"] == "railroad")
UTILITIES = tuple(s["idx"] for s in BOARD if s["type"] == "utility")
PURCHASABLE = tuple(sorted(STREETS + RAILROADS + UTILITIES))
CARD_SPACES = tuple(
    s["idx"] for s in BOARD if s["type"] in ("chance", "community_chest")
)

RAILROAD_SET = frozenset(RAILROADS)
UTILITY_SET = frozenset(UTILITIES)
PURCHASABLE_SET = frozenset(PURCHASABLE)
CARD_SPACE_SET = frozenset(CARD_SPACES)

GROUP_OF = {s["idx"]: s.get("group") for s in BOARD}
GROUP_ORDER = (
    "Brown", "LightBlue", "Pink", "Orange",
    "Red", "Yellow", "Green", "DarkBlue",
)
GROUP_MEMBERS = {
    group: tuple(idx for idx in STREETS if GROUP_OF[idx] == group)
    for group in GROUP_ORDER
}

# Slot 13 counts Just Visiting only; forcible jailings land in slot 52.
SLOT_NAMES = [s["name"] for s in BOARD] + ["In Jail (sent)"]
SLOT_NAMES[JAIL_IDX] = "Just Visiting"

CHANCE_CARDS = [
    {"id": 1,  "desc": "Advance to GO (collect £200)",                  "effect": "advance_to", "target": 0},
    {"id": 2,  "desc": "Advance to Mayfair",                            "effect": "advance_to", "target": 49},
    {"id": 3,  "desc": "Advance to Trafalgar Square",                   "effect": "advance_to", "target": 30},
    {"id": 4,  "desc": "Advance to nearest Railroad (1)",               "effect": "advance_to_nearest", "target": "railroad"},
    {"id": 5,  "desc": "Advance to nearest Railroad (2)",               "effect": "advance_to_nearest", "target": "railroad"},
    {"id": 6,  "desc": "Advance to nearest Utility",                    "effect": "advance_to_nearest", "target": "utility"},
    {"id": 7,  "desc": "Go back 3 spaces",                              "effect": "go_back", "amount": 3},
    {"id": 8,  "desc": "Go directly to Jail",                           "effect": "go_to_jail"},
    {"id": 9,  "desc": "Get Out of Jail Free",                          "effect": "noop"},
    {"id": 10, "desc": "Take a trip to King's Cross Station",           "effect": "advance_to", "target": 6},
    {"id": 11, "desc": "Take a walk on the Strand",                     "effect": "advance_to", "target": 27},
    {"id": 12, "desc": "Bank pays you dividend of £50",                 "effect": "noop"},
    {"id": 13, "desc": "Pay poor tax of £15",                           "effect": "noop"},
    {"id": 14, "desc": "You have been elected Chairman — pay each player £50", "effect": "noop"},
    {"id": 15, "desc": "Your building loan matures — collect £150",     "effect": "noop"},
    {"id": 16, "desc": "All Tickets Expire",                            "effect": "noop"},
]

COMMUNITY_CHEST_CARDS = [
    {"id": 1,  "desc": "Advance to GO (collect £200)",                  "effect": "advance_to", "target": 0},
    {"id": 2,  "desc": "Bank error in your favour — collect £200",      "effect": "noop"},
    {"id": 3,  "desc": "Doctor's fees — pay £50",                       "effect": "noop"},
    {"id": 4,  "desc": "Go directly to Jail",                           "effect": "go_to_jail"},
    {"id": 5,  "desc": "Holiday fund matures — collect £100",           "effect": "noop"},
    {"id": 6,  "desc": "Income tax refund — collect £20",               "effect": "noop"},
    {"id": 7,  "desc": "It's your birthday — collect £10 from each player", "effect": "noop"},
    {"id": 8,  "desc": "Life insurance matures — collect £100",         "effect": "noop"},
    {"id": 9,  "desc": "Pay hospital fees of £100",                     "effect": "noop"},
    {"id": 10, "desc": "Pay school fees of £50",                        "effect": "noop"},
    {"id": 11, "desc": "Receive £25 consultancy fee",                   "effect": "noop"},
    {"id": 12, "desc": "You are assessed for street repairs",           "effect": "noop"},
    {"id": 13, "desc": "You have won second prize in a beauty contest — collect £10", "effect": "noop"},
    {"id": 14, "desc": "You inherit £100",                              "effect": "noop"},
    {"id": 15, "desc": "Get Out of Jail Free",                          "effect": "noop"},
    {"id": 16, "desc": "All Tickets Expire",                            "effect": "noop"},
]

# Speed die. ASSUMPTION: face layout not confirmed against the Mega rulebook.
BUS = "BUS"
MR_M = "MR_M"
SPEED_DIE_FACES = [1, 2, 3, BUS, MR_M, MR_M]

# The complete set of effects engine.py knows how to apply. If a new card
# introduces an effect that is not in here, the engine raises rather than
# silently ignoring it.
KNOWN_EFFECTS = frozenset(
    {"noop", "go_to_jail", "advance_to", "advance_to_nearest", "go_back"}
)
