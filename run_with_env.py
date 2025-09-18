import os
import subprocess
import sys

# Set environment variables from config.py
os.environ['MYSQL_HOST'] = '193.203.184.84'
os.environ['MYSQL_PORT'] = '3306'
os.environ['MYSQL_USER'] = 'u647877746_abbas123'
os.environ['MYSQL_PASSWORD'] = '2511904Av*'
os.environ['MYSQL_DATABASE'] = 'u647877746_attendance'

print('Environment variables set:')
for var in ['MYSQL_HOST', 'MYSQL_PORT', 'MYSQL_USER', 'MYSQL_DATABASE']:
    print(f'{var}: {os.environ.get(var)}')
print('MYSQL_PASSWORD: ******')

# Run the Flask application
print('\nStarting Flask application...')

try:
    # Get the Python executable path
    python_exe = sys.executable
    
    # Run app.py with the environment variables
    app_path = os.path.join(os.getcwd(), 'app.py')
    
    # Create a new process that will inherit the environment variables
    process = subprocess.Popen([python_exe, app_path])
    
    print(f'Flask application started with PID: {process.pid}')
    print('Press Ctrl+C to stop the application')
    
    # Keep the script running to maintain the environment variables
    process.wait()
    
except KeyboardInterrupt:
    print('\nStopping Flask application...')
    process.terminate()
    print('Flask application stopped')
except Exception as e:
    print(f'Error: {str(e)}')