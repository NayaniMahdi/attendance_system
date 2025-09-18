import pymysql

# MySQL connection details from config.py
host = '193.203.184.84'
port = 3306
user = 'u647877746_abbas123'
password = '2511904Av*'
database = 'u647877746_attendance'

print('Attempting to connect to MySQL...')

try:
    # Attempt to connect to MySQL
    conn = pymysql.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=database
    )
    
    print('Connected successfully!')
    
    # Test query to verify connection
    with conn.cursor() as cursor:
        cursor.execute('SHOW TABLES')
        tables = cursor.fetchall()
        print('\nTables in database:')
        for table in tables:
            print(f'- {table[0]}')
    
    # Close connection
    conn.close()
    print('\nConnection closed.')
    
except Exception as e:
    print(f'\nError connecting to MySQL: {str(e)}')