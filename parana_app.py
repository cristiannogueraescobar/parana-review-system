import sqlite3

DATABASE = "parana.db"


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


if __name__ == "__main__":
    connection = get_connection()
    print("Database connection successful!")
    connection.close()
