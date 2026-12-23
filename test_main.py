
"""Unit tests for the PG Hostel Management System."""

import contextlib
import io
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch
import json
import main


class BaseTestCase(unittest.TestCase):
    """Common setup for all hostel management tests."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.base_path = Path(self.temp_dir.name)

        self.data_file_patcher = patch.object(
            main, "DATA_FILE", self.base_path / "hostel_data.txt"
        )
        self.bills_dir_patcher = patch.object(
            main, "BILLS_DIR", self.base_path / "bills"
        )

        self.data_file_patcher.start()
        self.bills_dir_patcher.start()

        self.addCleanup(self.data_file_patcher.stop)
        self.addCleanup(self.bills_dir_patcher.stop)
        self.addCleanup(self.temp_dir.cleanup)

        with contextlib.redirect_stdout(io.StringIO()):
            self.manager = main.HostelManagement()

    def add_test_resident(self, resident_id=101):
        """Create a resident directly for testing."""

        resident = main.Student(
            resident_id,
            "Ramana",
            "9876543210",
            23,
            "Male",
            "Anakapalli",
            "9876543211",
            "Student"
        )

        self.manager.students[resident_id] = resident
        return resident

    def add_allocated_resident(self, resident_id=101, room_id=111):
        """Create a resident with an allocated room."""

        resident = self.add_test_resident(resident_id)

        resident.room_id = room_id
        resident.status = "Allocated"

        self.manager.rooms[room_id].students.append(resident_id)

        return resident


# --------------------------------------------------
# MONEY TESTS
# --------------------------------------------------

class MoneyTests(unittest.TestCase):

    def test_money_rounds_to_two_decimal_places(self):
        self.assertEqual(main.money("100.567"), Decimal("100.57"))

    def test_money_accepts_zero(self):
        self.assertEqual(main.money(0), Decimal("0.00"))

    def test_money_rejects_negative_amount(self):
        with self.assertRaises(ValueError):
            main.money(-100)

    def test_money_rejects_invalid_amount(self):
        with self.assertRaises(Exception):
            main.money("invalid")


# --------------------------------------------------
# VALIDATION TESTS
# --------------------------------------------------

class ValidationTests(unittest.TestCase):

    def test_resident_id_accepts_positive_integer(self):
        self.assertEqual(
            main.HostelManagement.valid_resident_id("123"), 123
        )

    def test_resident_id_rejects_letters(self):
        with self.assertRaises(ValueError):
            main.HostelManagement.valid_resident_id("ABC")

    def test_resident_id_rejects_zero(self):
        with self.assertRaises(ValueError):
            main.HostelManagement.valid_resident_id("0")

    def test_room_id_accepts_positive_integer(self):
        self.assertEqual(
            main.HostelManagement.valid_room_id("333"), 333
        )

    def test_room_id_rejects_negative_number(self):
        with self.assertRaises(ValueError):
            main.HostelManagement.valid_room_id("-111")

    def test_valid_name_accepts_letters(self):
        self.assertEqual(
            main.HostelManagement.valid_name("Ramana Komati"),
            "Ramana Komati"
        )

    def test_valid_name_rejects_numbers(self):
        with self.assertRaises(ValueError):
            main.HostelManagement.valid_name("Ramana123")

    def test_valid_phone_accepts_indian_number(self):
        self.assertEqual(
            main.HostelManagement.valid_phone("9876543210"),
            "9876543210"
        )

    def test_valid_phone_rejects_invalid_number(self):
        with self.assertRaises(ValueError):
            main.HostelManagement.valid_phone("123456")

    def test_valid_gender_converts_to_title_case(self):
        self.assertEqual(
            main.HostelManagement.valid_gender("male"), "Male"
        )

    def test_valid_gender_rejects_invalid_value(self):
        with self.assertRaises(ValueError):
            main.HostelManagement.valid_gender("Unknown")

    def test_valid_resident_type(self):
        self.assertEqual(
            main.HostelManagement.valid_resident_type("1"),
            "Student"
        )

    def test_valid_room_type(self):
        self.assertEqual(
            main.HostelManagement.valid_room_type("3"),
            "Triple"
        )

    def test_valid_text_rejects_empty_value(self):
        with self.assertRaises(ValueError):
            main.HostelManagement.valid_text("", "Address")


# --------------------------------------------------
# PERSON AND ROOM TESTS
# --------------------------------------------------

class PersonAndRoomTests(unittest.TestCase):

    def test_student_inherits_person(self):
        resident = main.Student(
            101, "Ramana", "9876543210", 23,
            "Male", "Anakapalli", "9876543211", "Student"
        )

        self.assertIsInstance(resident, main.Person)

    def test_student_default_status(self):
        resident = main.Student(
            101, "Ramana", "9876543210", 23,
            "Male", "Anakapalli", "9876543211", "Student"
        )

        self.assertEqual(resident.status, "Not Allocated")
        self.assertIsNone(resident.room_id)

    def test_room_capacity(self):
        room = main.Room(111, "Single")
        self.assertEqual(room.capacity, 1)

    def test_room_monthly_fee(self):
        room = main.Room(222, "Double")
        self.assertEqual(room.monthly_fee, 6000)

    def test_room_available_beds(self):
        room = main.Room(777, "Triple")
        self.assertEqual(room.available_beds(), 3)

    def test_room_is_available(self):
        room = main.Room(111, "Single")
        self.assertTrue(room.is_available())

    def test_room_rejects_invalid_type(self):
        with self.assertRaises(ValueError):
            main.Room(111, "Invalid")


# --------------------------------------------------
# ROOM MANAGEMENT TESTS
# --------------------------------------------------

class RoomManagementTests(BaseTestCase):

    def test_default_rooms_created(self):
        self.assertEqual(len(self.manager.rooms), 10)

    def test_default_rooms_saved_to_file(self):
        self.assertTrue(main.DATA_FILE.exists())

    def test_add_room_saves_new_room(self):
        with patch("builtins.input", side_effect=["1234", "3"]):
            with contextlib.redirect_stdout(io.StringIO()):
                self.manager.add_room()

        self.assertIn(1234, self.manager.rooms)
        self.assertEqual(self.manager.rooms[1234].room_type, "Triple")

        self.assertTrue(main.DATA_FILE.exists())

    def test_add_room_rejects_duplicate_id(self):
        with patch("builtins.input", side_effect=["111", "1234", "3"]):
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.manager.add_room()

        self.assertIn(1234, self.manager.rooms)
        self.assertIn("already exists", output.getvalue().lower())

    def test_view_rooms_displays_room_details(self):
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            self.manager.view_rooms()

        self.assertIn("Room ID", output.getvalue())
        self.assertIn("Single", output.getvalue())

    def test_check_availability_displays_available_rooms(self):
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            self.manager.check_availability()

        self.assertIn("AVAILABLE ROOMS", output.getvalue())


# --------------------------------------------------
# RESIDENT REGISTRATION TESTS
# --------------------------------------------------

class ResidentTests(BaseTestCase):

    def test_register_resident(self):
        inputs = [
            "101",
            "Ramana",
            "9876543210",
            "23",
            "Male",
            "Anakapalli",
            "1",
            "9876543211"
        ]

        with patch("builtins.input", side_effect=inputs):
            with contextlib.redirect_stdout(io.StringIO()):
                self.manager.register_student()

        self.assertIn(101, self.manager.students)
        self.assertEqual(
            self.manager.students[101].name, "Ramana"
        )
        self.assertTrue(main.DATA_FILE.exists())

    def test_view_residents(self):
        self.add_test_resident()

        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            self.manager.view_students()

        self.assertIn("Ramana", output.getvalue())

    def test_view_residents_when_empty(self):
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            self.manager.view_students()

        self.assertIn(
            "No residents registered.", output.getvalue()
        )

    def test_search_existing_resident(self):
        self.add_test_resident()

        with patch("builtins.input", return_value="101"):
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                self.manager.search_student()

        self.assertIn("Ramana", output.getvalue())

    def test_search_non_existing_resident(self):
        with patch("builtins.input", return_value="999"):
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                self.manager.search_student()

        self.assertIn("Resident not found.", output.getvalue())


# --------------------------------------------------
# ROOM ALLOCATION TESTS
# --------------------------------------------------

class AllocationTests(BaseTestCase):

    def test_allocate_room_successfully(self):
        self.add_test_resident()

        with patch(
            "builtins.input", side_effect=["101", "111"]
        ):
            with contextlib.redirect_stdout(io.StringIO()):
                self.manager.allocate_room()

        resident = self.manager.students[101]

        self.assertEqual(resident.room_id, 111)
        self.assertEqual(resident.status, "Allocated")
        self.assertIn(101, self.manager.rooms[111].students)

    def test_allocate_room_for_missing_resident(self):
        with patch("builtins.input", return_value="999"):
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                self.manager.allocate_room()

        self.assertIn("Resident not found.", output.getvalue())

    def test_prevent_duplicate_allocation(self):
        self.add_allocated_resident()

        with patch("builtins.input", return_value="101"):
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                self.manager.allocate_room()

        self.assertIn(
            "already allocated", output.getvalue()
        )

    def test_allocate_invalid_room(self):
        self.add_test_resident()

        with patch(
            "builtins.input", side_effect=["101", "12345"]
        ):
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                self.manager.allocate_room()

        self.assertIsNone(self.manager.students[101].room_id)

        self.assertIn(
            "Invalid room or no available bed",
            output.getvalue()
        )

    def test_cancel_allocation(self):
        self.add_allocated_resident()

        with patch("builtins.input", return_value="101"):
            with contextlib.redirect_stdout(io.StringIO()):
                self.manager.cancel_allocation()

        self.assertIsNone(self.manager.students[101].room_id)
        self.assertEqual(
            self.manager.students[101].status, "Not Allocated"
        )
        self.assertNotIn(101, self.manager.rooms[111].students)


# --------------------------------------------------
# CHECK-IN AND CHECK-OUT TESTS
# --------------------------------------------------

class CheckInOutTests(BaseTestCase):

    def test_check_in_successfully(self):
        self.add_allocated_resident()

        with patch("builtins.input", return_value="101"):
            with contextlib.redirect_stdout(io.StringIO()):
                self.manager.check_in()

        resident = self.manager.students[101]

        self.assertEqual(resident.status, "Checked In")
        self.assertIsNotNone(resident.check_in_date)
        self.assertEqual(len(resident.stay_history), 1)

    def test_check_in_unallocated_resident(self):
        self.add_test_resident()

        with patch("builtins.input", return_value="101"):
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                self.manager.check_in()

        self.assertIn(
            "must be allocated", output.getvalue()
        )

    def test_check_out_successfully(self):
        self.add_allocated_resident()

        with patch("builtins.input", return_value="101"):
            with contextlib.redirect_stdout(io.StringIO()):
                self.manager.check_in()

        with patch("builtins.input", return_value="101"):
            with contextlib.redirect_stdout(io.StringIO()):
                self.manager.check_out()

        resident = self.manager.students[101]

        self.assertEqual(resident.status, "Checked Out")
        self.assertIsNone(resident.room_id)
        self.assertIsNotNone(resident.check_out_date)
        self.assertNotIn(101, self.manager.rooms[111].students)

    def test_check_out_without_check_in(self):
        self.add_allocated_resident()

        with patch("builtins.input", return_value="101"):
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                self.manager.check_out()

        self.assertIn(
            "not checked in", output.getvalue()
        )


# --------------------------------------------------
# DELETE RESIDENT TESTS
# --------------------------------------------------

class DeleteResidentTests(BaseTestCase):

    def test_delete_resident_successfully(self):
        self.add_test_resident()

        with patch(
            "builtins.input", side_effect=["101", "yes"]
        ):
            with contextlib.redirect_stdout(io.StringIO()):
                self.manager.delete_resident()

        self.assertNotIn(101, self.manager.students)

    def test_delete_allocated_resident(self):
        self.add_allocated_resident()

        with patch(
            "builtins.input", side_effect=["101", "yes"]
        ):
            with contextlib.redirect_stdout(io.StringIO()):
                self.manager.delete_resident()

        self.assertNotIn(101, self.manager.students)
        self.assertNotIn(101, self.manager.rooms[111].students)

    def test_prevent_deleting_checked_in_resident(self):
        self.add_allocated_resident()

        with patch("builtins.input", return_value="101"):
            with contextlib.redirect_stdout(io.StringIO()):
                self.manager.check_in()

        with patch("builtins.input", return_value="101"):
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                self.manager.delete_resident()

        self.assertIn(101, self.manager.students)
        self.assertIn(
            "currently checked in", output.getvalue()
        )

    def test_cancel_resident_deletion(self):
        self.add_test_resident()

        with patch(
            "builtins.input", side_effect=["101", "no"]
        ):
            with contextlib.redirect_stdout(io.StringIO()):
                self.manager.delete_resident()

        self.assertIn(101, self.manager.students)


# --------------------------------------------------
# BILLING TESTS
# --------------------------------------------------

class BillingTests(BaseTestCase):

    def test_calculate_charges(self):
        with patch(
            "builtins.input",
            side_effect=["100", "200", "300"]
        ):
            with contextlib.redirect_stdout(io.StringIO()):
                total = self.manager.calculate_charges()

        self.assertEqual(total, Decimal("600.00"))

    def test_generate_bill_successfully(self):
        self.add_allocated_resident()

        inputs = [
            "101",   # Resident ID
            "2",     # Months
            "100",   # Food
            "200",   # Electricity
            "300",   # Maintenance
            "1000"   # Paid amount
        ]

        with patch("builtins.input", side_effect=inputs):
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                self.manager.generate_bill()

        bill_file = main.BILLS_DIR / "bill_101.txt"

        self.assertTrue(bill_file.exists())
        self.assertIn(
            "PG HOSTEL BILL",
            bill_file.read_text(encoding="utf-8")
        )
        self.assertIn(
            "PENDING", bill_file.read_text(encoding="utf-8")
        )

    def test_generate_bill_without_allocation(self):
        self.add_test_resident()

        with patch("builtins.input", return_value="101"):
            output = io.StringIO()

            with contextlib.redirect_stdout(output):
                self.manager.generate_bill()

        self.assertIn(
            "has no allocated room", output.getvalue()
        )

    def test_generate_fully_paid_bill(self):
        self.add_allocated_resident()

        inputs = [
            "101",
            "1",
            "0",
            "0",
            "0",
            "8000"
        ]

        with patch("builtins.input", side_effect=inputs):
            with contextlib.redirect_stdout(io.StringIO()):
                self.manager.generate_bill()

        bill_file = main.BILLS_DIR / "bill_101.txt"

        self.assertIn(
            "PAID", bill_file.read_text(encoding="utf-8")
        )


# --------------------------------------------------
# HOSTEL SUMMARY TESTS
# --------------------------------------------------

class SummaryTests(BaseTestCase):

    def test_hostel_summary(self):
        self.add_test_resident()

        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            self.manager.hostel_summary()

        self.assertIn("Total Rooms: 10", output.getvalue())
        self.assertIn(
            "Registered Residents: 1", output.getvalue()
        )

    def test_summary_after_room_allocation(self):
        self.add_allocated_resident()

        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            self.manager.hostel_summary()

        self.assertIn(
            "Allocated Residents: 1", output.getvalue()
        )


# --------------------------------------------------
# FILE HANDLING TESTS
# --------------------------------------------------

class FileHandlingTests(BaseTestCase):

    def test_save_data_creates_json_file(self):
        self.manager.save_data()

        self.assertTrue(main.DATA_FILE.exists())

        with main.DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        self.assertIn("rooms", data)
        self.assertIn("students", data)

    def test_load_saved_data(self):
        self.add_test_resident()

        self.manager.save_data()

        with contextlib.redirect_stdout(io.StringIO()):
            new_manager = main.HostelManagement()

        self.assertIn(101, new_manager.students)
        self.assertEqual(
            new_manager.students[101].name, "Ramana"
        )

    def test_commit_saves_changes(self):
        rooms = self.manager.rooms.copy()

        rooms[333] = main.Room(333, "Triple")

        result = self.manager.commit(
            rooms, self.manager.students.copy()
        )

        self.assertTrue(result)
        self.assertIn(333, self.manager.rooms)

    def test_commit_restores_data_when_save_fails(self):
        old_rooms = self.manager.rooms

        with patch.object(
            self.manager,
            "save_data",
            side_effect=OSError("Disk error")
        ):
            with self.assertRaises(OSError):
                self.manager.commit({}, {})

        self.assertIs(self.manager.rooms, old_rooms)

    def test_corrupted_json_sets_load_error(self):
        main.DATA_FILE.write_text(
            "{invalid json",
            encoding="utf-8"
        )

        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            manager = main.HostelManagement()

        self.assertFalse(manager.load_ok)
        self.assertIn(
            "Database loading failed", output.getvalue()
        )

    def test_save_blocked_when_database_not_loaded(self):
        self.manager.load_ok = False

        with self.assertRaises(RuntimeError):
            self.manager.save_data()
    def test_load_rejects_numeric_resident_name(self):
        data = {
            "rooms": {},
            "students": {
                "77": {
                    "name": 764,
                    "phone": "9704564321",
                    "age": 21,
                    "gender": "Male",
                    "address": "Gajuwaka",
                    "emergency_contact": "7896573215",
                    "resident_type": "Student",
                    "room_id": None,
                    "status": "Not Allocated"
                }
            }
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            data_file = Path(temp_dir) / "hostel_data.txt"

            data_file.write_text(
                json.dumps(data),
                encoding="utf-8"
            )

            with patch.object(main, "DATA_FILE", data_file):
                with contextlib.redirect_stdout(io.StringIO()):
                    manager = main.HostelManagement()

            self.assertFalse(manager.load_ok)

# --------------------------------------------------
# INPUT HELPER TESTS
# --------------------------------------------------

class InputHelperTests(unittest.TestCase):

    def test_ask_back_raises_cancel_operation(self):
        with patch("builtins.input", return_value="back"):
            with self.assertRaises(main.CancelOperation):
                main.HostelManagement.ask("Enter value: ")

    def test_get_number_accepts_valid_integer(self):
        with patch("builtins.input", return_value="25"):
            result = main.HostelManagement.get_number(
                "Enter age: ", int, 1
            )

        self.assertEqual(result, 25)

    def test_get_number_retries_invalid_input(self):
        with patch(
            "builtins.input", side_effect=["abc", "25"]
        ):
            with contextlib.redirect_stdout(io.StringIO()):
                result = main.HostelManagement.get_number(
                    "Enter age: ", int, 1
                )

        self.assertEqual(result, 25)


# --------------------------------------------------
# RUN ALL TESTS
# --------------------------------------------------

if __name__ == "__main__":
    unittest.main()
