import logging
import sqlite3
import uuid

from errors import (
    InventoryRemoveExcessiveError,
    InventoryRemoveZeroError,
    ItemDeleteHasInventoryError,
    LocationDeleteHasInventoryError,
    MasterGKError,
    MasterGPOSError,
)
from inflex import Noun

from modules.sql_inventory import *

logger = logging.getLogger(__name__)
logging.basicConfig(filename="event.log", encoding="utf-8", level=logging.INFO)


class Bcolors:
    HEAD = "\033[95m"
    OK = "\033[92m"
    FAIL = "\033[91m"
    BOLD = "\033[1m"
    END = "\033[0m"


class Master:
    """
    A base class that can be used as a parent for both items and locations.

    Attributes:
        description (str): The description of the item or location.
        noun (str): The noun part of the description.
        adjectives (list[str]): The adjectives part of the description.
        key (str): A unique key generated from the adjectives and noun.
        plural (str): The plural form of the description.
        singular (str): The singular form of the description.
        plural_caps (str): The capitalized plural form of the description.
        singular_caps (str): The capitalized singular form of the description.
        plural_title (str): The title-cased plural form of the description.
        singular_title (str): The title-cased singular form of the description.
        id (UUID): A unique identifier for the item or location.

    Methods:
        get_key(adjectives, noun) -> str: Generates a unique key from adjectives and noun.
        get_part_of_speech(description, speech_part) -> str | list[str]: Extracts the noun or adjectives from the description.
    """

    def __init__(
        self,
        description: str = None,
    ):
        self.description = (
            description.lower() if description else ""
        )  # ensures consistency by lowering case of description
        self.noun: str = Master.get_part_of_speech(self.description, speech_part="noun")
        self.adjectives: list[str] = Master.get_part_of_speech(
            self.description, speech_part="adjectives"
        )
        self.key: str = Master.get_key(self.adjectives, self.noun)
        self.plural = str(
            " ".join(self.adjectives) + " " + Noun(self.noun).plural()
        ).strip()
        self.singular = str(
            " ".join(self.adjectives) + " " + Noun(self.noun).singular()
        ).strip()
        self.plural_caps = self.plural.capitalize()
        self.singular_caps = self.singular.capitalize()
        self.plural_title = self.plural.title()
        self.singular_title = self.singular.title()
        self.id = uuid.uuid4()

    @property
    def description(self):
        return self._description

    @property
    def noun(self):
        return self._noun

    @property
    def adjectives(self):
        return self._adjectives

    @classmethod
    def get_key(cls, adjectives, noun) -> str:
        word_list = list(adjectives)
        word_list.append(noun)
        word_list.sort()
        key = "_".join(word_list)
        if key:
            return key
        else:
            raise MasterGKError("Master get_key error")

    @classmethod
    def get_part_of_speech(cls, description, speech_part) -> str | list[str]:
        words = description.split(" ")
        words_length = len(words)
        excludes = ("a", "the", "my", "an")
        if words_length == 0:
            raise MasterGPOSError("Description is empty")
        noun = words[words_length - 1]
        if speech_part == "noun":
            return Noun(noun).singular()
        elif speech_part == "adjectives":
            adjectives = list()
            for word in words:
                if word != noun and word not in excludes and word:
                    adjectives.append(word)
            return adjectives
        else:
            raise MasterGPOSError("Master get_part_of_speech error")


