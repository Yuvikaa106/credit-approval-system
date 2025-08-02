from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from credit.models import Customer, Loan
from decimal import Decimal
from datetime import date, timedelta

class CreditSystemTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.customer = Customer.objects.create(
            first_name="Test",
            last_name="User",
            age=30,
            phone_number="9876543210",
            monthly_salary=Decimal("50000.00"),
            approved_limit=Decimal("1800000.00"),
            current_debt=Decimal("0.00"),
        )
        self.loan = Loan.objects.create(
            customer=self.customer,
            loan_amount=Decimal("120000.00"),
            tenure=12,
            interest_rate=Decimal("12.00"),
            monthly_repayment=Decimal("10654.42"),
            emis_paid_on_time=6,
            start_date=date.today() - timedelta(days=180),
            end_date=date.today() + timedelta(days=180),
        )

    def test_customer_registration(self):
        url = reverse('customer-register')
        data = {
            "first_name": "Alice",
            "last_name": "Smith",
            "age": 28,
            "phone_number": "9876500002",
            "monthly_income": "40000.00"
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('customer_id', response.data)
        self.assertEqual(response.data['first_name'], "Alice")

    def test_eligibility_check(self):
        url = reverse('check-eligibility')
        data = {
            "customer_id": self.customer.customer_id,
            "loan_amount": "50000.00",
            "interest_rate": "13.00",
            "tenure": 6
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('approval', response.data)
        self.assertIn('monthly_installment', response.data)

    def test_create_loan_approved(self):
        url = reverse('create-loan')
        data = {
            "customer_id": self.customer.customer_id,
            "loan_amount": "10000.00",
            "interest_rate": "13.00",
            "tenure": 6,
            "start_date": str(date.today()),
            "end_date": str(date.today() + timedelta(days=180))
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['loan_approved'])
        self.assertIsNotNone(response.data['loan_id'])

    def test_create_loan_reject_over_limit(self):
        url = reverse('create-loan')
        data = {
            "customer_id": self.customer.customer_id,
            "loan_amount": "99999999.00",
            "interest_rate": "11.00",
            "tenure": 6,
            "start_date": str(date.today()),
            "end_date": str(date.today() + timedelta(days=180))
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['loan_approved'])

    def test_loan_detail_view(self):
        url = reverse('view-loan', args=[self.loan.loan_id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['loan_id'], self.loan.loan_id)
        self.assertIn('repayments_left', response.data)

    def test_customer_loans_list(self):
        url = reverse('customer-loans', args=[self.customer.customer_id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)

