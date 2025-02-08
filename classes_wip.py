from sql import insert_item, select_item
import uuid
from inflex import Noun


class MasterGPOSError(Exception):
    pass


class MasterGKError(Exception):
    pass


class Bcolors:
    HEAD = "\033[95m"
    OK = "\033[92m"
    FAIL = "\033[91m"
    BOLD = "\033[1m"
    END = "\033[0m"


class Master:
    """class that can be used as a parent for both items and locations"""

    def __init__(
        self,
        description: str = None,
    ):
        self.description = (
            description.lower()
        )  # ensures consistency by lowering case of description
        self.noun: str = Master.get_part_of_speech(self.description, speech_part="noun")
        self.adjectives: list[str] = Master.get_part_of_speech(
            self.description, speech_part="adjectives"
        )
        self.key: str = Master.get_key(self.adjectives, self.noun)
        self.plural = " ".join(self.adjectives) + " " + Noun(self.noun).plural().strip()
        self.singular = (
            " ".join(self.adjectives) + " " + Noun(self.noun).singular().strip()
        )
        self.pluralCaps = self.plural.capitalize()
        self.singularCaps = self.singular.capitalize()
        self.pluralTitle = self.plural.title()
        self.singularTitle = self.singular.title()
        self.guid = uuid.uuid4()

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
    def get_part_of_speech(cls, description, speech_part) -> dict:
        words = description.split(" ")
        words_length = len(words)
        excludes = ("a", "the", "my", "an")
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

    @property
    def exists(self):
        results = select_item(self.key)
        if results:
            return True
        else:
            return False

    def create_new(self):
        if not self.exists:
            insert_item(
                item_id=self.guid,
                item_key=self.key,
                noun=self.noun,
                adjectives=" ".join(self.adjectives),
                description=self.description,
            )
        else:
            print("Item already exists")


def main():
    item = Item("Red Big Chair")
    print(item.key)
    print(item.singular)
    print(item.plural)
    print(item.singularCaps)
    print(item.pluralCaps)
    print(item.singularTitle)
    print(item.pluralTitle)
    print(item.guid)
    print(item.exists)
    item.create_new()
    print(item.exists)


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
