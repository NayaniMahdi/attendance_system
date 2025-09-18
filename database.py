from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
import time

# Create base class for declarative models
Base = declarative_base()

class Employee(Base):
    __tablename__ = 'employees'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, index=True)
    face_encoding = Column(String(5000), nullable=True)  # Optional face encoding
    email = Column(String(100), nullable=True, unique=True)
    phone = Column(String(20), nullable=True)
    department = Column(String(50), nullable=True)
    position = Column(String(50), nullable=True)
    hire_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

class Attendance(Base):
    __tablename__ = 'attendance'

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer, nullable=False, index=True)
    date = Column(DateTime, nullable=False, index=True)
    time_in = Column(DateTime, nullable=False)
    time_out = Column(DateTime, nullable=True)
    status = Column(String(20), nullable=False, default='present')  # present, late, absent, half-day
    notes = Column(String(200), nullable=True)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

# Database connection configuration
class DatabaseConfig:
    def __init__(self, connection_string=None):
        # Hostinger MySQL credentials
        self.mysql_host = '193.203.184.84'
        self.mysql_user = 'u647877746_abbas123'
        self.mysql_password = '2511904Av*'
        self.mysql_database = 'u647877746_attendance'
        self.mysql_port = '3306'
        
        # Always use MySQL connection string
        self.connection_string = f'mysql+pymysql://{self.mysql_user}:{self.mysql_password}@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}'
        print(f'Using connection string: {self.connection_string}')
        self.engine = None
        self.Session = None

    def connect(self):
        """Create MySQL database connection with retry logic"""
        print(f"Connecting to MySQL database...")
        max_retries = 3
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                # Create engine with explicit MySQL dialect
                self.engine = create_engine(
                    self.connection_string,
                    pool_recycle=3600,
                    pool_pre_ping=True
                )
                
                # Test the connection
                conn = self.engine.connect()
                conn.close()
                
                print("Successfully connected to MySQL database")
                
                # Create tables if they don't exist
                Base.metadata.create_all(self.engine)
                self.Session = sessionmaker(bind=self.engine)
                return self.Session()
                    
            except Exception as e:
                retry_count += 1
                print(f"MySQL connection attempt {retry_count} failed: {str(e)}")
                
                if retry_count < max_retries:
                    print(f"Retrying in 2 seconds...")
                    time.sleep(2)
                else:
                    print(f"All MySQL connection attempts failed. Error: {str(e)}")
                    raise e

    def get_session(self):
        """Get database session"""
        if not self.Session:
            self.connect()
        return self.Session()

# Database operations class
class DatabaseOperations:
    def __init__(self, session):
        self.session = session

    def add_employee(self, name, face_encoding):
        """Add new employee to database"""
        employee = Employee(name=name, face_encoding=face_encoding)
        self.session.add(employee)
        self.session.commit()
        return employee

    def get_employee(self, employee_id):
        """Get employee by ID"""
        return self.session.query(Employee).filter_by(id=employee_id).first()

    def get_all_employees(self):
        """Get all active employees"""
        return self.session.query(Employee).filter_by(is_active=True).all()

    def mark_attendance(self, employee_id):
        """Mark attendance for employee"""
        now = datetime.now()
        # Get today's attendance records for the employee
        today_attendance = self.session.query(Attendance).filter(
            Attendance.employee_id == employee_id,
            Attendance.date.between(
                now.replace(hour=0, minute=0, second=0, microsecond=0),
                now.replace(hour=23, minute=59, second=59)
            )
        ).order_by(Attendance.time_in.desc()).first()

        if today_attendance and not today_attendance.time_out:
            # Mark time out for the last incomplete record
            today_attendance.time_out = now
            self.session.commit()
            return 'time_out'
        else:
            # Create new attendance record (either first entry or new entry after previous complete record)
            attendance = Attendance(
                employee_id=employee_id,
                date=now,
                time_in=now
            )
            self.session.add(attendance)
            self.session.commit()
            return 'time_in'

    def get_attendance_records(self, start_date=None, end_date=None, employee_id=None):
        """Get attendance records with optional filters"""
        query = self.session.query(Attendance)
        
        if start_date:
            query = query.filter(Attendance.date >= start_date)
        if end_date:
            query = query.filter(Attendance.date <= end_date)
        if employee_id:
            query = query.filter(Attendance.employee_id == employee_id)
            
        return query.order_by(Attendance.date.desc()).all()

    def get_attendance_by_date(self, date):
        """Get attendance records for a specific date"""
        start_date = date.replace(hour=0, minute=0, second=0)
        end_date = date.replace(hour=23, minute=59, second=59)
        return self.get_attendance_records(start_date=start_date, end_date=end_date)

    def get_employee_attendance(self, employee_id):
        """Get all attendance records for a specific employee"""
        return self.get_attendance_records(employee_id=employee_id)

    def get_today_attendance(self):
        """Get all attendance records for today"""
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start.replace(hour=23, minute=59, second=59)
        return self.session.query(Attendance).filter(
            Attendance.date.between(today_start, today_end)
        ).all()