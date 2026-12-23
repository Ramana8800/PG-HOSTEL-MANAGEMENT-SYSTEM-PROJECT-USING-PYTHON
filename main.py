import json
import copy
import re
import shutil
from pathlib import Path
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


# -------------------- FILE SETTINGS --------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "hostel_data.txt"
BILLS_DIR = BASE_DIR / "bills"

ROOM_RULES = {
    "Single": (1, 8000),
    "Double": (2, 6000),
    "Triple": (3, 5000),
}

DEFAULT_ROOMS = {
    111: "Single",
    222: "Single",
    333: "Single",
    444: "Single",
    555: "Double",
    666: "Double",
    777: "Triple",
    888: "Triple",
    999: "Triple",
    100: "Triple",
}

RESIDENT_TYPES = {
    "1": "Student",
    "2": "Working Professional",
    "3": "Other",
}

STATUSES = {"Not Allocated", "Allocated", "Checked In", "Checked Out"}


class CancelOperation(Exception):
    """Raised when the user enters 'back' at an input prompt."""


def money(value):
    amount = Decimal(str(value)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    if not amount.is_finite() or amount < 0:
        raise ValueError("Amount must be a non-negative number.")
    return amount


# -------------------- PERSON / RESIDENT CLASSES --------------------

class Person:
    def __init__(self, name, phone, age, gender, address,
                 emergency_contact, resident_type):
        self.name = name
        self.phone = phone
        self.age = age
        self.gender = gender
        self.address = address
        self.emergency_contact = emergency_contact
        self.resident_type = resident_type


class Student(Person):
    """The project uses Student as the internal class for every resident."""

    def __init__(self, resident_id, name, phone, age, gender, address,
                 emergency_contact, resident_type):
        super().__init__(
            name, phone, age, gender, address,
            emergency_contact, resident_type
        )
        self.student_id = resident_id
        self.room_id = None
        self.check_in_date = None
        self.check_out_date = None
        self.stay_history = []
        self.status = "Not Allocated"


# -------------------- ROOM CLASS --------------------

class Room:
    def __init__(self, room_id, room_type):
        if room_type not in ROOM_RULES:
            raise ValueError("Choose Single, Double, or Triple.")
        capacity, fee = ROOM_RULES[room_type]
        self.room_id = int(room_id)
        self.room_type = room_type
        self.capacity = capacity
        self.monthly_fee = fee
        self.students = []

    def available_beds(self):
        return self.capacity - len(self.students)

    def is_available(self):
        return self.available_beds() > 0


# -------------------- HOSTEL MANAGEMENT --------------------

class HostelManagement:
    def __init__(self):
        self.rooms = {}
        self.students = {}
        self.load_ok = True
        self.load_data()

    # -------------------- INPUT HELPERS --------------------

    @staticmethod
    def ask(prompt):
        value = input(prompt).strip()
        if value.lower() == "back":
            raise CancelOperation
        return value

    @staticmethod
    def ask_valid(prompt, validator):
        """Keep asking at the same prompt until the input is valid."""
        while True:
            value = HostelManagement.ask(prompt)
            try:
                return validator(value)
            except ValueError as error:
                print("Invalid input:", error)
                print("Please try again. Enter 'back' to cancel.")

    @staticmethod
    def get_number(prompt, number_type=int, minimum=0):
        while True:
            raw = HostelManagement.ask(prompt)
            try:
                if number_type is int:
                    value = int(raw)
                    if value < minimum:
                        raise ValueError("Amount must be a non-negative number.")
                    return value

                value = Decimal(raw)
                if not value.is_finite() or value < Decimal(str(minimum)):
                    raise ValueError("Amount must be a non-negative number.")

                return float(money(value))

            except (ValueError, InvalidOperation) as error:
                if str(error) == "Amount must be a non-negative number.":
                    print(error)
                else:
                    print(f"Please enter a valid number (minimum {minimum}).")

    # -------------------- VALIDATION --------------------

    @staticmethod
    def valid_resident_id(value):
        # Numeric-only positive integer IDs; never stored as strings.
        if not re.fullmatch(r"[0-9]+", value):
            raise ValueError("Resident ID must contain numbers only.")
        resident_id = int(value)
        if resident_id <= 0:
            raise ValueError("Resident ID must be greater than zero.")
        return resident_id

    @staticmethod
    def valid_room_id(value):
        if not re.fullmatch(r"[0-9]+", value) or int(value) <= 0:
            raise ValueError("Room ID must contain positive numbers only.")
        return int(value)

    @staticmethod
    def valid_name(value):
        # Allows alphabetic names and spaces only.
        if not value or not re.fullmatch(r"[A-Za-z ]+", value):
            raise ValueError("Name must contain letters and spaces only.")
        if not any(char.isalpha() for char in value):
            raise ValueError("Name cannot be empty.")
        return " ".join(value.split())

    @staticmethod
    def valid_text(value, label):
        if not value:
            raise ValueError(f"{label} cannot be empty.")
        return value

    @staticmethod
    def valid_phone(value):
        if not re.fullmatch(r"[6-9][0-9]{9}", value):
            raise ValueError("Enter a valid 10-digit Indian mobile number.")
        return value

    @staticmethod
    def valid_gender(value):
        allowed = {"male": "Male", "female": "Female", "other": "Other"}
        if value.lower() not in allowed:
            raise ValueError("Enter Male, Female, or Other.")
        return allowed[value.lower()]

    @staticmethod
    def valid_resident_type(value):
        if value not in RESIDENT_TYPES:
            raise ValueError("Choose 1, 2, or 3.")
        return RESIDENT_TYPES[value]

    @staticmethod
    def valid_room_type(value):
        options = {"1": "Single", "2": "Double", "3": "Triple"}
        if value not in options:
            raise ValueError("Choose 1, 2, or 3.")
        return options[value]

    # -------------------- DEFAULT ROOMS --------------------

    def create_default_rooms(self):
        self.rooms = {
            room_id: Room(room_id, room_type)
            for room_id, room_type in DEFAULT_ROOMS.items()
        }

    # -------------------- DATABASE SAVE --------------------

    def snapshot(self):
        return {
            "rooms": {
                str(room_id): {
                    "room_type": room.room_type,
                    "capacity": room.capacity,
                    "monthly_fee": room.monthly_fee,
                    "students": room.students,
                }
                for room_id, room in self.rooms.items()
            },
            "students": {
                str(resident_id): {
                    "name": resident.name,
                    "phone": resident.phone,
                    "age": resident.age,
                    "gender": resident.gender,
                    "address": resident.address,
                    "emergency_contact": resident.emergency_contact,
                    "resident_type": resident.resident_type,
                    "room_id": resident.room_id,
                    "check_in_date": resident.check_in_date,
                    "check_out_date": resident.check_out_date,
                    "stay_history": resident.stay_history,
                    "status": resident.status,
                }
                for resident_id, resident in self.students.items()
            },
        }

    def save_data(self):
        if not self.load_ok:
            raise RuntimeError("Database could not be loaded safely.")

        temporary_file = DATA_FILE.with_suffix(".tmp")
        with temporary_file.open("w", encoding="utf-8") as file:
            json.dump(self.snapshot(), file, indent=4)

        backup_file = DATA_FILE.with_suffix(".txt.bak")
        if DATA_FILE.exists():
            shutil.copy2(DATA_FILE, backup_file)
        temporary_file.replace(DATA_FILE)

    # -------------------- DATABASE LOAD / OLD DATA SUPPORT --------------------

    def load_data(self):
        if not DATA_FILE.exists():
            self.create_default_rooms()
            self.load_ok = True
            self.save_data()
            print("10 default rooms created successfully.")
            return

        try:
            with DATA_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)

            raw_rooms = data.get("rooms", {})
            raw_residents = data.get("students", data.get("residents", {}))
            rooms = {}
            residents = {}

            for raw_room_id, details in raw_rooms.items():
                room_id = self.valid_room_id(str(raw_room_id))
                room_type = details["room_type"]
                room = Room(room_id, room_type)
                room.students = [
                    self.valid_resident_id(str(value))
                    for value in details.get(
                        "students", details.get("residents", [])
                    )
                ]
                if len(room.students) > room.capacity:
                    raise ValueError(f"Room {room_id} exceeds its capacity.")
                rooms[room_id] = room

            for raw_id, details in raw_residents.items():
                resident_id = self.valid_resident_id(str(raw_id))
                phone = str(details.get("phone", ""))
                emergency = str(details.get("emergency_contact", phone))
                resident = Student(
                    resident_id=resident_id,
                    name=self.valid_name(str(details.get("name", "Unknown"))),
                    phone=phone,
                    age=int(details.get("age", 18)),
                    gender=str(details.get("gender", "Other")),
                    address=str(details.get("address", "Not provided")),
                    emergency_contact=emergency,
                    resident_type=details.get("resident_type", "Student"),
                )
                raw_room_id = details.get("room_id")
                resident.room_id = (
                    self.valid_room_id(str(raw_room_id))
                    if raw_room_id is not None else None
                )
                resident.status = details.get("status", "Not Allocated")
                if resident.status not in STATUSES:
                    resident.status = "Not Allocated"
                resident.check_in_date = details.get("check_in_date")
                resident.check_out_date = details.get("check_out_date")
                resident.stay_history = details.get("stay_history", [])
                residents[resident_id] = resident

            # Validate room/resident links. Old string IDs are converted to ints.
            for room_id, room in rooms.items():
                for resident_id in room.students:
                    if resident_id not in residents:
                        raise ValueError(
                            f"Room {room_id} refers to missing resident {resident_id}."
                        )
                    if residents[resident_id].room_id != room_id:
                        raise ValueError(
                            f"Room/resident allocation mismatch for ID {resident_id}."
                        )

            for resident_id, resident in residents.items():
                if resident.room_id is not None:
                    if resident.room_id not in rooms:
                        raise ValueError(
                            f"Resident {resident_id} refers to a missing room."
                        )
                    if resident_id not in rooms[resident.room_id].students:
                        raise ValueError(
                            f"Resident {resident_id} is missing from room occupants."
                        )
                    if resident.status == "Not Allocated":
                        resident.status = "Allocated"

            self.rooms = rooms
            self.students = residents
            self.load_ok = True
            # Save once to migrate old string IDs / old records to the new format.
            self.save_data()
            print("Database loaded successfully.")
        except (
            OSError, ValueError, KeyError, TypeError, json.JSONDecodeError,
            InvalidOperation
        ) as error:
            self.load_ok = False
            print("\nDatabase loading failed:", error)
            print("Your original database has not been deleted.")
            print("Back up hostel_data.txt before manually correcting it.")

    # -------------------- COMMIT CHANGES --------------------

    def commit(self, rooms, students):
        if not self.load_ok:
            print("Database is unavailable. Changes cannot be saved.")
            return False

        old_rooms, old_students = self.rooms, self.students
        self.rooms, self.students = rooms, students
        try:
            self.save_data()
            return True
        except Exception:
            self.rooms, self.students = old_rooms, old_students
            raise

    # -------------------- ADD ROOM --------------------

    def add_room(self):
        print("\n========== ADD NEW ROOM ==========")
        while True:
            room_id = self.ask_valid("Enter new Room ID (numbers only): ",
                                     self.valid_room_id)
            if room_id not in self.rooms:
                break
            print("This room ID already exists. Enter a different Room ID.")

        print("\nRoom Types")
        print("1. Single  - 1 bed  - Rs.8000/month")
        print("2. Double  - 2 beds - Rs.6000/month")
        print("3. Triple  - 3 beds - Rs.5000/month")
        room_type = self.ask_valid("Choose room type: ", self.valid_room_type)

        rooms = copy.deepcopy(self.rooms)
        rooms[room_id] = Room(room_id, room_type)
        if self.commit(rooms, copy.deepcopy(self.students)):
            print("\nRoom added successfully.")
            print("Room ID:", room_id)
            print("Room Type:", room_type)
            print("Capacity:", rooms[room_id].capacity)
            print("Monthly Fee: Rs.", rooms[room_id].monthly_fee)

    # -------------------- VIEW ROOMS --------------------

    def view_rooms(self):
        print("\nROOM DETAILS")
        print(f"{'Room ID':<12}{'Type':<12}{'Capacity':<12}"
              f"{'Occupied':<12}{'Available':<12}{'Fee':<10}")
        print("-" * 70)
        for room in sorted(self.rooms.values(), key=lambda item: item.room_id):
            print(f"{room.room_id:<12}{room.room_type:<12}"
                  f"{room.capacity:<12}{len(room.students):<12}"
                  f"{room.available_beds():<12}{room.monthly_fee:<10}")
        if not self.rooms:
            print("No rooms available.")

    # -------------------- REGISTER RESIDENT --------------------

    def register_student(self):
        print("\n========== RESIDENT REGISTRATION ==========")

        while True:
            resident_id = self.ask_valid(
                "Enter Resident ID (numbers only): ", self.valid_resident_id
            )
            if resident_id not in self.students:
                break
            print("Resident ID already exists. Please enter a different ID.")

        name = self.ask_valid("Enter Resident Name (letters only): ",
                              self.valid_name)
        phone = self.ask_valid("Enter Phone Number: ", self.valid_phone)
        age = self.get_number("Enter Age: ", int, 1)
        while age > 100:
            print("Age must not exceed 100.")
            age = self.get_number("Enter Age: ", int, 1)

        gender = self.ask_valid("Enter Gender (Male/Female/Other): ",
                                self.valid_gender)
        address = self.ask_valid("Enter Address: ",
                                 lambda value: self.valid_text(value, "Address"))

        print("\nResident Type")
        print("1. Student")
        print("2. Working Professional")
        print("3. Other")
        resident_type = self.ask_valid("Select resident type: ",
                                       self.valid_resident_type)
        emergency = self.ask_valid("Enter Emergency Contact: ",
                                   self.valid_phone)

        residents = copy.deepcopy(self.students)
        residents[resident_id] = Student(
            resident_id, name, phone, age, gender, address,
            emergency, resident_type
        )
        if self.commit(copy.deepcopy(self.rooms), residents):
            print("\nResident registered successfully.")
            print("Resident ID:", resident_id)
            print("Resident Name:", name)

    # -------------------- VIEW RESIDENTS --------------------

    def view_students(self):
        if not self.students:
            print("No residents registered.")
            return
        for resident in sorted(self.students.values(),
                               key=lambda item: item.student_id):
            self.print_resident(resident)

    @staticmethod
    def print_resident(resident):
        print("\n" + "-" * 38)
        print("Resident ID:", resident.student_id)
        print("Name:", resident.name)
        print("Phone:", resident.phone)
        print("Age:", resident.age)
        print("Gender:", resident.gender)
        print("Address:", resident.address)
        print("Resident Type:", resident.resident_type)
        print("Emergency Contact:", resident.emergency_contact)
        print("Room:", resident.room_id if resident.room_id is not None else "Not Allocated")
        print("Status:", resident.status)

    # -------------------- DELETE RESIDENT --------------------

    def delete_resident(self):
        print("\n========== DELETE RESIDENT ==========")
        resident_id = self.ask_valid("Enter Resident ID to delete: ",
                                     self.valid_resident_id)
        if resident_id not in self.students:
            print("Resident not found.")
            return

        resident = self.students[resident_id]
        if resident.status == "Checked In":
            print("This resident is currently checked in.")
            print("Please check out the resident before deleting.")
            return

        confirm = self.ask("Are you sure you want to delete this resident? (yes/no): ")
        if confirm.lower() != "yes":
            print("Delete cancelled.")
            return

        rooms = copy.deepcopy(self.rooms)
        residents = copy.deepcopy(self.students)
        room_id = residents[resident_id].room_id
        if room_id is not None and room_id in rooms:
            if resident_id in rooms[room_id].students:
                rooms[room_id].students.remove(resident_id)
        del residents[resident_id]

        if self.commit(rooms, residents):
            print("Resident deleted successfully.")

    # -------------------- ROOM AVAILABILITY --------------------

    def check_availability(self):
        found = False
        print("\nAVAILABLE ROOMS")
        for room in sorted(self.rooms.values(), key=lambda item: item.room_id):
            if room.is_available():
                found = True
                print(f"Room {room.room_id} | {room.room_type} | "
                      f"Available beds: {room.available_beds()} | "
                      f"Monthly fee: Rs.{room.monthly_fee}")
        if not found:
            print("No available beds.")

    # -------------------- ALLOCATE ROOM --------------------

    def allocate_room(self):
        print("\n========== ROOM ALLOCATION ==========")
        resident_id = self.ask_valid("Enter Resident ID: ",
                                     self.valid_resident_id)
        if resident_id not in self.students:
            print("Resident not found.")
            return

        resident = self.students[resident_id]
        if resident.room_id is not None:
            print(f"Resident is already allocated to Room {resident.room_id}.")
            return

        available = {
            room_id: room for room_id, room in self.rooms.items()
            if room.is_available()
        }
        if not available:
            print("No rooms are currently available.")
            return

        print("\nAvailable Rooms")
        print("-" * 60)
        print(f"{'Room ID':<12}{'Room Type':<15}{'Capacity':<12}"
              f"{'Available':<12}{'Fee'}")
        for room_id, room in sorted(available.items()):
            print(f"{room_id:<12}{room.room_type:<15}{room.capacity:<12}"
                  f"{room.available_beds():<12}{room.monthly_fee}")

        room_id = self.ask_valid("Enter Room ID to assign: ",
                                 self.valid_room_id)
        if room_id not in available:
            print("Invalid room or no available bed in that room.")
            return

        rooms = copy.deepcopy(self.rooms)
        residents = copy.deepcopy(self.students)
        rooms[room_id].students.append(resident_id)
        residents[resident_id].room_id = room_id
        residents[resident_id].status = "Allocated"
        residents[resident_id].check_out_date = None

        if self.commit(rooms, residents):
            print("\nRoom successfully allocated.")
            print("Resident ID:", resident_id)
            print("Resident Name:", resident.name)
            print("Room ID:", room_id)
            print("Room Type:", rooms[room_id].room_type)
            print("Monthly Fee: Rs.", rooms[room_id].monthly_fee)

    # -------------------- CANCEL ALLOCATION --------------------

    def cancel_allocation(self):
        resident_id = self.ask_valid("Enter Resident ID: ",
                                     self.valid_resident_id)
        if resident_id not in self.students:
            print("Resident not found.")
            return

        resident = self.students[resident_id]
        if resident.room_id is None:
            print("No allocation found.")
            return
        if resident.status == "Checked In":
            print("Check out the resident first.")
            return

        rooms = copy.deepcopy(self.rooms)
        residents = copy.deepcopy(self.students)
        room_id = residents[resident_id].room_id
        rooms[room_id].students.remove(resident_id)
        residents[resident_id].room_id = None
        residents[resident_id].status = "Not Allocated"

        if self.commit(rooms, residents):
            print("Room allocation cancelled successfully.")

    # -------------------- CHECK IN --------------------

    def check_in(self):
        resident_id = self.ask_valid("Enter Resident ID: ",
                                     self.valid_resident_id)
        if resident_id not in self.students:
            print("Resident not found.")
            return
        if self.students[resident_id].status != "Allocated":
            print("Resident must be allocated before check-in.")
            return

        rooms = copy.deepcopy(self.rooms)
        residents = copy.deepcopy(self.students)
        resident = residents[resident_id]
        resident.status = "Checked In"
        resident.check_in_date = datetime.now().astimezone().isoformat(timespec="seconds")
        resident.check_out_date = None
        resident.stay_history.append({
            "room_id": resident.room_id,
            "check_in_date": resident.check_in_date,
            "check_out_date": None,
        })
        if self.commit(rooms, residents):
            checked_in_at = datetime.fromisoformat(resident.check_in_date)
            print("\nCheck-in completed successfully.")
            print("Resident ID:", resident_id)
            print("Resident Name:", resident.name)
            print("Room ID:", resident.room_id)
            print("Check-in Date:", checked_in_at.strftime("%d-%m-%Y"))
            print("Check-in Time:", checked_in_at.strftime("%I:%M:%S %p"))

    # -------------------- CHECK OUT --------------------

    def check_out(self):
        resident_id = self.ask_valid("Enter Resident ID: ",
                                     self.valid_resident_id)
        if resident_id not in self.students:
            print("Resident not found.")
            return
        if self.students[resident_id].status != "Checked In":
            print("Resident is not checked in.")
            return

        rooms = copy.deepcopy(self.rooms)
        residents = copy.deepcopy(self.students)
        resident = residents[resident_id]
        room_id = resident.room_id
        if room_id is not None and resident_id in rooms[room_id].students:
            rooms[room_id].students.remove(resident_id)

        resident.check_out_date = date.today().isoformat()
        if resident.stay_history:
            resident.stay_history[-1]["check_out_date"] = resident.check_out_date
        resident.room_id = None
        resident.status = "Checked Out"

        if self.commit(rooms, residents):
            print("Check-out completed successfully.")

    # -------------------- CALCULATE CHARGES --------------------

    def calculate_charges(self):
        food = self.get_number("Food charges: Rs.", float, 0)
        electricity = self.get_number("Electricity charges: Rs.", float, 0)
        maintenance = self.get_number("Maintenance charges: Rs.", float, 0)
        return money(Decimal(str(food)) + Decimal(str(electricity))
                     + Decimal(str(maintenance)))

    # -------------------- GENERATE BILL --------------------

    def generate_bill(self):
        resident_id = self.ask_valid("Enter Resident ID: ",
                                     self.valid_resident_id)
        if resident_id not in self.students:
            print("Resident not found.")
            return

        resident = self.students[resident_id]
        if resident.room_id is None:
            print("Resident has no allocated room.")
            return

        months = self.get_number("Enter number of months: ", int, 1)
        extra = self.calculate_charges()
        room_fee = money(
            Decimal(str(self.rooms[resident.room_id].monthly_fee)) * months
        )
        total = money(room_fee + extra)

        print("\nBILL DETAILS")
        print("Resident:", resident.name)
        print("Resident ID:", resident_id)
        print("Room ID:", resident.room_id)
        print("Room Fee:", room_fee)
        print("Additional Charges:", extra)
        print("Total Amount:", total)

        paid = money(self.get_number("Enter paid amount: Rs.", float, 0))
        if paid > total:
            print("Paid amount cannot exceed total.")
            return
        balance = money(total - paid)
        payment_status = "PAID" if balance == Decimal("0.00") else "PENDING"

        lines = [
            "PG HOSTEL BILL",
            "Resident: " + resident.name,
            "Resident ID: " + str(resident_id),
            "Room ID: " + str(resident.room_id),
            "Months: " + str(months),
            "Room Fee: Rs." + str(room_fee),
            "Additional Charges: Rs." + str(extra),
            "Total: Rs." + str(total),
            "Paid: Rs." + str(paid),
            "Balance: Rs." + str(balance),
            "Status: " + payment_status,
            "Date: " + date.today().isoformat(),
            "-" * 35,
        ]
        BILLS_DIR.mkdir(exist_ok=True)
        bill_file = BILLS_DIR / f"bill_{resident_id}.txt"
        with bill_file.open("a", encoding="utf-8") as file:
            file.write("\n".join(lines) + "\n")
        print("Bill saved successfully.")
        print("Payment status:", payment_status)
        print("Balance:", balance)

