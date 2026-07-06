import sqlite3

DATABASE = "parana.db"


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def validate_shopper(shopper_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT shopper_first_name FROM shoppers WHERE shopper_id = ?",
        (shopper_id,)
    )

    shopper = cursor.fetchone()

    connection.close()

    return shopper


def display_menu():
    print("\n===== Paraná Shopping System =====")
    print("1. Display Order History")
    print("2. Add Item to Basket")
    print("3. View Basket")
    print("4. Update Basket Item")
    print("5. Remove Basket Item")
    print("6. Checkout")
    print("0. Exit")


if __name__ == "__main__":

    shopper_id = input("Enter shopper ID: ")

    shopper = validate_shopper(shopper_id)

    if shopper:
        print(f"\nWelcome {shopper[0]}!")
        display_menu()
else:
    print("\nShopper not found.")
