from inflex import Noun

class Bcolors:
    HEAD = '\033[95m'
    OK = '\033[92m'
    FAIL = '\033[91m'
    BOLD = '\033[1m'
    END = '\033[0m'

welcome = (
    f"\n{Bcolors.BOLD}{Bcolors.HEAD}Welcome to the Accessible Inventory Application\n"
    f"-----------------------------------------------{Bcolors.END}"
)

inv_help = (
    "\n"
    f"{Bcolors.BOLD}Help - entering instructions{Bcolors.END}\n\n"
    "Adding or Removing inventory items:\n"
    "your instruction should be in the format of add|remove qty item(s) to|from location\n"
    f"e.g. {Bcolors.OK}'add 3 red chairs to the dining room'{Bcolors.END} or {Bcolors.OK}'remove 1 desk from the study'{Bcolors.END}\n"
    "\n"
    "Showing inventory of an item or contents of a location:\n"
    "your instruction should be in the format of show item|location\n"
    f"e.g. {Bcolors.OK}'show red tables'{Bcolors.END} or {Bcolors.OK}'show small chair'{Bcolors.END} or {Bcolors.OK}'show lounge'{Bcolors.END}\n"
    f"or you can get a full report by item with {Bcolors.OK}'show all items'{Bcolors.END} or by location with {Bcolors.OK}'show all locations'{Bcolors.END}\n\n"
    f"Entering the instruction {Bcolors.OK}'help'{Bcolors.END} will show these instructions again\n"
)

items_list = []
locations_list = []
inventory_list = []


class Master:
    """class that can be used as a parent for both items and locations"""

    def __init__(self, description: str = None):
        self.description = (
            description.lower()
        )  # ensures consistency by lowering case of description
        _adjectives: list[str] = get_part_of_speech(self.description)[
            "adjectives"
        ]  # strips out a list of adjectives
        _noun: str = get_part_of_speech(self.description)["noun"]
        _key: str = get_key(_adjectives, _noun)
        self._noun = _noun
        self._adjectives = _adjectives
        self._key = _key

    @property
    def clean_desc(self):
        adjectives = " ".join(self._adjectives)
        noun = self.noun
        if adjectives:
            return f"{adjectives} {noun}"
        else:
            return f"{noun}"

    def __str__(self):
        return self.clean_desc

    @property
    def key(self):
        return self._key

    @property
    def noun(self):
        return self._noun

    @property
    def adjectives(self):
        return self._adjectives


class Item(Master):

    @property
    def exists(self):
        current_items = [item["item_key"] for item in items_list]
        if self.key in current_items:
            return True
        else:
            return False

    def create_new(self):
        items_list.append(
            {
                "item_key": self.key,
                "noun": self.noun,
                "adjectives": self.adjectives,
                "description": self.clean_desc,
            }
        )


class Location(Master):
    @property
    def exists(self):
        current_locations = [loc["location_key"] for loc in locations_list]
        if self.key in current_locations:
            return True
        else:
            return False

    def create_new(self):
        locations_list.append(
            {
                "location_key": self.key,
                "noun": self.noun,
                "adjectives": self.adjectives,
                "description": self.clean_desc,
            }
        )


def main():
    print(welcome)
    print(inv_help)
    while True:
        inst = get_instruction()
        instruction = inst["instruction"]
        command = instruction["command"]
        if command == "help":
            print(inv_help)
        elif command in ["add", "remove"]:
            quantity = instruction["qty"]
            item = Item(instruction["item"])
            location = Location(instruction["location"])
            if not item.exists:
                item.create_new()
            if not location.exists:
                location.create_new()
            if result := inventory_update(command, quantity, item.key, location.key):
                match result:
                    case 1:
                        if command == "add":
                            print(f"{Bcolors.OK}Success! {str(quantity)} {item} added to {location}{Bcolors.END}")
                        else:
                            print(f"{Bcolors.OK}Success! {str(quantity)} {item} removed from {location}{Bcolors.END}")
                    case -1:
                        print(f"{Bcolors.FAIL}Failure! there aren't {str(quantity)} {item}s in {location}{Bcolors.END}")
                    case -2:
                        print(f"{Bcolors.FAIL}Failure! there aren't any {item}s in {location}{Bcolors.END}")
        elif command in ["show"]:
            show_item = instruction["item"]
            show_location = instruction["location"]
            if show_item:
                if show_item == "all items":
                    print_inventory_by_item()
                else:
                    print_inventory_by_item(show_item)
            if show_location:
                if show_location == "all locations":
                    print_inventory_by_location()
                else:
                    print_inventory_by_location(show_location)


def print_inventory_by_item(specific_item_key: str = None):
    for item in items_list:
        if specific_item_key and item["item_key"] != specific_item_key:
            continue  # continue to the next item
        header = f"\n{Bcolors.HEAD}{get_description(key=item["item_key"], inv_type="item", plural=False)} locations:{Bcolors.END}"
        detail = ""
        for inv in inventory_list:
            if inv["item_key"] == item["item_key"]:
                detail = (
                    detail
                    + "\n"
                    + str(inv["qty"])
                    + " in the "
                    + get_description(
                        key=inv["location_key"], inv_type="location", plural=False
                    )
                )
        detail = detail + "\n"
        if detail:
            print(header, detail)


