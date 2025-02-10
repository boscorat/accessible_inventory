# importing sqlite3 module
import sqlite3


def drop_table(table_name):
    connection = sqlite3.connect("inventory.db")
    connection.execute(f"DROP TABLE IF EXISTS {table_name}")
    connection.close()


def create_table_item(
    query="CREATE TABLE IF NOT EXISTS item_sql (item_id varchar(60) NOT NULL, item_key VARCHAR(100) PRIMARY KEY NOT NULL, noun VARCHAR(50) NOT NULL, adjectives VARCHAR(255), description_singular VARCHAR(350) NOT NULL, description_plural VARCHAR(350) NOT NULL, UNIQUE (item_id))",
):
    connection = sqlite3.connect("inventory.db")
    connection.execute(query)
    connection.close()


def create_table_location(
    query="CREATE TABLE IF NOT EXISTS location_sql (location_id varchar(60) NOT NULL, location_key VARCHAR(100) PRIMARY KEY NOT NULL, noun VARCHAR(50) NOT NULL, adjectives VARCHAR(255), description VARCHAR(350) NOT NULL, UNIQUE (location_id))",
):
    connection = sqlite3.connect("inventory.db")
    connection.execute(query)
    connection.close()


def create_table_inventory(
    query="CREATE TABLE IF NOT EXISTS inventory_sql (inventory_id varchar(60) NOT NULL, location_id varchar(60) NOT NULL REFERENCES location_sql(location_id) ON DELETE CASCADE, item_id VARCHAR(60) NOT NULL REFERENCES item_sql(item_id) ON DELETE CASCADE, quantity INTEGER NOT NULL DEFAULT(0), PRIMARY KEY (location_id, item_id), UNIQUE (inventory_id))",
):
    connection = sqlite3.connect("inventory.db")
    connection.execute(query)
    connection.close()


def insert_item(
    item_id=None,
    item_key=None,
    noun=None,
    adjectives=None,
    description_singular=None,
    description_plural=None,
):
    connection = sqlite3.connect("inventory.db")
    connection.execute(
        f"INSERT INTO item_sql (item_id, item_key, noun, adjectives, description_singular, description_plural) VALUES ('{item_id}', '{item_key}', '{noun}', '{adjectives}', '{description_singular}', '{description_plural}')"
    )
    connection.commit()
    connection.close()


def insert_location(
    location_id=None,
    location_key=None,
    noun=None,
    adjectives=None,
    description=None,
):
    connection = sqlite3.connect("inventory.db")
    connection.execute(
        f"INSERT INTO location_sql (location_id, location_key, noun, adjectives, description) VALUES ('{location_id}', '{location_key}', '{noun}', '{adjectives}', '{description}')"
    )
    connection.commit()
    connection.close()


def insert_inventory(
    inventory_id=None,
    location_id=None,
    item_id=None,
    quantity=1,
):
    connection = sqlite3.connect("inventory.db")
    connection.execute(
        f"INSERT INTO inventory_sql (inventory_id, location_id, item_id, quantity) VALUES ('{inventory_id}', '{location_id}', '{item_id}', {quantity})"
    )
    connection.commit()
    connection.close()


def update_item(item_key, adjectives, description_singular, description_plural):
    sql = f"UPDATE item_sql SET adjectives = '{adjectives}', description_singular = '{description_singular}', description_plural = '{description_plural}' WHERE item_key = '{item_key}'"
    connection = sqlite3.connect("inventory.db")
    connection.execute(sql)
    connection.commit()
    connection.close()


def update_location(location_key, adjectives, description):
    sql = f"UPDATE location_sql SET adjectives = '{adjectives}', description = '{description}', WHERE location_key = '{location_key}'"
    connection = sqlite3.connect("inventory.db")
    connection.execute(sql)
    connection.commit()
    connection.close()


