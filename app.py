from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from database import DatabaseConfig, DatabaseOperations, Employee
from datetime import datetime
import os

# Import configuration
try:
    import config
    # Set environment variables from config
    os.environ['MYSQL_HOST'] = config.MYSQL_HOST
    os.environ['MYSQL_PORT'] = config.MYSQL_PORT
    os.environ['MYSQL_USER'] = config.MYSQL_USER
    os.environ['MYSQL_PASSWORD'] = config.MYSQL_PASSWORD
    os.environ['MYSQL_DATABASE'] = config.MYSQL_DATABASE
    
    # App configuration
    DEBUG = config.DEBUG
    HOST = config.HOST
    PORT = config.PORT
    SECRET_KEY = config.SECRET_KEY
except ImportError:
    # Default values if config.py doesn't exist
    DEBUG = True
    HOST = 'localhost'
    PORT = 5000
    SECRET_KEY = 'attendance_system_secret_key'

app = Flask(__name__)
app.secret_key = SECRET_KEY

# Initialize database with MySQL configuration
db_config = DatabaseConfig()
db_session = db_config.connect()
db_ops = DatabaseOperations(db_session)

@app.route('/')
def index():
    try:
        return render_template('index.html')
    except Exception as e:
        print(f"Error rendering index.html: {str(e)}")
        return f"An error occurred: {str(e)}", 500

@app.route('/db_status')
def db_status():
    """Check database connection status"""
    try:
        # Try to query the database
        employees = db_ops.get_all_employees()
        
        # Get MySQL connection details
        connection_info = {
            'host': db_config.mysql_host,
            'port': db_config.mysql_port,
            'database': db_config.mysql_database,
            'user': db_config.mysql_user,
            'connection_string': db_config.connection_string
        }
        
        return jsonify({
            'status': 'connected',
            'database_type': 'MySQL',
            'connection_info': connection_info,
            'employee_count': len(employees)
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'connection_string': db_config.connection_string
        }), 500

if __name__ == '__main__':
    app.run(host=HOST, port=PORT, debug=DEBUG)
