
import os
import mysql.connector
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

def get_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )
        return connection

    except mysql.connector.Error as error:
        st.error(f"Database connection failed: {error}")
        return None

def fetch_data(query, params=None):
    connection = get_connection()

    if connection is None:
        return None

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params or ())
        result = cursor.fetchall()
        cursor.close()
        return result

    except mysql.connector.Error as error:
        st.error(f"Database query failed: {error}")
        return None

    finally:
        connection.close()

def execute_query(query, params=None):
    connection = get_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()
        cursor.execute(query, params or ())
        connection.commit()
        return True

    except mysql.connector.Error as error:
        st.error(f"Database operation failed: {error}")
        connection.rollback()
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()