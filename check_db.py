import requests

try:
    response = requests.get('http://localhost:5000/db_status')
    print("Status Code:", response.status_code)
    print("Response Content:")
    print(response.text)
    print("\nJSON Response:")
    print(response.json())
except Exception as e:
    print(f"Error: {str(e)}")