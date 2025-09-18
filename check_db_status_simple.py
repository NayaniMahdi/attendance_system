import urllib.request
import json

try:
    # Make the request to the database status endpoint
    response = urllib.request.urlopen('http://localhost:5000/db_status')
    
    # Read and parse the JSON response
    data = json.loads(response.read())
    
    # Print the formatted JSON response
    print(json.dumps(data, indent=2))
    
except Exception as e:
    print(f"Error: {str(e)}")