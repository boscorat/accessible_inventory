# importing sqlite3 module
import sqlite3


def drop_table(table_name="item_sql"):
    connection = sqlite3.connect("inventory.db")
    connection.execute(f"DROP TABLE IF EXISTS {table_name}")
    connection.close()


def create_table_item(
    query="CREATE TABLE IF NOT EXISTS item_sql (item_id varchar(60), item_key VARCHAR(100) PRIMARY KEY NOT NULL, noun VARCHAR(50), adjectives VARCHAR(255),description VARCHAR(350))",
):
    connection = sqlite3.connect("inventory.db")
    connection.execute(query)
    connection.close()


def insert_item(
    item_id="abcdefg",
    item_key="Big_Chair_Red",
    noun="chair",
    adjectives="big red",
    description="big red chair",
):
    connection = sqlite3.connect("inventory.db")
    print(
        f"INSERT INTO item_sql (item_id, item_key, noun, adjectives, description) VALUES ('{item_id}', '{item_key}', '{noun}', '{adjectives}', '{description}')"
    )
    connection.execute(
        f"INSERT INTO item_sql (item_id, item_key, noun, adjectives, description) VALUES ('{item_id}', '{item_key}', '{noun}', '{adjectives}', '{description}')"
    )
    connection.commit()
    connection.close()


def select_item(item_key="Big_Chair_Red"):
    connection = sqlite3.connect("inventory.db")
    cursor_obj = connection.cursor()
    cursor_obj.execute(f"SELECT * FROM item_sql WHERE item_key = '{item_key}'")
    output = cursor_obj.fetchall()
    connection.commit()
    connection.close()
    return output
