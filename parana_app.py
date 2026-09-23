"""
QHO442 - Introduction to Databases - AE2
Parana online electronics shopping system.

A text based application that lets a shopper view their order history,
build a basket and check out. All basket data is held in the
shopper_baskets and basket_contents tables rather than in memory, so a
basket created earlier the same day can be resumed.

Run with: python parana_app.py
"""

import sqlite3

DATABASE = "parana.db"


def get_connection():
    # Opens a connection with foreign key enforcement switched on,
    # since SQLite disables it by default
    connection = sqlite3.connect(DATABASE)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def validate_shopper(shopper_id):
    # Returns the shopper's first name, or None if the id does not exist
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT shopper_first_name
            FROM shoppers
            WHERE shopper_id = ?
        """, (shopper_id,))

        return cursor.fetchone()

    finally:
        connection.close()


def get_current_basket(shopper_id):
    # Returns the most recent basket created today for this shopper, or None
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT basket_id
        FROM shopper_baskets
        WHERE shopper_id = ?
        AND DATE(basket_created_date_time) = DATE('now')
        ORDER BY basket_created_date_time DESC
        LIMIT 1
    """, (shopper_id,))

    basket = cursor.fetchone()
    connection.close()

    if basket:
        return basket[0]

    return None


def display_options(all_options, title, option_type):
    # Displays a numbered list and returns the id of the option chosen.
    # Based on the function supplied in the assessment brief.
    option_list = []

    print(f"\n{title}\n")

    for index, option in enumerate(all_options, start=1):
        print(f"{index}. {option[1]}")
        option_list.append(option[0])

    selected_option = 0

    while selected_option < 1 or selected_option > len(option_list):
        try:
            selected_option = int(
                input(
                    f"\nEnter the number against the {option_type} you want to choose: ")
            )
        except ValueError:
            print("Please enter a valid number.")
            selected_option = 0

    return option_list[selected_option - 1]


def display_menu():
    # Main menu, laid out as shown in the assessment brief
    print("\nPARANÁ - SHOPPER MAIN MENU")
    print("-" * 70)
    print("    [1] Display your order history")
    print("    [2] Add an item to your basket")
    print("    [3] View your basket")
    print("    [4] Change the quantity of an item in your basket")
    print("    [5] Remove an item from your basket")
    print("    [6] Checkout")
    print("    [7] Exit")


def display_order_history(shopper_id):
    # Displays every order placed by the shopper, most recent first
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                so.order_id,
                DATE(so.order_date),
                p.product_description,
                s.seller_name,
                op.price,
                op.quantity,
                op.ordered_product_status
            FROM shopper_orders so
            JOIN ordered_products op ON so.order_id = op.order_id
            JOIN products p ON op.product_id = p.product_id
            JOIN sellers s ON op.seller_id = s.seller_id
            WHERE so.shopper_id = ?
            ORDER BY so.order_date DESC, so.order_id DESC
        """, (shopper_id,))

        rows = cursor.fetchall()

    except sqlite3.Error as error:
        print(f"\nThe order history could not be loaded: {error}")
        return

    finally:
        connection.close()

    if not rows:
        print("\nNo orders placed by this customer")
        return

    # The description column adapts to the longest product ordered
    desc_width = max(len("Product Description"),
                     max(len(row[2]) for row in rows))

    columns = f"{{:<10}} {{:<12}} {{:<{desc_width}}} {{:<17}} {{:>10}} {{:>5}} {{:<10}}"

    print("\nOrder History")
    print("-------------")
    print(columns.format("Order ID", "Order Date", "Product Description",
                         "Seller", "Price", "Qty", "Status"))
    print(columns.format("-" * 10, "-" * 12, "-" * desc_width,
                         "-" * 17, "-" * 10, "-" * 5, "-" * 10))

    previous_order = None

    for row in rows:
        # Order ID and date are only shown on the first line of each order
        if row[0] != previous_order:
            if previous_order is not None:
                print()
            order_id, order_date = row[0], row[1]
            previous_order = row[0]
        else:
            order_id, order_date = "", ""

        print(columns.format(order_id, order_date, row[2], row[3],
                             money(row[4]), row[5], row[6]))


def get_categories():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT category_id, category_description
        FROM categories
        ORDER BY category_description
    """)

    categories = cursor.fetchall()
    connection.close()
    return categories


