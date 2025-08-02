import os
from django.core.management.base import BaseCommand
import pandas as pd
from credit.models import Customer  # Adjust if your model or app name differs

class Command(BaseCommand):
    help = 'Import customers from Excel'

    def handle(self, *args, **kwargs):
        data_path = '/code/DATA/customer_data.xlsx'  # Docker path for your DATA folder

        self.stdout.write(f"Loading customers from: {data_path}")

        try:
            df = pd.read_excel(data_path)
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f"File not found at {data_path}"))
            return
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Failed to read Excel file: {e}"))
            return

        for _, row in df.iterrows():
            Customer.objects.update_or_create(
                customer_id=row['Customer ID'],  # exact header name from Excel
                defaults={
                    'first_name': row['First Name'],
                    'last_name': row['Last Name'],
                    'age': row['Age'],
                    'phone_number': row['Phone Number'],
                    'monthly_salary': row['Monthly Salary'],
                    'approved_limit': row['Approved Limit'],
                    'current_debt': 0,  # default value
                }
            )

        self.stdout.write(self.style.SUCCESS('Customer import complete.'))
