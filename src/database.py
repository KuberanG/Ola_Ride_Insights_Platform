import psycopg2
import streamlit as st
import os
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError

load_dotenv()

def connect_supabase_db():

    try:
        db_url = st.secrets["SUPABASE_URL"]

    except StreamlitSecretNotFoundError:
        db_url = os.getenv("SUPABASE_URL")

    connection = psycopg2.connect(db_url)

    return connection

# BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# load_dotenv(os.path.join(BASE_DIR, ".env"))

# def connect_supabase_db():
#     try:
#         db = st.secrets["database"]

#         connection = psycopg2.connect(
#             host=db["host"],
#             dbname=db["database"],
#             user=db["user"],
#             password=db["password"],
#             port=db["port"],
#             sslmode="require"
#         )

#     except StreamlitSecretNotFoundError:
#         connection = psycopg2.connect(
#             host=os.getenv("SUPABASE_HOST"),
#             dbname=os.getenv("SUPABASE_DATABASE"),
#             user=os.getenv("SUPABASE_USER"),
#             password=os.getenv("SUPABASE_PASSWORD"),
#             port=os.getenv("SUPABASE_PORT"),
#             sslmode="require"
#         )

#     return connection
