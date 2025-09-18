import os
import face_recognition
import cv2
from typing import List, Tuple

class EmployeeHandler:
    def __init__(self, employees_dir: str = 'employees'):
        self.employees_dir = employees_dir
        self.known_face_encodings = []
        self.known_face_names = []
        
        # Create employees directory if it doesn't exist
        if not os.path.exists(employees_dir):
            os.makedirs(employees_dir)
            print(f"Created {employees_dir} directory")

    def load_employees(self) -> Tuple[List, List]:
        """Load all employee photos and create face encodings."""
        self.known_face_encodings = []
        self.known_face_names = []

        # List all files in the employees directory
        for filename in os.listdir(self.employees_dir):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                # Get employee name from filename (without extension)
                employee_name = os.path.splitext(filename)[0]
                image_path = os.path.join(self.employees_dir, filename)

                try:
                    # Load the image file and get face encoding
                    employee_image = face_recognition.load_image_file(image_path)
                    face_encodings = face_recognition.face_encodings(employee_image)

                    if face_encodings:
                        # Use the first face found in the image
                        self.known_face_encodings.append(face_encodings[0])
                        self.known_face_names.append(employee_name)
                        print(f"Loaded employee: {employee_name}")
                    else:
                        print(f"No face found in {filename}")
                except Exception as e:
                    print(f"Error loading {filename}: {str(e)}")

        return self.known_face_encodings, self.known_face_names

    def add_employee(self, image_path: str, employee_name: str) -> bool:
        """Add a new employee to the system."""
        try:
            # Load and verify the image contains a face
            image = face_recognition.load_image_file(image_path)
            face_encodings = face_recognition.face_encodings(image)

            if not face_encodings:
                print("No face found in the image")
                return False

            # Save the image to employees directory
            extension = os.path.splitext(image_path)[1]
            new_image_path = os.path.join(self.employees_dir, f"{employee_name}{extension}")
            cv2.imwrite(new_image_path, cv2.imread(image_path))

            # Update face encodings
            self.known_face_encodings.append(face_encodings[0])
            self.known_face_names.append(employee_name)

            print(f"Successfully added employee: {employee_name}")
            return True

        except Exception as e:
            print(f"Error adding employee: {str(e)}")
            return False

    def remove_employee(self, employee_name: str) -> bool:
        """Remove an employee from the system."""
        try:
            # Find employee in the list
            if employee_name in self.known_face_names:
                index = self.known_face_names.index(employee_name)
                
                # Remove from lists
                self.known_face_names.pop(index)
                self.known_face_encodings.pop(index)

                # Remove image file
                for filename in os.listdir(self.employees_dir):
                    if filename.lower().startswith(employee_name.lower()):
                        os.remove(os.path.join(self.employees_dir, filename))
                        print(f"Successfully removed employee: {employee_name}")
                        return True

            print(f"Employee not found: {employee_name}")
            return False

        except Exception as e:
            print(f"Error removing employee: {str(e)}")
            return False