"""Open a connection to the PostgreSQL database."""
import os

import psycopg
from dotenv import load_dotenv

load_dotenv()  # reads the password from the .env file


def connect():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname="energy",
        user="energy",
        password=os.environ["POSTGRES_PASSWORD"],
    )
