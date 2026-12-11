"""Core logic of the Smart Packing Reminder (no Streamlit code here)."""
import json
from pathlib import Path

DATA_FILE = Path(__file__).with_name("data.json")

TRIP_TYPES = ["Hostel to Home", "Home to Hostel", "College Trip / Tour"]
WEATHER = ["Normal", "Rainy", "Cold", "Hot"]

# Each item is (name, is_important)
COMMON = [("Phone", True), ("Phone charger", True), ("Wallet / cash", True),
          ("College ID card", True), ("Earphones", False),
          ("Water bottle", False), ("Toothbrush and paste", False)]

BY_TRIP = {
    "Hostel to Home": [("Room keys", True), ("Laptop and charger", True),
                       ("Study books", False), ("Laundry bag", False),
                       ("Leave permission / outpass", True)],
    "Home to Hostel": [("Room keys", True), ("Laptop and charger", True),
                       ("Fee receipt / documents", True), ("Medicines", True),
                       ("Records and notebooks", True), ("Bedsheet", False),
                       ("Snacks", False)],
    "College Trip / Tour": [("Tickets", True), ("Parent consent letter", True),
                            ("Medicines", True), ("Power bank", False),
                            ("Extra footwear", False), ("Camera", False)],
}

BY_WEATHER = {
    "Normal": [],
    "Rainy": [("Umbrella / raincoat", True), ("Plastic cover for gadgets", False)],
    "Cold": [("Sweater / jacket", True), ("Moisturiser", False)],
    "Hot": [("Cap", False), ("Sunscreen", False)],
}


def load_data():
    """Read saved data; start fresh if the file is missing or damaged."""
    data = {"trip": None, "forgotten": {}}
    try:
        data.update(json.loads(DATA_FILE.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        pass
    return data


def save_data(data):
    DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def make_item(name, important):
    return {"name": name, "important": important, "packed": False}


def generate_checklist(trip_type, days, weather, forgotten):
    """Build a checklist. Items forgotten before become important."""
    items = {}
    for name, important in COMMON + BY_TRIP[trip_type] + BY_WEATHER[weather]:
        items[name.lower()] = make_item(name, important)

    clothes = f"Clothes ({min(days, 7)} sets)"
    items[clothes.lower()] = make_item(clothes, True)

    for name in forgotten:
        key = name.lower()
        if key.startswith("clothes ("):
            key = clothes.lower()
        if key in items:
            items[key]["important"] = True
        else:
            items[key] = make_item(name, True)

    # Important items come first
    return sorted(items.values(), key=lambda item: not item["important"])


def add_item(checklist, name, important):
    """Add a custom item. Returns False if it is empty or already present."""
    name = name.strip()
    if not name or any(i["name"].lower() == name.lower() for i in checklist):
        return False
    checklist.append(make_item(name, important))
    return True


def progress(checklist):
    """Return (packed count, total count)."""
    return sum(i["packed"] for i in checklist), len(checklist)


def missing_important(checklist):
    return [i["name"] for i in checklist if i["important"] and not i["packed"]]


def record_forgotten(forgotten, names):
    """Count how many times each item has been forgotten."""
    for name in names:
        forgotten[name] = forgotten.get(name, 0) + 1