class Item(Master):
    def __init__(self, description: str):
        """
        Initialize an Item instance. If the item does not exist in the database,
        it creates a new entry. If it exists, it updates the entry if necessary.
        """
        super().__init__(description)
        if not self.exists:  # if item does not exist, create a new entry
            self.create_new()
        else:  # if item exists, update the entry if necessary
            self.id = self._get_item_id()  # get the item ID from the database
            db_description = (
                self._get_db_description()
            )  # get the item description from the database
            if (
                self.singular != db_description
            ):  # if the item description does not match the database description, update the database entry
                self.update_existing()
            else:
                logger.info("Item exists and matches")

    def __str__(self):
        return f"{self.singular_title} (total inventory: {self.item_inventory})"

    def show_inventory(self):
        print("showing item inventory")

    @property
    def exists(self) -> bool:
        """
        Check if the item exists in the database.
        """
        result = select_item(item_key=self.key, fields="item_id")
        return bool(result)

    @property
    def item_inventory(self) -> bool:
        """
        Total inventory for an item.
        """
        result = select_inventory(item_id=self.id, fields="quantity")
        if result:
            return sum(result[0])
        else:
            return 0

    def create_new(self):
        """
        Create a new item in the database.
        """
        if not self.exists:
            try:
                insert_item(
                    item_id=self.id,
                    item_key=self.key,
                    noun=self.noun,
                    adjectives=" ".join(self.adjectives),
                    description_singular=self.singular,
                    description_plural=self.plural,
                )
                logger.info("Item created successfully")
            except sqlite3.Error as e:
                logger.error(f"Error creating item: {e}")
        else:
            logger.info("Item already exists")

    def update_existing(self):
        """
        Update an existing item in the database.
        """
        if self.exists:
            try:
                update_item(
                    item_key=self.key,
                    adjectives=" ".join(self.adjectives),
                    description_singular=self.singular,
                    description_plural=self.plural,
                )
                logger.info("Item updated successfully")
            except sqlite3.Error as e:
                logger.error(f"Error updating item: {e}")
        else:
            logger.info("Item does not exist")

    def select_existing(self):
        """
        Select an existing item from the database.
        """
        if self.exists:
            try:
                item_sql_row = select_item(item_key=self.key)
                logger.info("Item selected successfully")
                return item_sql_row
            except sqlite3.Error as e:
                logger.error(f"Error selecting item: {e}")
        else:
            logger.info("Item does not exist")

    def delete_existing(self):
        """
        Delete an existing item from the database.
        """
        if self.exists and not self.item_inventory:
            try:
                delete_item(item_key=self.key)
                logger.info("Item deleted successfully")
            except sqlite3.Error as e:
                logger.error(f"Error deleting item: {e}")
        elif self.item_inventory:
            logger.info("Cannot delete as item has inventory")
            raise ItemDeleteHasInventoryError("Cannot delete as item has inventory")
        else:
            logger.info("Item does not exist")

    def _get_item_id(self) -> str:
        """
        Retrieve the item ID from the database.
        """
        return select_item(item_key=self.key, fields="item_id")[0]

    def _get_db_description(self) -> str:
        """
        Retrieve the item description from the database.
        """
        return select_item(item_key=self.key, fields="description_singular")[0]


class Location(Master):
    def __init__(self, description: str):
        """
        Initialize a Location instance. If the location does not exist in the database,
        it creates a new entry. If it exists, it updates the entry if necessary.
        """
        super().__init__(description)
        if not self.exists:  # if location does not exist, create a new entry
            self.create_new()
        else:  # if location exists, update the entry if necessary
            self.id = self._get_location_id()  # get the location ID from the database
            db_description = (
                self._get_db_description()
            )  # get the location description from the database
            if (
                self.singular != db_description
            ):  # if the location description does not match the database description, update the database entry
                self.update_existing()
            else:
                logger.info("Location exists and matches")

    def __str__(self):
        return f"{self.singular_title} (total inventory: {self.location_inventory})"

    def show_inventory(self):
        print("showing location inventory")

    @property
    def exists(self) -> bool:
        """
        Check if the location exists in the database.
        """
        result = select_location(location_key=self.key, fields="location_id")
        return bool(result)

    @property
    def location_inventory(self) -> bool:
        """
        Total inventory for a location.
        """
        result = select_inventory(location_id=self.id, fields="quantity")
        if result:
            return sum(result[0])
        else:
            return 0

    def create_new(self):
        """
        Create a new location in the database.
        """
        if not self.exists:
            try:
                insert_location(
                    location_id=self.id,
                    location_key=self.key,
                    noun=self.noun,
                    adjectives=" ".join(self.adjectives),
                    description=self.singular,
                )
                logger.info("Location created successfully")
            except sqlite3.Error as e:
                logger.error(f"Error creating location: {e}")
        else:
            logger.info("Location already exists")

    def update_existing(self):
        """
        Update an existing location in the database.
        """
        if self.exists:
            try:
                update_location(
                    location_key=self.key,
                    adjectives=" ".join(self.adjectives),
                    description=self.singular,
                )
                logger.info("Location updated successfully")
            except sqlite3.Error as e:
                logger.error(f"Error updating location: {e}")
        else:
            logger.info("Location does not exist")

    def select_existing(self):
        """
        Select an existing location from the database.
        """
        if self.exists:
            try:
                location_sql_row = select_location(location_key=self.key)
                logger.info("Location selected successfully")
                return location_sql_row
            except sqlite3.Error as e:
                logger.error(f"Error selecting location: {e}")
        else:
            logger.info("Location does not exist")

    def delete_existing(self):
        """
        Delete an existing location from the database.
        """
        if self.exists and not self.location_inventory:
            try:
                delete_location(location_key=self.key)
                logger.info("Location deleted successfully")
            except sqlite3.Error as e:
                logger.error(f"Error deleting location: {e}")
        elif self.location_inventory:
            logger.info("Cannot delete as location has inventory")
            raise LocationDeleteHasInventoryError(
                "Cannot delete as location has inventory"
            )
        else:
            logger.info("Location does not exist")

    def _get_location_id(self) -> str:
        """
        Retrieve the location ID from the database.
        """
        return select_location(location_key=self.key, fields="location_id")[0]

    def _get_db_description(self) -> str:
        """
        Retrieve the location description from the database.
        """
        return select_location(location_key=self.key, fields="description")[0]


