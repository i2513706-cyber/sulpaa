import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="mysql-katherine.alwaysdata.net",
        user="katherine",
        password="somos.2025",
        database="katherine_uno"
    )