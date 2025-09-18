import os

print('Environment variables in current process:')
env_vars = ['MYSQL_HOST', 'MYSQL_PORT', 'MYSQL_USER', 'MYSQL_PASSWORD', 'MYSQL_DATABASE']
for var in env_vars:
    value = os.environ.get(var, 'Not set')
    if var == 'MYSQL_PASSWORD' and value != 'Not set':
        value = '******'
    print(f'{var}: {value}')