class Inventory:
    def __init__(self, location, item, quantity):
        self.location = location
        self.item = item
        self.quantity = quantity
        if not self.exists:
            if self.quantity > 0:
                self.new_quantity = self.quantity
                self.id = uuid.uuid4()
                self.create_new()
            else:
                logger.info(
                    f"There are no {self.item.plural} in {self.location.description} to remove"
                )
                raise InventoryRemoveZeroError(
                    f"There are no {self.item.plural} in {self.location.description} to remove"
                )
        else:
            self.id = self._get_inventory_id()
            db_quantity = self._get_db_quantity()
            self.new_quantity = db_quantity + self.quantity
            if self.new_quantity > 0:
                self.update_existing()
            elif self.new_quantity == 0:
                self.delete_existing()
                if not self.item.item_inventory:
                    self.item.delete_existing()
            else:  # new_quantity < 0
                logger.info(
                    f"There are not enough {self.item.plural} in {self.location.description} to remove"
                )
                raise InventoryRemoveExcessiveError(
                    f"There are not enough {self.item.plural} in {self.location.description} to remove"
                )

    def __str__(self):
        if self.new_quantity > 0:
            return f"{self.new_quantity} {self.item.plural if self.quantity > 1 else self.item.singular} in {self.location.description}"
        else:
            return f"No {self.item.plural} in {self.location.description}"

    @staticmethod
    def show_all(anchor: str = "item"):  # can be item or class
        print(f"showing all {anchor} inventory")

    @property
    def exists(self) -> bool:
        result = select_inventory(
            location_id=self.location.id, item_id=self.item.id, fields="inventory_id"
        )
        return bool(result)

    def create_new(self):
        if not self.exists:
            try:
                insert_inventory(
                    inventory_id=self.id,
                    location_id=self.location.id,
                    item_id=self.item.id,
                    quantity=self.quantity,
                )
                logger.info("Inventory created successfully")
            except sqlite3.Error as e:
                logger.error(f"Error creating inventory: {e}")
        else:
            logger.info("Inventory already exists")

    def update_existing(self):
        if self.exists:
            try:
                update_inventory(
                    location_id=self.location.id,
                    item_id=self.item.id,
                    quantity=self.new_quantity,
                )
                logger.info("Inventory updated successfully")
            except sqlite3.Error as e:
                logger.error(f"Error updating inventory: {e}")
        else:
            logger.info("Inventory does not exist")

    def delete_existing(self):
        if self.exists:
            try:
                delete_inventory(inventory_id=self.id)
                logger.info("Inventory deleted successfully")
            except sqlite3.Error as e:
                logger.error(f"Error deleting inventory: {e}")
        else:
            logger.info("Inventory does not exist")

    def _get_inventory_id(self) -> str:
        return select_inventory(
            location_id=self.location.id, item_id=self.item.id, fields="inventory_id"
        )[0]

    def _get_db_quantity(self) -> int:
        return select_inventory(
            location_id=self.location.id, item_id=self.item.id, fields="quantity"
        )[0]


