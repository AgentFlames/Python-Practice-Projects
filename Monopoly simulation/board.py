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