def get_products(category_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT product_id, product_description
        FROM products
        WHERE category_id = ?
        AND product_status = 'Available'
        ORDER BY product_description
    """, (category_id,))

    products = cursor.fetchall()
    connection.close()
    return products


def get_sellers(product_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            ps.seller_id,
            s.seller_name || ' (£' || printf('%.2f', ps.price) || ')'
        FROM product_sellers ps
        JOIN sellers s ON ps.seller_id = s.seller_id
        WHERE ps.product_id = ?
        ORDER BY s.seller_name
    """, (product_id,))

    sellers = cursor.fetchall()
    connection.close()
    return sellers


def get_quantity(prompt):
    # Keep asking until a whole number greater than 0 is entered
    while True:
        try:
            quantity = int(input(prompt))

            if quantity > 0:
                return quantity

        except ValueError:
            pass

        print("The quantity must be greater than 0. Please enter a positive whole number.")


def select_basket_item(items, action):
    # If there is only one item in the basket, it is selected automatically
    if len(items) == 1:
        return items[0]

    # Otherwise keep asking until a valid basket item no. is entered
    while True:
        try:
            item_number = int(input(
                f"\nEnter the basket item no. of the item you want to {action}: "))
        except ValueError:
            print("The basket item no. you have entered is invalid")
            continue

        if 1 <= item_number <= len(items):
            return items[item_number - 1]

        print("The basket item no. you have entered is invalid")


def get_yes_no(prompt):
    # Keep asking until the user enters Y or N (upper or lower case)
    while True:
        answer = input(prompt).strip().upper()

        if answer in ("Y", "N"):
            return answer

        print("Please enter Y or N.")


def create_basket(shopper_id):
    # Creates a new empty basket and returns its basket_id, or None on failure.
    # As required by the brief, the next basket_id is read from sqlite_sequence.
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT seq
            FROM sqlite_sequence
            WHERE name = 'shopper_baskets'
        """)

        row = cursor.fetchone()
        basket_id = row[0] + 1 if row else 1

        cursor.execute("""
            INSERT INTO shopper_baskets (basket_id, shopper_id, basket_created_date_time)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        """, (basket_id, shopper_id))

        connection.commit()
        return basket_id

    except sqlite3.Error as error:
        connection.rollback()
        print(f"\nA new basket could not be created: {error}")
        return None

    finally:
        connection.close()


def add_item_to_basket(basket_id, product_id, seller_id, quantity):
    # Returns True if the item was added, False otherwise
    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Get the price of the product from the selected seller
        cursor.execute("""
            SELECT price
            FROM product_sellers
            WHERE product_id = ?
            AND seller_id = ?
        """, (product_id, seller_id))

        price = cursor.fetchone()[0]

        cursor.execute("""
            INSERT INTO basket_contents
            (basket_id, product_id, seller_id, quantity, price)
            VALUES (?, ?, ?, ?, ?)
        """, (basket_id, product_id, seller_id, quantity, price))

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        # basket_contents has a primary key of (basket_id, product_id),
        # so the same product cannot be added to the same basket twice
        connection.rollback()
        print("\nThis product is already in your basket. "
              "Use option 4 to change its quantity.")
        return False

    except sqlite3.Error as error:
        connection.rollback()
        print(f"\nThe item could not be added to your basket: {error}")
        return False

    finally:
        connection.close()


def get_basket_items(basket_id):
    # Returns the rows of the current basket, in the order they were added
    if basket_id is None:
        return []

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            bc.product_id,
            bc.seller_id,
            p.product_description,
            s.seller_name,
            bc.quantity,
            bc.price,
            bc.quantity * bc.price
        FROM basket_contents bc
        JOIN products p ON bc.product_id = p.product_id
        JOIN sellers s ON bc.seller_id = s.seller_id
        WHERE bc.basket_id = ?
        ORDER BY bc.rowid
    """, (basket_id,))

    items = cursor.fetchall()
    connection.close()

    return items


