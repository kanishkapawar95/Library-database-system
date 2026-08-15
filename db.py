"""
Database connection handler for the Library Management System.
Update the connection details below to match your local MySQL setup.
"""

import mysql.connector
from mysql.connector import Error


def get_connection():
    """Creates and returns a MySQL connection object."""
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",          # change this to your MySQL username
            password="Pawar@181",          # change this to your MySQL password
            database="library_db",
            port=3306
        )
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None
    