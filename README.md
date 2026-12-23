# PG Hostel Management System

A menu-driven Python project for managing PG hostel rooms and residents. The application uses object-oriented programming and stores its data locally in a JSON-formatted text file.

## Features

- Add new rooms with a numeric Room ID and Single, Double, or Triple room type.
- View room capacity, occupied beds, available beds, and monthly fees.
- Register, view, search, and delete residents.
- Validate numeric-only Resident IDs and names containing letters and spaces only.
- Allocate rooms, cancel allocations, check residents in, and check them out.
- Generate resident bills and view a hostel summary.
- Save data in `hostel_data.txt` and create a backup before replacing the previous data file.
- Keep invalid registration input at the same prompt until valid input is entered; type `back` to cancel an input operation.

## Technologies

- Python 3
- Object-Oriented Programming (classes, objects, and inheritance)
- File handling and JSON
- Exception handling and input validation
- `unittest` for automated tests

## Project Structure

```text
PG-Hostel-Management-System/
├── README.md
├── main.py
├── test_main.py
├── hostel_data.txt       # Created automatically when the application runs
├── hostel_data.txt.bak   # Backup created when existing data is updated
└── bills/                # Bill files are saved here when bills are generated
```

`hostel_data.txt`, its backup, and the `bills/` folder are generated at runtime. They do not need to be committed to GitHub unless you intentionally want to publish sample data.

## Requirements

- Python 3.9 or newer
- No third-party packages are required.

## Run the Project

Open a terminal in this project folder and run:

```bash
python main.py
```

On Windows, you can also use:

```powershell
py main.py
```

## Run Tests

Run all automated tests with:

```bash
python -m unittest -v
```

On Windows:

```powershell
py -m unittest -v
```

The tests cover ID and name validation, adding a room, room allocation, resident deletion, and searching for an allocated resident.

## Default Room Types and Fees

| Room Type | Capacity | Monthly Fee |
|---|---:|---:|
| Single | 1 bed | Rs. 8,000 |
| Double | 2 beds | Rs. 6,000 |
| Triple | 3 beds | Rs. 5,000 |

## Notes

- Resident IDs and Room IDs are positive whole numbers.
- The application stores data beside `main.py` in `hostel_data.txt`.
- Keep a copy of the data file and its backup when moving the project to another computer.
