import pymysql
import os

# Get MySQL connection details from environment variables or config
try:
    import config
    mysql_host = config.MYSQL_HOST
    mysql_port = int(config.MYSQL_PORT)
    mysql_user = config.MYSQL_USER
    mysql_password = config.MYSQL_PASSWORD
    mysql_database = config.MYSQL_DATABASE
except ImportError:
    # Default values if config.py doesn't exist
    mysql_host = os.environ.get('MYSQL_HOST', 'localhost')
    mysql_port = int(os.environ.get('MYSQL_PORT', '3306'))
    mysql_user = os.environ.get('MYSQL_USER', 'root')
    mysql_password = os.environ.get('MYSQL_PASSWORD', '')
    mysql_database = os.environ.get('MYSQL_DATABASE', 'attendance_system')

print(f"Connecting to MySQL: {mysql_host}:{mysql_port}, User: {mysql_user}, DB: {mysql_database}")

try:
    # Connect to the MySQL server
    connection = pymysql.connect(
        host=mysql_host,
        port=mysql_port,
        user=mysql_user,
        password=mysql_password,
        database=mysql_database,
        connect_timeout=10
    )
    
    print("Successfully connected to MySQL database!")
    
    # Create a cursor
    cursor = connection.cursor()
    
    # Check if tables exist
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    
    print(f"Tables in database {mysql_database}:")
    if tables:
        for table in tables:
            print(f"- {table[0]}")
            
            # Show table structure
            cursor.execute(f"DESCRIBE {table[0]}")
            columns = cursor.fetchall()
            print(f"  Columns in {table[0]}:")
            for column in columns:
                print(f"  - {column[0]}: {column[1]}")
    else:
        print("No tables found in the database.")
    
    # Close the connection
    connection.close()
    
    print("\nConnection closed.")
    
    # Provide instructions for creating tables
    print("\nIf no tables were found, you may need to create them using SQLAlchemy's create_all() method.")
    print("Make sure your application is properly configured to use MySQL and create tables on startup.")
    
except Exception as e:
    print(f"Error connecting to MySQL: {str(e)}")
    print("\nPossible solutions:")
    print("1. Check if the MySQL server is running and accessible")
    print("2. Verify the connection details (host, port, username, password, database)")
    print("3. Make sure the database exists on the server")
    print("4. Check if your IP is allowed to connect to the MySQL server")