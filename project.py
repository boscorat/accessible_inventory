from inflex import Noun
from classes_old import (
    Bcolors,
    Master,
    Item,
    Location,
)  # Import the classes from the new file
from functions import *  # Import all functions from the new file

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
                            print(
                                f"{Bcolors.OK}Success! {str(quantity)} {item} added to {location}{Bcolors.END}"
                            )
                        else:
                            print(
                                f"{Bcolors.OK}Success! {str(quantity)} {item} removed from {location}{Bcolors.END}"
                            )
                    case -1:
                        print(
                            f"{Bcolors.FAIL}Failure! there aren't {str(quantity)} {item}s in {location}{Bcolors.END}"
                        )
                    case -2:
                        print(
                            f"{Bcolors.FAIL}Failure! there aren't any {item}s in {location}{Bcolors.END}"
                        )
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


if __name__ == "__main__":
    main()
