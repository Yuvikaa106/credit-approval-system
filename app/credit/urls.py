from django.urls import path
from .views import (
    CustomerRegisterView,
    EligibilityCheckView,
    LoanCreateView,
    LoanDetailView,
    CustomerLoanListView,
)

urlpatterns = [
    path('register/', CustomerRegisterView.as_view(), name='customer-register'),
    path('check-eligibility/', EligibilityCheckView.as_view(), name='check-eligibility'),
    path('create-loan/', LoanCreateView.as_view(), name='create-loan'),
    path('view-loan/<int:loan_id>/', LoanDetailView.as_view(), name='view-loan'),
    path('view-loans/<int:customer_id>/', CustomerLoanListView.as_view(), name='customer-loans'),
]