def update_inventory(location_id, item_id, quantity):
    sql = f"UPDATE inventory_sql SET quantity = {quantity} WHERE location_id = '{location_id}' AND item_id = '{item_id}'"
    connection = sqlite3.connect("inventory.db")
    connection.execute(sql)
    connection.commit()
    connection.close()


def delete_item(item_key):
    sql = f"DELETE FROM item_sql WHERE item_key = '{item_key}'"
    connection = sqlite3.connect("inventory.db")
    connection.execute(
        "PRAGMA foreign_keys=ON"
    )  # enable foreign key constraints so that the delete operation cascades to the inventory table
    connection.execute(sql)
    connection.commit()
    connection.close()


def delete_location(location_key):
    sql = f"DELETE FROM location_sql WHERE location_key = '{location_key}'"
    connection = sqlite3.connect("inventory.db")
    connection.execute(
        "PRAGMA foreign_keys=ON"
    )  # enable foreign key constraints so that the delete operation cascades to the inventory table
    connection.execute(sql)
    connection.commit()
    connection.close()


def delete_inventory(inventory_id):
    sql = f"DELETE FROM inventory_sql WHERE inventory_id = '{inventory_id}'"
    connection = sqlite3.connect("inventory.db")
    connection.execute(sql)
    connection.commit()
    connection.close()


def select_item(item_key=None, fields="*"):
    if not item_key:
        sql = f"SELECT {fields} FROM item_sql"
    else:
        sql = f"SELECT {fields} FROM item_sql WHERE item_key = '{item_key}'"
    connection = sqlite3.connect("inventory.db")
    cursor_obj = connection.cursor()
    cursor_obj.execute(sql)
    if not item_key:
        output = cursor_obj.fetchall()
    else:
        output = cursor_obj.fetchone()
    connection.commit()
    connection.close()
    return output


def select_location(location_key=None, fields="*"):
    if not location_key:
        sql = f"SELECT {fields} FROM location_sql"
    else:
        sql = f"SELECT {fields} FROM location_sql WHERE location_key = '{location_key}'"
    connection = sqlite3.connect("inventory.db")
    cursor_obj = connection.cursor()
    cursor_obj.execute(sql)
    if not location_key:
        output = cursor_obj.fetchall()
    else:
        output = cursor_obj.fetchone()
    connection.commit()
    connection.close()
    return output


def select_inventory(inventory_id=None, location_id=None, item_id=None, fields="*"):
    if (
        not inventory_id and not location_id and not item_id
    ):  # select all if no filters set
        sql = f"SELECT {fields} FROM inventory_sql"
    elif inventory_id:  # select by inventory_id as this is unique
        sql = (
            f"SELECT {fields} FROM inventory_sql WHERE inventory_id = '{inventory_id}'"
        )
    elif location_id and item_id:
        sql = f"SELECT {fields} FROM inventory_sql WHERE location_id = '{location_id}' AND item_id = '{item_id}'"
    elif location_id:
        sql = f"SELECT {fields} FROM inventory_sql WHERE location_id = '{location_id}'"
    elif item_id:
        sql = f"SELECT {fields} FROM inventory_sql WHERE item_id = '{item_id}'"
    connection = sqlite3.connect("inventory.db")
    cursor_obj = connection.cursor()
    cursor_obj.execute(sql)
    if inventory_id or (location_id and item_id):
        output = cursor_obj.fetchone()
    else:
        output = cursor_obj.fetchall()
    connection.commit()
    connection.close()
    return output


# drop_table("inventory_sql")
# drop_table("item_sql")
# drop_table("location_sql")

# create_table_item()
# create_table_location()
# create_table_inventory()

# insert_item()
# insert_location()
# insert_inventory()

# print(select_item(item_key="big_chair_red"))
# print(select_location(location_key="dining_room"))
# print(select_inventory())

# delete_item("big_chair_red")
# delete_location("dining_room")
# print(select_item())
# print(select_location())
# print(select_inventory())

# drop_table("location_sql")
# create_table_location()
# insert_location()
# print(select_location(location_key="dining_room"))
