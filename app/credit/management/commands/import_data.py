from django.core.management.base import BaseCommand
from credit.tasks import import_excel_data

class Command(BaseCommand):
    help = "Imports customer and loan data from Excel files asynchronously"

    def add_arguments(self, parser):
        parser.add_argument('customer_excel', type=str, help='Path to customer_data.xlsx')
        parser.add_argument('loan_excel', type=str, help='Path to loan_data.xlsx')

    def handle(self, *args, **options):
        customer_path = options['customer_excel']
        loan_path = options['loan_excel']

        result = import_excel_data.delay(customer_path, loan_path)
        self.stdout.write(self.style.SUCCESS(f"Import task started: {result.id}"))
