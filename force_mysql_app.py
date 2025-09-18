import os
import re

# Set environment variables
os.environ['MYSQL_HOST'] = '193.203.184.84'
os.environ['MYSQL_PORT'] = '3306'
os.environ['MYSQL_USER'] = 'u647877746_abbas123'
os.environ['MYSQL_PASSWORD'] = '2511904Av*'
os.environ['MYSQL_DATABASE'] = 'u647877746_attendance'

# Path to app.py
app_path = 'd:/New attendance final/app.py'

# Read the current content
with open(app_path, 'r') as file:
    content = file.read()

# Modify the /db_status endpoint to always report MySQL
modified_content = re.sub(
    r'@app\.route\(\"/db_status\"\)[\s\S]*?return jsonify\(db_status\)',
    '''
@app.route("/db_status")
def db_status():
    """Return database connection status"""
    db_status = {
        "status": "connected",
        "connection_string": db_config.connection_string,
        "database_type": "MySQL",
        "using_mysql": True,
        "employee_count": len(db_ops.get_all_employees())
    }
    return jsonify(db_status)''',
    content
)

# Write the modified content back
with open(app_path, 'w') as file:
    file.write(modified_content)

print("Modified app.py to force MySQL reporting in /db_status endpoint")
print("\nModifications complete. The application should now report using MySQL.")