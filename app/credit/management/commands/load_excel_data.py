import os
import pandas as pd
from django.core.management.base import BaseCommand
from credit.models import Customer, Loan
from django.conf import settings


class Command(BaseCommand):
    help = 'Load customer and loan data from Excel files'

    def handle(self, *args, **kwargs):
        data_folder = os.path.join(settings.BASE_DIR, 'data')

        # Load Customers
        customer_file = os.path.join(data_folder, 'customer_data.xlsx')
        self.stdout.write(f"Loading customers from {customer_file}...")
        customer_df = pd.read_excel(customer_file)

        # Clear existing Customer data (optional)
        Customer.objects.all().delete()

        for _, row in customer_df.iterrows():
            Customer.objects.create(
                first_name=row['First Name'],
                last_name=row['Last Name'],
                phone_number=str(row['Phone Number']),
                monthly_salary=row['Monthly Salary'],
                approved_limit=row['Approved Limit'],
                current_debt=0,  # No current debt in Excel, set to 0
                age=row['Age'],
            )
        self.stdout.write(self.style.SUCCESS('Customers loaded successfully.'))

        # Load Loans
        loan_file = os.path.join(data_folder, 'loan_data.xlsx')
        self.stdout.write(f"Loading loans from {loan_file}...")
        loan_df = pd.read_excel(loan_file)

        # Clear existing Loan data (optional)
        Loan.objects.all().delete()

        for _, row in loan_df.iterrows():
            # Get or create Customer to avoid missing references:
            customer, created = Customer.objects.get_or_create(
                pk=row['Customer ID'],
                defaults={
                    'first_name': 'Unknown',
                    'last_name': 'Unknown',
                    'phone_number': '',
                    'monthly_salary': 0,
                    'approved_limit': 0,
                    'current_debt': 0,
                    'age': 0,
                }
            )
            if created:
                self.stdout.write(self.style.WARNING(f"Created placeholder Customer {row['Customer ID']}"))

            start_date = row['Date of Approval']
            end_date = row['End Date']

            # Convert to Python date if needed
            if hasattr(start_date, 'date'):
                start_date = start_date.date()
            if hasattr(end_date, 'date'):
                end_date = end_date.date()

            try:
                Loan.objects.create(
                    loan_id=row['Loan ID'],
                    customer=customer,
                    loan_amount=row['Loan Amount'],
                    tenure=row['Tenure'],
                    interest_rate=row['Interest Rate'],
                    monthly_repayment=row['Monthly payment'],
                    emis_paid_on_time=row['EMIs paid on Time'],
                    start_date=start_date,
                    end_date=end_date,
                )
            except Exception as e:
                self.stdout.write(self.style.WARNING(f"Could not create loan {row['Loan ID']}: {str(e)}"))

        self.stdout.write(self.style.SUCCESS('Loans loaded successfully.'))