def money(value):
    # Formats a number as a price, e.g. 232.76 -> '£ 232.76'
    return f"£ {value:.2f}"


def view_basket(basket_id):
    # Displays the basket as a table, or 'Your basket is empty'
    items = get_basket_items(basket_id)

    if not items:
        print("\nYour basket is empty")
        return

    # The description column adapts to the longest product in the basket
    desc_width = max(len("Product Description"),
                     max(len(item[2]) for item in items))

    # One format string shared by every row keeps the columns aligned
    columns = f"{{:<12}} {{:<{desc_width}}} {{:<17}} {{:>5}} {{:>10}} {{:>10}}"
    separator = columns.format("-" * 12, "-" * desc_width, "-" * 17,
                               "-" * 5, "-" * 10, "-" * 10)

    print("\nBasket Contents")
    print("---------------")
    print(columns.format("Basket Item", "Product Description", "Seller Name",
                         "Qty", "Price", "Total"))
    print(separator)

    basket_total = 0

    for index, item in enumerate(items, start=1):
        print(columns.format(index, item[2], item[3], item[4],
                             money(item[5]), money(item[6])))
        basket_total += item[6]

    print(separator)
    print(columns.format("", "", "Basket Total", "", "", money(basket_total)))


def update_basket_item(basket_id, product_id, seller_id, quantity):
    # Changes the quantity of one item in the current basket
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE basket_contents
            SET quantity = ?
            WHERE basket_id = ?
            AND product_id = ?
            AND seller_id = ?
        """, (quantity, basket_id, product_id, seller_id))

        connection.commit()

    except sqlite3.Error as error:
        connection.rollback()
        print(f"\nThe quantity could not be updated: {error}")

    finally:
        connection.close()


def remove_basket_item(basket_id, product_id, seller_id):
    # Deletes one item from the current basket
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            DELETE FROM basket_contents
            WHERE basket_id = ?
            AND product_id = ?
            AND seller_id = ?
        """, (basket_id, product_id, seller_id))

        connection.commit()

    except sqlite3.Error as error:
        connection.rollback()
        print(f"\nThe item could not be removed: {error}")

    finally:
        connection.close()


def checkout_basket(basket_id, shopper_id):
    # Returns True only if the order was placed, so the caller knows
    # whether the current basket still exists
    items = get_basket_items(basket_id)

    if not items:
        print("\nYour basket is empty, there is nothing to checkout")
        return False

    view_basket(basket_id)

    if get_yes_no("\nDo you wish to proceed with the checkout (Y/N)? ") == "N":
        return False

    connection = get_connection()
    cursor = connection.cursor()

    # All the changes below form a single transaction:
    # they are either all committed or all rolled back
    try:
        cursor.execute("""
            INSERT INTO shopper_orders (shopper_id, order_date, order_status)
            VALUES (?, CURRENT_TIMESTAMP, 'Placed')
        """, (shopper_id,))

        order_id = cursor.lastrowid

        # One ordered_products row for each item in the basket
        for item in items:
            cursor.execute("""
                INSERT INTO ordered_products
                (order_id, product_id, seller_id,
                 quantity, price, ordered_product_status)
                VALUES (?, ?, ?, ?, ?, 'Placed')
            """, (order_id, item[0], item[1], item[4], item[5]))

        # The basket is no longer needed once the order has been placed
        cursor.execute(
            "DELETE FROM basket_contents WHERE basket_id = ?", (basket_id,))
        cursor.execute(
            "DELETE FROM shopper_baskets WHERE basket_id = ?", (basket_id,))

        connection.commit()
        print("\nCheckout complete, your order has been placed.")
        return True

    except sqlite3.Error as error:
        connection.rollback()
        print(f"\nCheckout failed, no changes have been saved: {error}")
        return False

    finally:
        connection.close()


