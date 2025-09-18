import urllib.request
import json

try:
    # Make the request to the database status endpoint
    response = urllib.request.urlopen('http://localhost:5000/db_status')
    
    # Read and parse the JSON response
    data = json.loads(response.read())
    
    # Print the formatted JSON response
    print("Database Status:")
    print(json.dumps(data, indent=2))
    
    # Check if using MySQL
    if data.get('using_mysql', False):
        print("\nSuccess! The application is using MySQL.")
    else:
        print("\nWarning: The application is using SQLite, not MySQL.")
        print("Check the environment variables and connection settings.")
        
    # Print environment variables
    print("\nEnvironment Variables:")
    env_vars = data.get('environment_variables', {})
    for key, value in env_vars.items():
        print(f"  {key}: {value}")
        
except Exception as e:
    print(f"Error: {str(e)}")