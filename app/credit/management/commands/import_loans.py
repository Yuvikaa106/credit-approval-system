import os
from django.core.management.base import BaseCommand
import pandas as pd
from credit.models import Loan, Customer  # Adjust if needed

class Command(BaseCommand):
    help = 'Import loans from Excel'

    def handle(self, *args, **kwargs):
        data_path = '/code/DATA/loan_data.xlsx'  # Docker path

        self.stdout.write(f"Loading loans from: {data_path}")

        try:
            df = pd.read_excel(data_path)
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f"File not found at: {data_path}"))
            return
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Failed to read Excel file: {e}"))
            return

        for _, row in df.iterrows():
            customer_id = row['Customer ID']  # EXACT Excel header

            try:
                customer = Customer.objects.get(customer_id=customer_id)
            except Customer.DoesNotExist:
                self.stdout.write(self.style.WARNING(
                    f"Skipping loan with Loan ID {row['Loan ID']}: Customer ID {customer_id} does not exist."
                ))
                continue

            Loan.objects.update_or_create(
                loan_id=row['Loan ID'],  # exact Excel header
                defaults={
                    'customer': customer,
                    'loan_amount': row['Loan Amount'],
                    'tenure': row['Tenure'],
                    'interest_rate': row['Interest Rate'],
                    'monthly_repayment': row['Monthly payment'],  # note exact header case
                    'emis_paid_on_time': row['EMIs paid on Time'],
                    'start_date': row['Date of Approval'],
                    'end_date': row['End Date'],
                }
            )

        self.stdout.write(self.style.SUCCESS('Loan import complete.'))