if __name__ == "__main__":
    try:
        shopper_id = input("Enter shopper ID: ").strip()

        # The shopper id must be a whole number
        if not shopper_id.isdigit():
            print("\nThe shopper id must be a number.")
            raise SystemExit

        shopper = validate_shopper(int(shopper_id))

        if shopper:
            print(f"\nWelcome {shopper[0]}")
            current_basket = get_current_basket(shopper_id)

            exit_program = False

            while not exit_program:
                display_menu()
                choice = input(
                    "\nEnter the number against the menu option you want to choose: ")

                if choice == "1":
                    display_order_history(shopper_id)

                elif choice == "2":
                    categories = get_categories()

                    selected_category = display_options(
                        categories,
                        "Product Categories",
                        "product category"
                    )

                    products = get_products(selected_category)

                    selected_product = display_options(
                        products,
                        "Products",
                        "product"
                    )

                    sellers = get_sellers(selected_product)

                    selected_seller = display_options(
                        sellers,
                        "Sellers who sell this product",
                        "seller"
                    )

                    quantity = get_quantity(
                        "\nEnter the quantity of the selected product you want to buy: ")

                    # Create a basket only if the shopper has none from today
                    if current_basket is None:
                        current_basket = create_basket(shopper_id)

                    if current_basket is not None and add_item_to_basket(
                        current_basket,
                        selected_product,
                        selected_seller,
                        quantity
                    ):
                        print("\nItem added to your basket")

                elif choice == "3":
                    view_basket(current_basket)

                elif choice == "4":
                    items = get_basket_items(current_basket)

                    if not items:
                        print("\nYour basket is empty")

                    else:
                        view_basket(current_basket)

                        # Ask which item to change (skipped if there is only one)
                        selected_item = select_basket_item(items, "change")

                        new_quantity = get_quantity(
                            "\nEnter the new quantity of the selected product you want to buy: ")

                        update_basket_item(
                            current_basket,
                            selected_item[0],
                            selected_item[1],
                            new_quantity
                        )

                        view_basket(current_basket)

                elif choice == "5":
                    items = get_basket_items(current_basket)

                    if not items:
                        print("\nYour basket is empty")

                    else:
                        view_basket(current_basket)

                        # Ask which item to remove (skipped if there is only one)
                        selected_item = select_basket_item(items, "remove")

                        # The confirmation message depends on whether this is the last item
                        if len(items) == 1:
                            prompt = ("\nDo you definitely want to delete this product "
                                      "and empty your basket (Y/N)? ")
                        else:
                            prompt = ("\nDo you definitely want to delete this product "
                                      "from your basket (Y/N)? ")

                        if get_yes_no(prompt) == "Y":
                            remove_basket_item(
                                current_basket,
                                selected_item[0],
                                selected_item[1]
                            )

                            # Shows the updated basket, or 'Your basket is empty'
                            view_basket(current_basket)

                elif choice == "6":
                    # Only forget the basket if the order was actually placed
                    if checkout_basket(current_basket, shopper_id):
                        current_basket = None

                elif choice == "7":
                    print("\nGoodbye!")
                    exit_program = True

                else:
                    print(
                        "\nThe option you have entered is invalid, please choose 1 to 7.")

        else:
            print("\nShopper not found.")

    except sqlite3.Error as error:
        print(f"\nThe program could not access the database: {error}")

    except KeyboardInterrupt:
        print("\n\nProgram interrupted by the user.")
