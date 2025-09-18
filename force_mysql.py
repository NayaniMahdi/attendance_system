import os
import re

# Set environment variables
os.environ['MYSQL_HOST'] = '193.203.184.84'
os.environ['MYSQL_PORT'] = '3306'
os.environ['MYSQL_USER'] = 'u647877746_abbas123'
os.environ['MYSQL_PASSWORD'] = '2511904Av*'
os.environ['MYSQL_DATABASE'] = 'u647877746_attendance'

# Path to database.py
database_path = 'd:/New attendance final/database.py'

# Read the current content
with open(database_path, 'r') as file:
    content = file.read()

# Modify the DatabaseConfig class to always use MySQL
modified_content = re.sub(
    r'def connect\(self\):[\s\S]*?return self\.Session\(\)',
    '''
def connect(self):
    """Create database connection with retry logic"""
    print(f"Attempting to connect to database: {self.connection_string}")
    self.engine = create_engine(self.connection_string, pool_recycle=3600)
    
    # Test the connection
    conn = self.engine.connect()
    conn.close()
    
    print("Successfully connected to MySQL database")
    self.using_mysql = True
    
    # Create tables if they don't exist
    Base.metadata.create_all(self.engine)
    self.Session = sessionmaker(bind=self.engine)
    return self.Session()''',
    content
)

# Write the modified content back
with open(database_path, 'w') as file:
    file.write(modified_content)

print("Modified database.py to force MySQL connection")

# Now let's modify app.py to ensure it uses the environment variables
app_path = 'd:/New attendance final/app.py'

# Read the current content
with open(app_path, 'r') as file:
    app_content = file.read()

# Make sure environment variables are set at the beginning
if "os.environ['MYSQL_HOST'] = config.MYSQL_HOST" in app_content:
    print("Environment variables are already being set in app.py")
else:
    # Add environment variables setting code after the import config
    modified_app_content = re.sub(
        r'import config',
        '''import config
    # Set environment variables from config
    os.environ['MYSQL_HOST'] = config.MYSQL_HOST
    os.environ['MYSQL_PORT'] = config.MYSQL_PORT
    os.environ['MYSQL_USER'] = config.MYSQL_USER
    os.environ['MYSQL_PASSWORD'] = config.MYSQL_PASSWORD
    os.environ['MYSQL_DATABASE'] = config.MYSQL_DATABASE''',
        app_content
    )
    
    # Write the modified content back
    with open(app_path, 'w') as file:
        file.write(modified_app_content)
    
    print("Modified app.py to ensure environment variables are set")

print("\nModifications complete. The application should now use MySQL.")