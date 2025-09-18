import os

# Check if config.py exists
config_path = 'd:/New attendance final/config.py'
config_exists = os.path.exists(config_path)
print(f'Config file exists: {config_exists}')

# Print environment variables
print('\nEnvironment variables:')
env_vars = ['MYSQL_HOST', 'MYSQL_PORT', 'MYSQL_USER', 'MYSQL_PASSWORD', 'MYSQL_DATABASE']
for var in env_vars:
    value = os.environ.get(var, 'Not set')
    if var == 'MYSQL_PASSWORD' and value != 'Not set':
        value = '******'
    print(f'{var}: {value}')

# If config file exists, try to read its contents
if config_exists:
    print('\nConfig file contents:')
    try:
        with open(config_path, 'r') as f:
            print(f.read())
    except Exception as e:
        print(f'Error reading config file: {str(e)}')