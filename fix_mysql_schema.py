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
    
    # Check the current face_encoding column type
    cursor.execute("DESCRIBE employees face_encoding")
    column_info = cursor.fetchone()
    print(f"Current face_encoding column type: {column_info[1]}")
    
    # Modify the face_encoding column to VARCHAR(5000)
    try:
        print("\nModifying face_encoding column to VARCHAR(5000)...")
        cursor.execute("ALTER TABLE employees MODIFY COLUMN face_encoding VARCHAR(5000) NOT NULL")
        connection.commit()
        print("Column modified successfully!")
        
        # Verify the change
        cursor.execute("DESCRIBE employees face_encoding")
        new_column_info = cursor.fetchone()
        print(f"New face_encoding column type: {new_column_info[1]}")
    except Exception as e:
        print(f"Error modifying column: {str(e)}")
    
    # Close the connection
    connection.close()
    print("\nConnection closed.")
    
except Exception as e:
    print(f"Error connecting to MySQL: {str(e)}")