class Instruction:
    def __init__(self, instruction: str = None):
        self.instruction = instruction
        self.item = self.get_item()
        self.locations = self.get_locations()

    def action_instruction(self):
        if self._command in ["add", "remove", "move"]:
            for loc in self.locations:
                Inventory(loc["location"], self.item, self.qty * loc["modifier"])
        elif self._command == "show":
            if self.item.exists:
                self.item.show_inventory()
            elif self.locations:
                for loc in self.locations:
                    loc["location"].show_inventory()
            else:
                logger.error("show failed")
        elif self._command == "help":
            print("help!")

    def get_item(self):
        match self._command:
            case "add":
                return Item(self._instruction_short.partition(" to ")[0].strip())
            case "remove":
                return Item(self._instruction_short.partition(" from ")[0].strip())
            case "show":
                return Item(self._instruction_short)
            case "move":
                return Item(self._instruction_short.partition(" from ")[0].strip())
            case "help":
                return None

    def get_locations(self):
        locations = list()
        match self._command:
            case "add":
                locations.append(
                    {
                        "modifier": 1,
                        "location": Location(
                            self._instruction_short.partition(" to ")[2].strip()
                        ),
                    }
                )
            case "remove":
                locations.append(
                    {
                        "modifier": -1,
                        "location": Location(
                            self._instruction_short.partition(" from ")[2].strip()
                        ),
                    }
                )
            case "show":
                locations.append(
                    {
                        "modifier": 0,
                        "location": Location(self._instruction_short.strip()),
                    }
                )
            case "move":
                sans_item = self._instruction_short.partition(" from ")[2].strip()
                locations.append(
                    {
                        "modifier": -1,
                        "location": Location(sans_item.partition(" to ")[0].strip()),
                    }
                )
                locations.append(
                    {
                        "modifier": 1,
                        "location": Location(sans_item.partition(" to ")[2].strip()),
                    }
                )
            case "help":
                locations = None
        return locations

    # @property
    # def command(self):
    #     return self._command

    @property
    def instruction(self):
        return self._instruction

    @instruction.setter
    def instruction(self, instruction):
        while True:
            instruction = input("What would you like to do? ").strip().lower()
            self._command = instruction.partition(" ")[0]
            if self._command in ["add", "remove", "show", "move", "help"]:
                self._instruction = instruction
                self._instruction_short = instruction.partition(" ")[2].strip()
                # check for a quanity
                if self._command in ["add", "remove", "move"]:
                    if self._instruction_short.partition(" ")[0].isnumeric():
                        self.qty = int(
                            self._instruction_short.partition(" ")[0].strip()
                        )
                        self._instruction_short = self._instruction_short.partition(
                            " "
                        )[2].strip()
                    else:
                        logger.info("Invalid quantity")
                        print("Have you missed out the quantity? Please try again")
                break
            else:
                logger.info(f"Invalid instruction: {instruction}")
                print(
                    "Your instruction needs to start with 'add', 'remove', 'show', 'move', or 'help' - please try again"
                )
                continue


def main():
    # Item("lounge").delete_existing()
    print(select_inventory())
    instruction = Instruction()
    # print(instruction.instruction)
    # print(instruction._instruction_short)
    # print(instruction.item)
    # print(instruction.qty)
    # for location in instruction.locations:
    #     print(location["action"], location["location"])

    instruction.action_instruction()
    print(select_inventory())


if __name__ == "__main__":
    main()

    # @property
    # def clean_desc(self):
    #     adjectives = " ".join(self._adjectives)
    #     noun = self.noun
    #     if adjectives:
    #         return f"{adjectives} {noun}"
    #     else:
    #         return f"{noun}"

    # def __str__(self):
    #     return self.clean_desc

    # @property
    # def key(self):
    #     return self._key

    # @property
    # def noun(self):
    #     return self._noun

    # @property
    # def adjectives(self):
    #     return self._adjectives