def print_inventory_by_location(specific_location_key: str = None):
    for location in locations_list:
        if specific_location_key and location["location_key"] != specific_location_key:
            continue
        header = f"\n{Bcolors.HEAD}{get_description(key=location["location_key"], inv_type="location", plural= False)} contents:{Bcolors.END}"
        detail = ""
        for inv in inventory_list:
            if inv["location_key"] == location["location_key"]:
                if inv["qty"] > 1:
                    item_desc = get_description(
                        key=inv["item_key"], inv_type="item", plural=True
                    )
                else:
                    item_desc = get_description(
                        key=inv["item_key"], inv_type="item", plural=False
                    )
                detail = detail + "\n" + str(inv["qty"]) + " " + item_desc
        if detail:
            print(header, detail)


def get_description(key: str, inv_type: str, plural: bool = False):
    if inv_type == "item":
        if not plural:
            desc = [
                item["description"] for item in items_list if item["item_key"] == key
            ]
        else:
            desc = [
                item["description"].replace(item["noun"], Noun(item["noun"]).plural())
                for item in items_list
                if item["item_key"] == key
            ]
    elif inv_type == "location":
        desc = [
            location["description"]
            for location in locations_list
            if location["location_key"] == key
        ]
    else:
        return None
    return desc[0]


def inventory_update(cmd, qty, item, loc):
    inv_key = item + "_" + loc
    current_record = next(
        (rec for rec in inventory_list if rec["key"] == inv_key), None
    )
    if cmd == "remove":
        qty = qty * -1
    if current_record:
        new_qty = current_record["qty"] + qty
        if new_qty < 0:
            result = -1  # removal results in a negative inventory qty
        else:
            current_record["qty"] = current_record["qty"] + qty
            if current_record["qty"] == 0:
                inventory_list.remove(current_record)
            result = 1  # removal or addition succeeds
    else:
        if cmd == "remove":
            result = -2  # there are none to remove
        else:
            inventory_list.append(
                {"key": inv_key, "item_key": item, "location_key": loc, "qty": qty}
            )
            result = 1  # addition succeeds
    return result


def get_instruction():
    while True:
        cmd_input = str(input("\nWhat is your instruction? ")).strip()
        cmd = get_command(cmd_input)
        if cmd:
            instruction = split_command(cmd, cmd_input)
            if instruction:
                return {"instruction": instruction, "input": cmd_input}
        print(f"{Bcolors.FAIL}That is not a valid instruction - please try again or type 'help'{Bcolors.END}")


def get_key(*args):
    word_list = []
    for arg in args:
        if type(arg) == list:
            for word in arg:
                word_list.append(str(word).strip().lower())
        else:
            words = list(arg.lower().split(" "))
            word_list = word_list + words
    word_list.sort()
    if word_list:
        key = "_".join(word_list)
        if len(key) > 0:
            return key
        else:
            raise ValueError(f"{Bcolors.FAIL}That is not a valid instruction - please try again or type 'help'{Bcolors.END}")
    else:
        raise ValueError(inv_help)


def get_part_of_speech(text: str):
    words = text.split(" ")
    words_length = len(words)
    excludes = ("a", "the", "my", "an")
    noun = words[words_length - 1]
    adjectives = list()
    for word in words:
        if word != noun and word not in excludes and word:
            adjectives.append(word)

    noun = Noun(noun).singular()
    if noun:
        return {"noun": noun, "adjectives": adjectives}
    else:
        raise ValueError(f"{Bcolors.FAIL}That is not a valid instruction - please try again or type 'help'{Bcolors.END}")

def get_command(instruction: str):
    try:
        valid_inputs = ["add", "remove", "show", "help"]
        command = instruction.lower().strip().partition(" ")[0]  # 1st word is the command
        if not command in valid_inputs:
            return None
        else:
            return command
    except ValueError:
        return None


def split_command(command, instruction):
    try:
        instruction = instruction.partition(" ")[2]  # strip off the command
        item = ""
        location = ""
        if command in ["add", "remove"]:
            qty = int(
                instruction.partition(" ")[0]
            )  # 2nd word is the quantity if this is an add or remove
            cmd_input = instruction.partition(" ")[2]  # strip off the quantity
        else:
            qty = 0
            cmd_input = instruction
        if command == "add":
            item, location = cmd_input.replace(" the", "").split(" to ")
        elif command == "remove":
            item, location = cmd_input.replace(" the", "").split(" from ")
        elif command == "show":
            clean = cmd_input.replace("the ", "").replace("me ", "")
            show_item = Item(clean)
            show_location = Location(clean)
            if show_item.exists:
                item = show_item.key
            elif clean == "all items":
                item = clean
            if show_location.exists:
                location = show_location.key
            elif clean == "all locations":
                location = clean
            if not item and not location:
                print(
                    f"{clean} doesn't exists, either an item or a location, please try again"
                )
                return None
        elif command == "help":
            item = ""
            location = ""
            qty = 0
        else:
            return None

        return {
            "command": command,
            "item": item,
            "location": location,
            "qty": qty,
        }
    except ValueError:
        print(f"{Bcolors.FAIL}Something went wrong - did you include a quantity, an item, and a location?{Bcolors.END}")
        return None


if __name__ == "__main__":
    main()
