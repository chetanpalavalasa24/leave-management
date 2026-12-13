import os

from app import create_app, db
from app.models import Employee

app = create_app()


def seed_database():

    users = [
        {
            "full_name": "System Admin",
            "email": os.getenv("ADMIN_EMAIL", "admin@gmail.com"),
            "password": os.getenv("ADMIN_PASSWORD", "admin@123"),
            "role": "Admin"
        },
        {
            "full_name": "Demo Employee",
            "email": "employee@gmail.com",
            "password": os.getenv("EMPLOYEE_PASSWORD", "employee@123"),
            "role": "Employee"
        }
    ]

    with app.app_context():

        for user_data in users:

            existing_user = Employee.query.filter_by(
                email=user_data["email"]
            ).first()

            if existing_user:
                existing_user.full_name = user_data["full_name"]
                existing_user.role = user_data["role"]
                existing_user.is_active = True
                existing_user.set_password(user_data["password"])
                print(
                    f"User already exists: {user_data['email']}"
                )
                continue

            employee = Employee(
                full_name=user_data["full_name"],
                email=user_data["email"],
                role=user_data["role"],
                is_active=True
            )

            employee.set_password(
                user_data["password"]
            )

            db.session.add(employee)

        db.session.commit()

        print("Database seeding completed successfully.")


if __name__ == "__main__":
    seed_database()