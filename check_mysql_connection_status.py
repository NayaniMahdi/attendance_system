import requests
import json

def check_db_status():
    try:
        response = requests.get('http://localhost:5000/db_status')
        if response.status_code == 200:
            data = response.json()
            print("Database Status:")
            print(json.dumps(data, indent=4))
            
            if data.get('using_mysql'):
                print("\nSUCCESS: The application is using MySQL!")
            else:
                print("\nWARNING: The application is still using SQLite.")
        else:
            print(f"Error: Received status code {response.status_code}")
    except Exception as e:
        print(f"Error connecting to the Flask application: {str(e)}")

if __name__ == "__main__":
    check_db_status()