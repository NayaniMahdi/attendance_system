import os
import sys
import time
from sqlalchemy import create_engine, inspect, text
from database import Base, Employee, Attendance

def setup_mysql_database():
    # Get MySQL connection details from environment variables or config
    try:
        import config
        mysql_host = config.MYSQL_HOST
        mysql_port = config.MYSQL_PORT
        mysql_user = config.MYSQL_USER
        mysql_password = config.MYSQL_PASSWORD
        mysql_database = config.MYSQL_DATABASE
        
        # Set environment variables
        os.environ['MYSQL_HOST'] = mysql_host
        os.environ['MYSQL_PORT'] = mysql_port
        os.environ['MYSQL_USER'] = mysql_user
        os.environ['MYSQL_PASSWORD'] = mysql_password
        os.environ['MYSQL_DATABASE'] = mysql_database
    except ImportError:
        print("Config file not found. Using environment variables if available.")
        mysql_host = os.environ.get('MYSQL_HOST', 'localhost')
        mysql_port = os.environ.get('MYSQL_PORT', '3306')
        mysql_user = os.environ.get('MYSQL_USER', 'root')
        mysql_password = os.environ.get('MYSQL_PASSWORD', '')
        mysql_database = os.environ.get('MYSQL_DATABASE', 'attendance_system')
    
    # Create MySQL connection string
    mysql_connection = f'mysql+pymysql://{mysql_user}:{mysql_password}@{mysql_host}:{mysql_port}/{mysql_database}'
    
    print(f"\nSetting up MySQL database at: {mysql_host}:{mysql_port}/{mysql_database}")
    print(f"Connection string: {mysql_connection}")
    
    # Try to connect to the database
    max_retries = 3
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            print(f"\nAttempt {retry_count + 1} to connect to MySQL...")
            engine = create_engine(mysql_connection, pool_recycle=3600)
            
            # Test the connection
            connection = engine.connect()
            print("Successfully connected to MySQL database!")
            
            # Create tables if they don't exist
            print("\nCreating tables if they don't exist...")
            Base.metadata.create_all(engine)
            print("Tables created or already exist.")
            
            # Check if the face_encoding column has the correct type
            inspector = inspect(engine)
            columns = inspector.get_columns('employees')
            face_encoding_column = next((col for col in columns if col['name'] == 'face_encoding'), None)
            
            if face_encoding_column:
                print(f"\nCurrent face_encoding column type: {face_encoding_column['type']}")
                
                # If the column type is not VARCHAR(5000), alter it
                if 'VARCHAR' not in str(face_encoding_column['type']).upper() or '5000' not in str(face_encoding_column['type']):
                    print("Modifying face_encoding column to VARCHAR(5000)...")
                    with engine.begin() as conn:
                        conn.execute(text("ALTER TABLE employees MODIFY COLUMN face_encoding VARCHAR(5000) NOT NULL"))
                    print("Column modified successfully!")
                else:
                    print("face_encoding column already has the correct type.")
            else:
                print("face_encoding column not found. This is unexpected.")
            
            # Close the connection
            connection.close()
            print("\nDatabase setup completed successfully!")
            return True
            
        except Exception as e:
            retry_count += 1
            print(f"Connection attempt {retry_count} failed: {str(e)}")
            
            if retry_count < max_retries:
                print(f"Retrying in 2 seconds...")
                time.sleep(2)
            else:
                print(f"\nAll connection attempts failed. Please check your MySQL configuration.")
                print("Possible issues:")
                print("1. MySQL server is not running or not accessible")
                print("2. Database credentials are incorrect")
                print("3. Database does not exist")
                print("4. Network connectivity issues")
                return False

if __name__ == "__main__":
    print("=== MySQL Database Setup Tool ===")
    result = setup_mysql_database()
    
    if result:
        print("\nYou can now run your application with MySQL support.")
        print("To verify the database connection, start the application and visit /db_status endpoint.")
    else:
        print("\nSetup failed. Please fix the issues and try again.")
        sys.exit(1)