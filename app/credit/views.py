from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from .serializers import (
    CustomerRegisterSerializer,
    CustomerSerializer,
    EligibilityCheckSerializer,
    LoanCreateSerializer,
    LoanDetailSerializer,
)
from .models import Customer, Loan


class CustomerRegisterView(APIView):
    def post(self, request):
        serializer = CustomerRegisterSerializer(data=request.data)
        if serializer.is_valid():
            customer = serializer.save()
            return Response(CustomerSerializer(customer).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EligibilityCheckView(APIView):
    def post(self, request):
        serializer = EligibilityCheckSerializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.validated_data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoanCreateView(APIView):
    def post(self, request):
        serializer = LoanCreateSerializer(data=request.data)
        if serializer.is_valid():
            loan = serializer.save()
            return Response({
                "loan_id": loan.loan_id,
                "customer_id": loan.customer.customer_id,
                "loan_approved": True,
                "message": "Loan approved successfully",
                "monthly_installment": str(loan.monthly_repayment),
            }, status=status.HTTP_201_CREATED)

        return Response({
            "loan_id": None,
            "customer_id": request.data.get('customer_id', None),
            "loan_approved": False,
            "message": serializer.errors,
            "monthly_installment": None,
        }, status=status.HTTP_400_BAD_REQUEST)


class LoanDetailView(generics.RetrieveAPIView):
    queryset = Loan.objects.all()
    serializer_class = LoanDetailSerializer
    lookup_field = 'loan_id'


class CustomerLoanListView(generics.ListAPIView):
    serializer_class = LoanDetailSerializer

    def get_queryset(self):
        customer_id = self.kwargs['customer_id']
        return Loan.objects.filter(customer_id=customer_id)
