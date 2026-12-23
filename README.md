# PG Hostel Management System using Python

A console-based **PG Hostel Management System** developed using Python. This project helps manage hostel residents, room allocation, check-in/check-out operations, billing, and hostel information through a menu-driven application.

The project demonstrates Python programming concepts such as Object-Oriented Programming (OOP), file handling, exception handling, data structures, input validation, and unit testing.

## 1. Project Overview

Managing a PG hostel manually can be difficult when handling resident information, room availability, payments, and check-in/check-out records.

The PG Hostel Management System provides a simple solution to organize these operations through a Python-based application.

The application allows hostel administrators to register residents, manage rooms, allocate rooms, track resident status, handle billing, and view hostel summaries.

## 2. Project Objectives

- Simplify hostel resident management.
- Maintain resident information systematically.
- Manage room availability and allocation.
- Track resident check-in and check-out.
- Calculate and manage hostel bills.
- Store application data locally.
- Reduce manual record-management work.
- Improve reliability through input validation and unit testing.

## 3. Features

### Resident Management
- Register new hostel residents.
- View resident details.
- Search for residents.
- Delete resident records.
- Validate resident information.

### Room Management
- Manage different room types.
- Support Single, Double, and Triple sharing rooms.
- Maintain predefined room numbers.
- Track room availability.
- Allocate available rooms to residents.

### Room Allocation
- Allocate rooms to registered residents.
- Check room availability before allocation.
- Cancel room allocations.
- Prevent invalid room allocation operations.

### Check-in and Check-out
- Manage resident check-in.
- Update resident status.
- Manage resident check-out.
- Maintain resident allocation status.

### Billing Management
- Calculate monthly room charges.
- Manage resident billing information.
- Generate and maintain billing records.

### Hostel Summary
- View hostel information.
- Check room and resident details.
- Monitor room allocation and availability.

### Data Management
- Store application data locally using file handling.
- Load saved data when the application starts.
- Maintain backup copies of data.
- Handle file-related errors.

### Input Validation and Error Handling
- Validate user inputs.
- Handle invalid menu choices.
- Manage incorrect data entries.
- Handle exceptions to avoid unexpected application termination.

## 4. Room Types and Monthly Charges

The application supports three room types:

| Room Type | Capacity | Monthly Fee |
|---|---:|---:|
| Single Sharing | 1 Resident | ₹8,000 |
| Double Sharing | 2 Residents | ₹6,000 |
| Triple Sharing | 3 Residents | ₹5,000 |

*The monthly fee is calculated per resident according to the room type.*

## 5. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application development |
| OOP | Organizing application functionality |
| File Handling | Local data storage |
| Lists and Dictionaries | Managing application records |
| Exception Handling | Handling runtime errors |
| Decimal | Accurate monetary calculations |
| Unittest | Automated testing |
| Git and GitHub | Version control and project hosting |
| VS Code | Development environment |

**Note:** This project uses Python's built-in modules and does not require an external database or third-party Python packages.

## 6. Python Concepts Implemented

### Object-Oriented Programming
- Classes and Objects
- Inheritance
- Encapsulation
- Constructors
- Methods

### Data Structures
- Lists
- Dictionaries
- Sets
- Tuples

### Python Programming
- Functions
- Conditional statements
- Loops
- Modules
- Input validation
- Exception handling

### File Handling
- Reading data from files.
- Writing data to files.
- Maintaining backup files.
- Handling file-related exceptions.

## 7. Project Structure

```text
PG-Hostel-Management-System/
│
├── main.py
│   └── Main application code
│
├── test_main.py
│   └── Unit test cases
│
├── README.md
│   └── Project documentation
│
├── .gitignore
│   └── Files excluded from Git
│
├── hostel_data.txt
│   └── Local application data (generated)
│
└── bills/
    └── Generated billing records (local)
```

*The local data and billing files are generated or maintained by the application and are excluded from Git.*

## 8. Installation and Setup

### Prerequisites

- Python 3.9 or above.
- Visual Studio Code or another Python editor.
- Git (optional, for version control).

### Step 1: Clone the Repository

```bash
git clone https://github.com/Ramana8800/PG-HOSTEL-MANAGEMENT-SYSTEM-PROJECT-USING-PYTHON.git
```

### Step 2: Navigate to the Project Folder

```bash
cd PG-HOSTEL-MANAGEMENT-SYSTEM-PROJECT-USING-PYTHON
```

### Step 3: Run the Application

```bash
python main.py
```

The application starts in the terminal and displays the available menu operations.

## 9. Running Unit Tests

This project includes automated test cases using Python's built-in `unittest` framework.

Run all test cases using:

```bash
python -m unittest -v
```

The test file is:

```text
test_main.py
```

Unit testing helps verify application functionality and identify errors during development.

## 10. Application Workflow

1. Start the Python application.
2. Select an operation from the main menu.
3. Register a resident.
4. View or search resident information.
5. Check available rooms.
6. Allocate a room to a resident.
7. Manage resident check-in and check-out.
8. Handle billing operations.
9. View hostel summaries.
10. Save and maintain application data.

## 11. Future Enhancements

The following features can be considered for future development:

- MySQL database integration.
- Graphical user interface using Tkinter.
- Web-based hostel management application.
- Admin login and authentication.
- Online payment integration.
- Monthly billing reports.
- Email and SMS notifications.

## 12. Author

**Ramana Komati**

- GitHub: https://github.com/Ramana8800
- Project: PG Hostel Management System using Python

## 13. Conclusion

The PG Hostel Management System is a Python-based project developed to simplify basic hostel management operations.

Through this project, I practiced Python programming, Object-Oriented Programming, file handling, exception handling, data structures, and unit testing.

This project helped me improve my practical programming skills and understand how Python concepts can be used to develop a real-world application.

---

**If you find this project useful, feel free to explore the repository.**