# -------------------- HOSTEL SUMMARY --------------------

    def hostel_summary(self):
        total_rooms = len(self.rooms)

        total_capacity = sum(
            room.capacity for room in self.rooms.values()
        )

        occupied = sum(
            len(room.students) for room in self.rooms.values()
        )

        allocated = sum(
            1 for resident in self.students.values()
            if resident.status == "Allocated"
        )

        checked_in = sum(
            1 for resident in self.students.values()
            if resident.status == "Checked In"
        )

        checked_out = sum(
            1 for resident in self.students.values()
            if resident.status == "Checked Out"
        )

        not_allocated = sum(
            1 for resident in self.students.values()
            if resident.status == "Not Allocated"
        )

        print("\n========== HOSTEL SUMMARY ==========")
        print("Total Rooms:", total_rooms)
        print("Total Bed Capacity:", total_capacity)
        print("Occupied Beds:", occupied)
        print("Available Beds:", total_capacity - occupied)

        print("\n---------- RESIDENT SUMMARY ----------")
        print("Registered Residents:", len(self.students))
        print("Allocated Residents:", allocated)
        print("Currently Checked-in Residents:", checked_in)
        print("Checked-out Residents:", checked_out)
        print("Not Allocated Residents:", not_allocated)


    # -------------------- SEARCH RESIDENT --------------------

    def search_student(self):
        resident_id = self.ask_valid("Enter Resident ID: ",
                                     self.valid_resident_id)
        if resident_id not in self.students:
            print("Resident not found.")
            return
        self.print_resident(self.students[resident_id])

    # -------------------- MAIN MENU --------------------

    def menu(self):
        actions = {
            "1": self.add_room,
            "2": self.view_rooms,
            "3": self.register_student,
            "4": self.view_students,
            "5": self.check_availability,
            "6": self.allocate_room,
            "7": self.cancel_allocation,
            "8": self.check_in,
            "9": self.check_out,
            "10": self.generate_bill,
            "11": self.hostel_summary,
            "12": self.search_student,
            "13": self.delete_resident,
        }

        while True:
            print("\n" + "=" * 42)
            print("       PG HOSTEL MANAGEMENT SYSTEM")
            print("=" * 42)
            print("1. Add Room")
            print("2. View Rooms")
            print("3. Register Resident")
            print("4. View Residents")
            print("5. Check Room Availability")
            print("6. Allocate Room")
            print("7. Cancel Allocation")
            print("8. Check-in")
            print("9. Check-out")
            print("10. Generate Bill")
            print("11. Hostel Summary")
            print("12. Search Resident")
            print("13. Delete Resident")
            print("14. Exit")

            choice = input("\nEnter your choice: ").strip()
            if choice == "14":
                print("Thank you for using the Hostel Management System.")
                break
            if choice not in actions:
                print("Invalid option. Please choose again.")
                continue
            if not self.load_ok:
                print("Database could not be loaded. Operations are blocked.")
                continue

            try:
                actions[choice]()
            except CancelOperation:
                print("\nOperation cancelled. Returning to the main menu.")
            except (ValueError, KeyError, OSError, RuntimeError,
                    InvalidOperation) as error:
                print("\nOperation failed:", error)
                print("Returning to the main menu.")


# -------------------- MAIN PROGRAM --------------------

if __name__ == "__main__":
    hostel = HostelManagement()
    hostel.menu()
