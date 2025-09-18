# Deployment Guide for Hostinger

This guide provides instructions for deploying the Attendance System on Hostinger with MySQL integration.

## Prerequisites

- A Hostinger account with PHP and MySQL support
- FTP access to your Hostinger account
- A MySQL database created in your Hostinger account

## Step 1: Prepare Your Application

1. Configure your MySQL connection in `config.py`:
   ```python
   MYSQL_HOST = 'your_hostinger_mysql_host'  # From Hostinger control panel
   MYSQL_PORT = '3306'                        # Usually 3306
   MYSQL_USER = 'your_hostinger_username'     # From Hostinger control panel
   MYSQL_PASSWORD = 'your_hostinger_password' # From Hostinger control panel
   MYSQL_DATABASE = 'your_database_name'      # From Hostinger control panel
   
   # Production settings
   DEBUG = False
   HOST = '0.0.0.0'  # Listen on all interfaces
   PORT = 5000        # Or your preferred port
   ```

2. Make sure all dependencies are listed in `requirements.txt`

## Step 2: Upload Files to Hostinger

1. Connect to your Hostinger account using FTP
2. Upload all application files to your hosting directory
3. Make sure to include:
   - All Python files (app.py, database.py, etc.)
   - Templates directory
   - Static directory
   - requirements.txt
   - config.py (with your MySQL credentials)

## Step 3: Set Up Python Environment on Hostinger

Hostinger supports Python applications through WSGI. Follow these steps:

1. Create a `.htaccess` file in your root directory with the following content:
   ```
   RewriteEngine On
   RewriteRule ^(.*)$ app.wsgi/$1 [QSA,L]
   ```

2. Create an `app.wsgi` file with the following content:
   ```python
   import sys
   import os
   
   # Add application directory to path
   sys.path.insert(0, os.path.dirname(__file__))
   
   # Import the Flask application
   from app import app as application
   ```

3. Install required Python packages on the server:
   ```
   pip install -r requirements.txt
   ```

## Step 4: Configure MySQL Database

1. Log in to your Hostinger control panel
2. Navigate to the MySQL Databases section
3. Create a new database if you haven't already
4. Note down the database name, username, password, and host
5. Make sure these credentials match what you've set in `config.py`

## Step 5: Test Your Deployment

1. Access your application using your Hostinger domain
2. Check the database connection at `/db_status` endpoint
3. Test the attendance functionality

## Troubleshooting

### Database Connection Issues

- Verify your MySQL credentials in `config.py`
- Check if your database user has the necessary permissions
- Ensure your Hostinger plan supports external MySQL connections

### Application Not Loading

- Check Hostinger's error logs for Python/WSGI errors
- Verify that all required files were uploaded
- Make sure the Python version on Hostinger is compatible (Python 3.8+ recommended)

### Face Recognition Issues

- Ensure all dependencies are properly installed
- Check if the `employees` directory exists and has proper permissions
- Verify that OpenCV and face_recognition libraries are working correctly

## Additional Resources

- [Hostinger Python Hosting Documentation](https://www.hostinger.com/tutorials/how-to-host-python-website)
- [Flask Deployment Guide](https://flask.palletsprojects.com/en/2.3.x/deploying/)
- [MySQL Connection Troubleshooting](https://dev.mysql.com/doc/refman/8.0/en/problems-connecting.html)