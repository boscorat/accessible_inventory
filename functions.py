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


def get_instruction():
    while True:
        cmd_input = str(input("\nWhat is your instruction? ")).strip()
        cmd = get_command(cmd_input)
        if cmd:
            instruction = split_command(cmd, cmd_input)
            if instruction:
                return {"instruction": instruction, "input": cmd_input}
        print(
            f"{Bcolors.FAIL}That is not a valid instruction - please try again or type 'help'{Bcolors.END}"
        )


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
        raise ValueError(
            f"{Bcolors.FAIL}That is not a valid instruction - please try again or type 'help'{Bcolors.END}"
        )


def get_command(instruction: str):
    try:
        valid_inputs = ["add", "remove", "show", "help"]
        command = (
            instruction.lower().strip().partition(" ")[0]
        )  # 1st word is the command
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
        print(
            f"{Bcolors.FAIL}Something went wrong - did you include a quantity, an item, and a location?{Bcolors.END}"
        )
        return None
