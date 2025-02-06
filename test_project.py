import pytest
from project import get_command, get_key, get_part_of_speech

def test_get_key():
    assert get_key("test") == "test"
    assert get_key("test again") == "again_test"
    assert get_key(["another","test","list"]) == "another_list_test"
    assert get_key(["another","test","list"],"with","STRING") == "another_list_string_test_with"

def test_get_key_error():
    with pytest.raises(ValueError):
        get_key()
    with pytest.raises(ValueError):
        get_key("")

def test_get_command():
    assert get_command("add 2 red chairs to lounge") == "add"
    assert get_command("ADD 2 red chairs to lounge") == "add"
    assert get_command("show lounge") == "show"
    assert get_command(" remove 1 red chair from lounge") == "remove"

def test_get_command_none():
    assert get_command("test me") == None
    assert get_command("try adding 2 red chairs to lounge") == None
    assert get_command("showing lounge") == None

def test_split_get_part_of_speech():
    assert get_part_of_speech("big red chair") == {"noun": "chair", "adjectives": ["big", "red"]}
    assert get_part_of_speech("chair") == {"noun": "chair", "adjectives": []}
    assert get_part_of_speech("big red angry amazing chair") == {"noun": "chair", "adjectives": ["big", "red", "angry", "amazing"]}
    assert get_part_of_speech(" big red chair") == {"noun": "chair", "adjectives": ["big", "red"]}
    assert get_part_of_speech("big red chairs") == {"noun": "chair", "adjectives": ["big", "red"]}

def test_split_get_part_of_speech_error():
    with pytest.raises(ValueError):
        get_part_of_speech("")
    with pytest.raises(TypeError):
        get_part_of_speech()
