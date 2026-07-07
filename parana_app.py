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


def get_current_basket(shopper_id):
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
    option_list = []

    print(f"\n{title}\n")

    for index, option in enumerate(all_options, start=1):
        print(f"{index}. {option[1]}")
        option_list.append(option[0])

    selected_option = 0

    while selected_option < 1 or selected_option > len(option_list):
        selected_option = int(
            input(
                f"\nEnter the number of the {option_type} you want to choose: ")
        )

    return option_list[selected_option - 1]


def display_menu():
    print("\n===== Paraná Shopping System =====")
    print("1. Display Order History")
    print("2. Add Item to Basket")
    print("3. View Basket")
    print("4. Update Basket Item")
    print("5. Remove Basket Item")
    print("6. Checkout")
    print("0. Exit")


def display_order_history(shopper_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            so.order_id,
            so.order_date,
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
        ORDER BY so.order_date DESC
    """, (shopper_id,))

    orders = cursor.fetchall()
    connection.close()

    if not orders:
        print("\nNo orders placed by this customer")
        return

    print("\n===== Order History =====")
    for order in orders:
        print(f"\nOrder ID: {order[0]}")
        print(f"Order Date: {order[1]}")
        print(f"Product: {order[2]}")
        print(f"Seller: {order[3]}")
        print(f"Price: £{order[4]:.2f}")
        print(f"Quantity: {order[5]}")
        print(f"Status: {order[6]}")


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


def get_quantity():
    quantity = 0

    while quantity <= 0:
        quantity = int(input("\nEnter quantity: "))

        if quantity <= 0:
            print("Quantity not selected")

    return quantity


def create_basket(shopper_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO shopper_baskets (shopper_id, basket_created_date_time)
        VALUES (?, CURRENT_TIMESTAMP)
    """, (shopper_id,))

    basket_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return basket_id


def add_item_to_basket(basket_id, product_id, seller_id, quantity):
    connection = get_connection()
    cursor = connection.cursor()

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
    connection.close()


def view_basket(basket_id):
    if basket_id is None:
        print("\nYour basket is empty")
        return

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            p.product_description,
            s.seller_name,
            bc.quantity,
            bc.price,
            bc.quantity * bc.price
        FROM basket_contents bc
        JOIN products p ON bc.product_id = p.product_id
        JOIN sellers s ON bc.seller_id = s.seller_id
        WHERE bc.basket_id = ?
    """, (basket_id,))

    items = cursor.fetchall()
    connection.close()

    if not items:
        print("\nYour basket is empty")
        return

    total = 0

    print("\n===== Your Basket =====")

    for index, item in enumerate(items, start=1):
        print(f"\nBasket Item No: {index}")
        print(f"Product: {item[0]}")
        print(f"Seller: {item[1]}")
        print(f"Quantity: {item[2]}")
        print(f"Price: £{item[3]:.2f}")
        print(f"Item Total: £{item[4]:.2f}")

        total += item[4]

    print(f"\nBasket Total: £{total:.2f}")


def update_basket_item(basket_id, product_id, seller_id, quantity):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE basket_contents
        SET quantity = ?
        WHERE basket_id = ?
        AND product_id = ?
        AND seller_id = ?
    """, (quantity, basket_id, product_id, seller_id))

    connection.commit()
    connection.close()


if __name__ == "__main__":

    shopper_id = input("Enter shopper ID: ")

    shopper = validate_shopper(shopper_id)

    if shopper:
        print(f"\nWelcome {shopper[0]}!")
        current_basket = get_current_basket(shopper_id)
        display_menu()

        choice = input("\nEnter menu option: ")

        if choice == "1":
            display_order_history(shopper_id)

        elif choice == "2":
            categories = get_categories()

            selected_category = display_options(
                categories,
                "Available Categories",
                "category"
            )

            products = get_products(selected_category)

            selected_product = display_options(
                products,
                "Available Products",
                "product"
            )

            sellers = get_sellers(selected_product)

            selected_seller = display_options(
                sellers,
                "Available Sellers",
                "seller"
            )
            quantity = get_quantity()
            if current_basket is None:
                current_basket = create_basket(shopper_id)

            print(f"\nCurrent basket: {current_basket}")
            add_item_to_basket(
                current_basket,
                selected_product,
                selected_seller,
                quantity
            )

            print("\nItem added to your basket")

            print(f"\nQuantity selected: {quantity}")

            print(f"\nSelected seller ID: {selected_seller}")

        elif choice == "3":
            view_basket(current_basket)

        elif choice == "0":
            print("\nGoodbye!")

        else:
            print("\nOption not implemented yet.")

    else:
        print("\nShopper not found.")
