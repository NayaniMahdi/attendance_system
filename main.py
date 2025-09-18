import sys
import cv2
import face_recognition
import numpy as np
from datetime import datetime, timedelta
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QPushButton, QLabel, QMessageBox, QHBoxLayout,
                             QFileDialog, QInputDialog, QSpinBox, QMenu,
                             QTableWidget, QTableWidgetItem, QHeaderView)
from PyQt5.QtCore import Qt, QTimer, pyqtSlot
from PyQt5.QtGui import QImage, QPixmap
from employee_handler import EmployeeHandler
from database import DatabaseConfig, DatabaseOperations
from utils import BlinkDetector, AudioFeedback
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QImage, QPixmap
from employee_handler import EmployeeHandler
from database import DatabaseConfig, DatabaseOperations

class AttendanceSystem(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Employee Attendance System")
        self.setGeometry(100, 100, 1000, 700)

        # Initialize database
        self.db_config = DatabaseConfig()
        self.db_session = self.db_config.connect()
        self.db_ops = DatabaseOperations(self.db_session)
        
        # Initialize employee handler
        self.employee_handler = EmployeeHandler()
        self.load_employees_from_db()

        # Initialize components
        self.last_attendance_time = {}
        self.cooldown_period = 300  # 5 minutes in seconds
        self.blink_detector = BlinkDetector()
        self.audio_feedback = AudioFeedback()
        self.face_landmarks = []
        
        # Frame processing control
        self.process_this_frame = True
        self.frame_count = 0
        self.process_every_n_frames = 3  # Process every 3rd frame

        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)

        # Left panel for camera feed
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        main_layout.addWidget(left_panel)

        # Camera feed label
        self.camera_label = QLabel()
        self.camera_label.setAlignment(Qt.AlignCenter)
        self.camera_label.setMinimumSize(640, 480)
        left_layout.addWidget(self.camera_label)

        # Camera control buttons
        camera_buttons = QHBoxLayout()
        self.start_button = QPushButton("Start Camera")
        self.start_button.clicked.connect(self.start_camera)
        camera_buttons.addWidget(self.start_button)

        # Remove manual attendance button as it's now automatic
        left_layout.addLayout(camera_buttons)

        # Right panel for attendance table and settings
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        main_layout.addWidget(right_panel)

        # Settings button with dropdown menu
        settings_btn = QPushButton("Settings")
        settings_menu = QMenu(self)
        
        # Add menu items
        add_employee_action = settings_menu.addAction("Add Employee")
        add_employee_action.triggered.connect(self.add_employee)
        
        remove_employee_action = settings_menu.addAction("Remove Employee")
        remove_employee_action.triggered.connect(self.remove_employee)
        
        settings_menu.addSeparator()
        
        cooldown_action = settings_menu.addAction("Set Cooldown Period")
        cooldown_action.triggered.connect(self.show_cooldown_dialog)
        
        settings_btn.setMenu(settings_menu)
        right_layout.addWidget(settings_btn)

        # Attendance Table
        self.attendance_table = QTableWidget()
        self.attendance_table.setColumnCount(3)
        self.attendance_table.setHorizontalHeaderLabels(["Name", "Time In", "Time Out"])
        header = self.attendance_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        right_layout.addWidget(self.attendance_table)

        # Status label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(self.status_label)

        # Initialize camera and face detection variables
        self.camera = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)

    def show_cooldown_dialog(self):
        value, ok = QInputDialog.getInt(self, "Set Cooldown Period",
                                      "Enter cooldown period (minutes):",
                                      self.cooldown_period // 60, 1, 60)
        if ok:
            self.cooldown_period = value * 60  # Convert minutes to seconds
            self.status_label.setText(f"Cooldown period set to {value} minutes")

    def start_camera(self):
        if self.camera is None:
            self.camera = cv2.VideoCapture(0)
            if self.camera.isOpened():
                # Set lower resolution for better performance
                self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                # Set lower FPS for better processing
                self.camera.set(cv2.CAP_PROP_FPS, 15)
                self.start_button.setText("Stop Camera")
                self.timer.start(66)  # Update every 66ms (approximately 15 FPS)
                self.status_label.setText("Camera Started - Automatic attendance enabled")
        else:
            self.stop_camera()

    def stop_camera(self):
        if self.camera is not None:
            self.timer.stop()
            self.camera.release()
            self.camera = None
            self.camera_label.clear()
            self.start_button.setText("Start Camera")
            self.status_label.setText("Camera Stopped")

    def closeEvent(self, event):
        """Clean up resources when closing the application"""
        self.stop_camera()
        if self.db_session:
            self.db_session.close()
        event.accept()

    def can_mark_attendance(self, name):
        current_time = datetime.now()
        if name in self.last_attendance_time:
            time_diff = (current_time - self.last_attendance_time[name]).total_seconds()
            return time_diff >= self.cooldown_period
        return True

    def update_frame(self):
        ret, frame = self.camera.read()
        if ret:
            # Add small delay for wireless camera stability
            cv2.waitKey(1)
            
            # Resize frame for faster processing
            frame = cv2.resize(frame, (640, 480))
            
            # Only process every nth frame to reduce CPU usage
            self.frame_count += 1
            if self.frame_count % self.process_every_n_frames == 0:
                # Convert frame to RGB for face_recognition library
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Find faces and landmarks in the frame
                face_locations = face_recognition.face_locations(rgb_frame)
                face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
                self.face_landmarks = face_recognition.face_landmarks(rgb_frame, face_locations)
                
                # Reset frame count to prevent overflow
                if self.frame_count > 1000:
                    self.frame_count = 0

            # Process each detected face
            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                # Check if the face matches any known employee
                matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding)
                name = "Unknown"

                if True in matches:
                    name = self.known_face_names[matches.index(True)]
                    
                    # Check for blink and mark attendance
                    if self.face_landmarks and self.can_mark_attendance(name):
                        if self.blink_detector.detect_blink(self.face_landmarks[0]):
                            self.save_attendance(name)
                            self.last_attendance_time[name] = datetime.now()
                            self.status_label.setText(f"Attendance marked for {name}")
                            self.audio_feedback.play_success_sound()
                            self.audio_feedback.announce_attendance(name)
                            # Update attendance table
                            self.update_attendance_table()

                # Draw rectangle and name
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), (0, 255, 0), cv2.FILLED)
                cv2.putText(frame, name, (left + 6, bottom - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

            # Convert frame to QImage for display
            height, width, channel = frame.shape
            bytes_per_line = 3 * width
            q_image = QImage(frame.data, width, height, bytes_per_line, QImage.Format_RGB888).rgbSwapped()
            self.camera_label.setPixmap(QPixmap.fromImage(q_image))

    def save_attendance(self, name):
        # Get employee ID from name
        employees = self.db_ops.get_all_employees()
        employee_id = None
        for emp in employees:
            if emp.name == name:
                employee_id = emp.id
                break
        
        if employee_id:
            # Mark attendance in database
            result = self.db_ops.mark_attendance(employee_id)
            return result
        return None

    def load_employees_from_db(self):
        employees = self.db_ops.get_all_employees()
        self.known_face_encodings = []
        self.known_face_names = []
        for employee in employees:
            if employee.face_encoding:
                # Convert string back to numpy array
                encoding_list = [float(x.strip()) for x in employee.face_encoding.split(',')]
                encoding = np.array(encoding_list, dtype=np.float64)
                self.known_face_encodings.append(encoding)
                self.known_face_names.append(employee.name)

    def add_employee(self):
        # Get image file
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Employee Photo", "", "Image Files (*.jpg *.jpeg *.png)")
        if not file_path:
            return

        # Get employee name
        name, ok = QInputDialog.getText(self, "Add Employee", "Enter employee name:")
        if not ok or not name:
            return

        try:
            # Load and encode face
            image = face_recognition.load_image_file(file_path)
            face_encoding = face_recognition.face_encodings(image)[0]
            
            # Convert numpy array to string for storage
            encoding_str = np.array2string(face_encoding, separator=',', precision=20)[1:-1]
            
            # Add to database
            self.db_ops.add_employee(name, encoding_str)
            
            # Reload employees from database
            self.load_employees_from_db()
            
            QMessageBox.information(self, "Success", f"Employee {name} added successfully!")
            self.status_label.setText(f"Added employee: {name}")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to add employee: {str(e)}!")


    def remove_employee(self):
        # Get list of employees from database
        employees = self.db_ops.get_all_employees()
        if not employees:
            QMessageBox.warning(self, "Error", "No employees found!")
            return

        # Create list of employee names
        employee_names = [emp.name for emp in employees]
        
        # Get employee name to remove
        name, ok = QInputDialog.getItem(self, "Remove Employee", 
                                      "Select employee to remove:", 
                                      employee_names, 0, False)
        if not ok or not name:
            return

        try:
            # Find employee in database
            for emp in employees:
                if emp.name == name:
                    # Set employee as inactive
                    emp.is_active = False
                    self.db_session.commit()
                    break

            # Reload employees from database
            self.load_employees_from_db()
            
            QMessageBox.information(self, "Success", f"Employee {name} removed successfully!")
            self.status_label.setText(f"Removed employee: {name}")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to remove employee: {str(e)}!")
        if not self.known_face_names:
            QMessageBox.warning(self, "Warning", "No employees in the system!")
            return

        # Get employee name to remove
        name, ok = QInputDialog.getItem(self, "Remove Employee", 
                                      "Select employee to remove:", 
                                      self.known_face_names, 0, False)
        if not ok or not name:
            return

        # Remove employee using handler
        if self.employee_handler.remove_employee(name):
            self.known_face_encodings, self.known_face_names = self.employee_handler.load_employees()
            QMessageBox.information(self, "Success", f"Employee {name} removed successfully!")
            self.status_label.setText(f"Removed employee: {name}")
        else:
            QMessageBox.warning(self, "Error", "Failed to remove employee!")

    def update_attendance_table(self):
        try:
            # Get today's attendance records
            records = self.db_ops.get_today_attendance()
            
            # Clear existing rows
            self.attendance_table.setRowCount(0)
            
            if not records:
                return

            # Populate table
            for record in records:
                employee = self.db_ops.get_employee(record.employee_id)
                if employee:
                    row = self.attendance_table.rowCount()
                    self.attendance_table.insertRow(row)
                    
                    # Add items to row
                    self.attendance_table.setItem(row, 0, QTableWidgetItem(employee.name))
                    self.attendance_table.setItem(row, 1, QTableWidgetItem(record.time_in.strftime('%H:%M:%S')))
                    time_out = record.time_out.strftime('%H:%M:%S') if record.time_out else '-'
                    self.attendance_table.setItem(row, 2, QTableWidgetItem(time_out))
                    
        except Exception as e:
            self.status_label.setText(f"Failed to update attendance table: {str(e)}!")

    def closeEvent(self, event):
        self.stop_camera()
        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = AttendanceSystem()
    window.show()
    sys.exit(app.exec_())