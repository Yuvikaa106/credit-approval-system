import pandas as pd
from celery import shared_task
from decimal import Decimal
from .models import Customer, Loan
from django.utils.dateparse import parse_date

@shared_task
def import_excel_data(customer_excel_path, loan_excel_path):
    # Import Customers
    customer_df = pd.read_excel(customer_excel_path)
    for _, row in customer_df.iterrows():
        # Convert fields as needed
        customer_id = int(row['customer_id'])
        # Avoid duplicates by checking customer_id existence
        customer, created = Customer.objects.update_or_create(
            customer_id=customer_id,
            defaults={
                'first_name': row['first_name'],
                'last_name': row['last_name'],
                'phone_number': str(row['phone_number']),
                'monthly_salary': Decimal(row['monthly_salary']),
                'approved_limit': Decimal(row['approved_limit']),
                'current_debt': Decimal(row['current_debt']),
                'age': int(row['age']),
            }
        )

    # Import Loans
    loan_df = pd.read_excel(loan_excel_path)
    for _, row in loan_df.iterrows():
        customer_id = int(row['customer_id'])
        try:
            customer = Customer.objects.get(customer_id=customer_id)
        except Customer.DoesNotExist:
            continue  # or log missing customer

        # Parse dates and decimals
        start_date = parse_date(str(row['start_date']))
        end_date = parse_date(str(row['end_date']))

        Loan.objects.update_or_create(
            loan_id=int(row['loan_id']),
            defaults={
                'customer': customer,
                'loan_amount': Decimal(row['loan_amount']),
                'tenure': int(row['tenure']),
                'interest_rate': Decimal(row['interest_rate']),
                'monthly_repayment': Decimal(row['monthly_repayment']),
                'emis_paid_on_time': int(row['emis_paid_on_time']),
                'start_date': start_date,
                'end_date': end_date,
            }
        )
    return "Import completed successfully."

