# ---------------------------------------------------------------
# seed_sec1.py
# Goal: fill the database with 3 example records for each Section 1 table.
# Run with:  python manage.py seed_sec1
# Rule applied: get_or_create = "find it, or create it", so no duplicates.
# All people, phones and addresses are FICTIONAL (test only).
# ---------------------------------------------------------------

from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

# We only READ the User model of the account app
from accounts.models import User
from sec1.models import (
    AcademicPeriod, University, Residence, Building, Floor, Flat,
    AccommodationType, Room, SharedFacility, Pricing, Student,
    Guarantor, Guarantees, Status, IncidentCategory, ComplaintType,
)

# Password of ALL the test users (change it if you want)
TEST_PASSWORD = "Test1234!"


def make_user(username, first, last, role):
    """Creates a user with a role, or returns it if it already exists."""
    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            "email": f"{username}@example.com",
            "first_name": first,
            "last_name": last,
            "role": role,
        },
    )
    if created:
        user.set_password(TEST_PASSWORD)   # saves the password HASHED
        user.save()
    return user


class Command(BaseCommand):
    help = "Fills Section 1 tables with 3 example records each."

    @transaction.atomic   # all or nothing: if one line fails, nothing is saved
    def handle(self, *args, **options):

        # ======================================================
        # 1) USERS (account app): 3 managers, 3 students, 1 officer
        # ======================================================
        m1 = make_user("manager1", "Oliver", "Bennett", User.Role.RESIDENCE_MANAGER)
        m2 = make_user("manager2", "Priya", "Shah", User.Role.RESIDENCE_MANAGER)
        m3 = make_user("manager3", "Daniel", "Hughes", User.Role.RESIDENCE_MANAGER)

        u1 = make_user("student1", "Sara", "Haddad", User.Role.STUDENT)
        u2 = make_user("student2", "Lucas", "Martin", User.Role.STUDENT)
        u3 = make_user("student3", "Emily", "Clark", User.Role.STUDENT)

        # Extra account to log in and test the Section 1 pages
        make_user("officer1", "Hannah", "Reed", User.Role.ACCOMMODATION_OFFICER)

        # ======================================================
        # 2) ACADEMIC PERIODS (3)
        # ======================================================
        AcademicPeriod.objects.get_or_create(
            label="2025/2026",
            defaults={"start_date": date(2025, 9, 1), "end_date": date(2026, 6, 30)})
        p2026, _ = AcademicPeriod.objects.get_or_create(
            label="2026/2027",
            defaults={"start_date": date(2026, 9, 1), "end_date": date(2027, 6, 30)})
        AcademicPeriod.objects.get_or_create(
            label="2027/2028",
            defaults={"start_date": date(2027, 9, 1), "end_date": date(2028, 6, 30)})

        # ======================================================
        # 3) UNIVERSITIES (3)
        # ======================================================
        ucl, _ = University.objects.get_or_create(
            name="University College London",
            defaults={"address": "Gower Street, London WC1E 6BT",
                      "website": "https://www.ucl.ac.uk"})
        kcl, _ = University.objects.get_or_create(
            name="King's College London",
            defaults={"address": "Strand, London WC2R 2LS",
                      "website": "https://www.kcl.ac.uk"})
        imp, _ = University.objects.get_or_create(
            name="Imperial College London",
            defaults={"address": "South Kensington Campus, London SW7 2AZ",
                      "website": "https://www.imperial.ac.uk"})

        # ======================================================
        # 4) RESIDENCES (3), each with one manager
        # ======================================================
        camden, _ = Residence.objects.get_or_create(
            code="RES001",
            defaults={"name": "Camden Court", "address": "12 Pratt Street, London",
                      "borough": "Camden", "postcode": "NW1 0AB",
                      "latitude": Decimal("51.539000"), "longitude": Decimal("-0.142600"),
                      "phone": "+44 20 7946 0101", "email": "camden@lsl.example.com",
                      "status": "Active", "manager": m1})
        greenwich, _ = Residence.objects.get_or_create(
            code="RES002",
            defaults={"name": "Greenwich Point", "address": "45 Trafalgar Road, London",
                      "borough": "Greenwich", "postcode": "SE10 9NN",
                      "latitude": Decimal("51.482600"), "longitude": Decimal("-0.007700"),
                      "phone": "+44 20 7946 0102", "email": "greenwich@lsl.example.com",
                      "status": "Active", "manager": m2})
        islington, _ = Residence.objects.get_or_create(
            code="RES003",
            defaults={"name": "Islington Green House", "address": "8 Upper Street, London",
                      "borough": "Islington", "postcode": "N1 8DU",
                      "latitude": None, "longitude": None,    # coordinates are optional
                      "phone": "+44 20 7946 0103", "email": "islington@lsl.example.com",
                      "status": "Active", "manager": m3})

        # ======================================================
        # 5) BUILDINGS (3), one per residence
        # ======================================================
        b_camden, _ = Building.objects.get_or_create(residence=camden, name="Building A")
        b_green, _ = Building.objects.get_or_create(residence=greenwich, name="Main Building")
        b_islin, _ = Building.objects.get_or_create(residence=islington, name="Main House")

        # ======================================================
        # 6) FLOORS (3)
        # ======================================================
        f_camden, _ = Floor.objects.get_or_create(building=b_camden, floor_number=1)
        f_green, _ = Floor.objects.get_or_create(building=b_green, floor_number=2)
        f_islin, _ = Floor.objects.get_or_create(building=b_islin, floor_number=0)  # 0 = ground floor

        # ======================================================
        # 7) FLATS (3), each one on a floor of the list above
        # ======================================================
        flat_101, _ = Flat.objects.get_or_create(floor=f_camden, flat_number="101")
        flat_201, _ = Flat.objects.get_or_create(floor=f_green, flat_number="201")
        Flat.objects.get_or_create(floor=f_islin, flat_number="G01")

        # ======================================================
        # 8) ACCOMMODATION TYPES (3)
        # ======================================================
        single, _ = AccommodationType.objects.get_or_create(
            label="Single room",
            defaults={"capacity": 1, "indicative_area": Decimal("12.50"),
                      "private_bathroom": False,
                      "included_services": "Wi-Fi, heating, water, electricity"})
        ensuite, _ = AccommodationType.objects.get_or_create(
            label="En-suite room",
            defaults={"capacity": 1, "indicative_area": Decimal("16.00"),
                      "private_bathroom": True,
                      "included_services": "Wi-Fi, heating, water, electricity, weekly cleaning"})
        studio, _ = AccommodationType.objects.get_or_create(
            label="Studio",
            defaults={"capacity": 2, "indicative_area": Decimal("24.00"),
                      "private_bathroom": True,
                      "included_services": "Wi-Fi, heating, kitchenette"})

        # ======================================================
        # 9) ROOMS (3)
        # Two rooms are inside a flat, one room has no flat (flat = NULL).
        # The flat is always on the SAME floor as the room (Room.clean rule).
        # ======================================================
        Room.objects.get_or_create(
            floor=f_camden, room_number="101-A",
            defaults={"floor_area": Decimal("12.50"), "furniture": "Bed, desk, wardrobe",
                      "accessibility": "Not wheelchair accessible",
                      "status": "Available", "accommodation_type": single, "flat": flat_101})
        Room.objects.get_or_create(
            floor=f_green, room_number="201-A",
            defaults={"floor_area": Decimal("13.00"), "furniture": "Bed, desk, wardrobe, bookshelf",
                      "accessibility": "Lift access",
                      "status": "Occupied", "accommodation_type": single, "flat": flat_201})
        Room.objects.get_or_create(
            floor=f_islin, room_number="G05",
            defaults={"floor_area": Decimal("24.00"), "furniture": "Double bed, desk, sofa, kitchenette",
                      "accessibility": "Wheelchair accessible",
                      "status": "Being prepared", "accommodation_type": studio, "flat": None})

        # ======================================================
        # 10) SHARED FACILITIES (3), types are from the form list
        # ======================================================
        SharedFacility.objects.get_or_create(
            residence=camden, name="Camden Study Room", defaults={"type": "Study room"})
        SharedFacility.objects.get_or_create(
            residence=greenwich, name="Greenwich Laundry Room", defaults={"type": "Laundry room"})
        SharedFacility.objects.get_or_create(
            residence=islington, name="Islington Lounge", defaults={"type": "Lounge"})

        # ======================================================
        # 11) PRICING (3)
        # Different residence + type, so no overlapping period (business rule).
        # ======================================================
        Pricing.objects.get_or_create(
            residence=camden, accommodation_type=single, start_date=date(2026, 9, 1),
            defaults={"rate": Decimal("210.00"), "rate_unit": "WEEK",
                      "end_date": date(2027, 8, 31), "bills_included": True,
                      "discount": Decimal("0"), "conditions": ""})
        Pricing.objects.get_or_create(
            residence=greenwich, accommodation_type=ensuite, start_date=date(2026, 9, 1),
            defaults={"rate": Decimal("245.00"), "rate_unit": "WEEK",
                      "end_date": date(2027, 8, 31), "bills_included": True,
                      "discount": Decimal("5.00"),
                      "conditions": "5% discount for stays of 40 weeks or more."})
        Pricing.objects.get_or_create(
            residence=islington, accommodation_type=studio, start_date=date(2026, 9, 1),
            defaults={"rate": Decimal("1250.00"), "rate_unit": "MONTH",
                      "end_date": date(2027, 8, 31), "bills_included": False,
                      "discount": Decimal("0"), "conditions": ""})

        # ======================================================
        # 12) STUDENTS (3), each linked to one Student user
        # ======================================================
        s1, _ = Student.objects.get_or_create(
            student_number="UCL2026001",
            defaults={"first_name": "Sara", "last_name": "Haddad", "email": u1.email,
                      "phone": "+44 7700 900101", "address": "14 Rue Didouche Mourad, Algiers",
                      "course": "Computer Science", "study_level": "Master",
                      "course_start_date": date(2027, 1, 18), "arrival_date": date(2027, 1, 10),
                      "emergency_contact_name": "Karim Haddad",
                      "emergency_contact_phone": "+44 7700 900201",
                      "university": ucl, "period": p2026, "user": u1})
        s2, _ = Student.objects.get_or_create(
            student_number="KCL2026014",
            defaults={"first_name": "Lucas", "last_name": "Martin", "email": u2.email,
                      "phone": "+44 7700 900102", "address": "22 Rue de la Paix, Lyon",
                      "course": "International Law", "study_level": "Bachelor",
                      "course_start_date": date(2027, 1, 18), "arrival_date": date(2027, 1, 12),
                      "emergency_contact_name": "Claire Martin",
                      "emergency_contact_phone": "+44 7700 900202",
                      "university": kcl, "period": p2026, "user": u2})
        s3, _ = Student.objects.get_or_create(
            student_number="IMP2026007",
            defaults={"first_name": "Emily", "last_name": "Clark", "email": u3.email,
                      "phone": "+44 7700 900103", "address": "5 Oak Road, Leeds",
                      "course": "Mechanical Engineering", "study_level": "PhD",
                      "course_start_date": date(2027, 1, 18), "arrival_date": date(2027, 1, 8),
                      "emergency_contact_name": "Robert Clark",
                      "emergency_contact_phone": "+44 7700 900203",
                      "university": imp, "period": p2026, "user": u3})

        # ======================================================
        # 13) GUARANTORS (3)
        # ======================================================
        g1, _ = Guarantor.objects.get_or_create(
            first_name="Karim", last_name="Haddad",
            defaults={"address": "14 Rue Didouche Mourad, Algiers",
                      "phone": "+44 7700 900201", "email": "karim.haddad@example.com"})
        g2, _ = Guarantor.objects.get_or_create(
            first_name="Claire", last_name="Martin",
            defaults={"address": "22 Rue de la Paix, Lyon",
                      "phone": "+44 7700 900202", "email": "claire.martin@example.com"})
        g3, _ = Guarantor.objects.get_or_create(
            first_name="Robert", last_name="Clark",
            defaults={"address": "5 Oak Road, Leeds",
                      "phone": "+44 7700 900203", "email": "robert.clark@example.com"})

        # ======================================================
        # 14) GUARANTEES (3): the link student - guarantor.
        # Composite key, so we check with exists() before create().
        # ======================================================
        for student, guarantor, relation, verification in [
            (s1, g1, "Father", "Verified"),
            (s2, g2, "Mother", "Pending"),
            (s3, g3, "Father", "Information requested"),
        ]:
            if not Guarantees.objects.filter(student=student, guarantor=guarantor).exists():
                Guarantees.objects.create(
                    student=student, guarantor=guarantor,
                    relationship=relation, verification_status=verification)

        # ======================================================
        # 15) STATUSES (3), 16) INCIDENT CATEGORIES (3), 17) COMPLAINT TYPES (3)
        # ======================================================
        for category, label in [
            ("Application", "Under review"),
            ("Application", "Accepted"),
            ("Maintenance", "In progress"),
        ]:
            Status.objects.get_or_create(category=category, label=label)

        for label in ["Plumbing", "Electricity", "Heating"]:
            IncidentCategory.objects.get_or_create(label=label)

        for label in ["Noise", "Cleanliness", "Security"]:
            ComplaintType.objects.get_or_create(label=label)

        self.stdout.write(self.style.SUCCESS("Section 1 example data created."))