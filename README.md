# Employee Attendance System (Web Version)

A web-based employee attendance system using facial recognition with blink detection for liveness verification. Now with MySQL database integration for remote access.

## Features

- Face recognition-based attendance marking
- Blink detection to prevent photo spoofing
- Employee management (add/remove employees)
- Real-time attendance tracking
- Attendance history and reporting
- Configurable cooldown period between attendance marks

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: MySQL/SQLite (via SQLAlchemy)
- **Face Recognition**: face_recognition library
- **Frontend**: HTML, CSS, JavaScript
- **Computer Vision**: OpenCV

## Installation

1. Clone the repository

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Configure MySQL connection (optional):
   - Edit the `config.py` file with your MySQL credentials
   - For remote hosting (like Hostinger), use the database credentials provided by your hosting provider

3. Make sure you have the following directory structure:
   ```
   project/
   ├── app.py
   ├── database.py
   ├── employee_handler.py
   ├── utils.py
   ├── requirements.txt
   ├── static/
   │   ├── css/
   │   │   └── style.css
   │   └── js/
   │       └── main.js
   ├── templates/
   │   ├── base.html
   │   ├── index.html
   │   ├── dashboard.html
   │   ├── add_employee.html
   │   ├── remove_employee.html
   │   └── settings.html
   └── employees/
       └── .gitkeep
   ```

## Running the Application

1. Start the Flask server:
   ```
   python app.py
   ```

2. Open your web browser and navigate to:
   ```
   http://localhost:5000
   ```

## Usage

1. **Home Page**: Access the camera for face recognition attendance
2. **Dashboard**: View today's attendance records
3. **Add Employee**: Register new employees with their photos
4. **Remove Employee**: Remove existing employees from the system
5. **Settings**: Configure system parameters like cooldown period

## Notes

- The system requires camera access to function properly
- For best results, use good lighting when capturing employee photos
- The blink detection feature helps prevent spoofing with photos
- The cooldown period prevents multiple attendance marks in a short time

## MySQL Integration for Remote Access

### Setting up MySQL on Hostinger

1. Create a MySQL database in your Hostinger account
2. Update the `config.py` file with your Hostinger MySQL credentials:
   ```python
   MYSQL_HOST = 'your_hostinger_mysql_host'  # e.g., mysql.hostinger.com
   MYSQL_PORT = '3306'                        # Usually 3306
   MYSQL_USER = 'your_hostinger_username'     # Database username
   MYSQL_PASSWORD = 'your_hostinger_password' # Database password
   MYSQL_DATABASE = 'your_database_name'      # Database name
   ```

3. For production deployment, set:
   ```python
   DEBUG = False
   HOST = '0.0.0.0'  # Listen on all interfaces
   ```

### Database Fallback Mechanism

The application is designed to automatically fall back to SQLite if the MySQL connection fails. This ensures that the system remains operational even when there are connectivity issues with the remote database.

### Checking Database Connection

You can check the database connection status by accessing the `/db_status` endpoint in your browser.

## License

This project is licensed under the MIT License - see the LICENSE file for details.