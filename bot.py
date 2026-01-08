import os
import requests
import pyodbc
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL = "http://localhost:11434/api/generate"

def get_db_connection():
    conn = pyodbc.connect(
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={os.getenv('SQL_SERVER')};"
        f"DATABASE={os.getenv('SQL_DATABASE')};"
        f"UID={os.getenv('SQL_USERNAME')};"
        f"PWD={os.getenv('SQL_PASSWORD')};"
    )
    return conn

def fetch_assets():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM assets")
    rows = cursor.fetchall()
    columns = [column[0] for column in cursor.description]
    conn.close()
    return columns, rows

def chat_with_bot(user_query):
    asset_columns, assets = fetch_assets()
    context = f"You are an asset management assistant.\nASSETS TABLE:\nColumns: {asset_columns}\nData: {assets}\nAnswer based on this data."
    
    payload = {
        "model": "phi3",
        "prompt": f"{context}\n\nUser: {user_query}",
        "stream": False
    }
    
    response = requests.post(OLLAMA_URL, json=payload)
    result = response.json()
    return result['response']

def main():
    print("Asset Flow Chatbot (type 'exit' to quit)")
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() == 'exit':
            break
        print(f"\nBot: {chat_with_bot(user_input)}")

if __name__ == "__main__":
    main()
