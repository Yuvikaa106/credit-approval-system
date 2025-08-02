from decimal import Decimal, ROUND_HALF_UP
from rest_framework import serializers
from .models import Customer, Loan
from django.utils.timezone import now


class CustomerRegisterSerializer(serializers.ModelSerializer):
    monthly_income = serializers.DecimalField(max_digits=10, decimal_places=2, write_only=True)

    class Meta:
        model = Customer
        fields = ['first_name', 'last_name', 'age', 'phone_number', 'monthly_income']

    def create(self, validated_data):
        monthly_income = validated_data.pop('monthly_income')
        validated_data['monthly_salary'] = monthly_income
        validated_data['approved_limit'] = monthly_income * Decimal('36')
        validated_data['current_debt'] = Decimal('0')
        return super().create(validated_data)


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = [
            'customer_id',
            'first_name',
            'last_name',
            'age',
            'phone_number',
            'monthly_salary',
            'approved_limit',
            'current_debt',
        ]


class EligibilityCheckSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
    loan_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    interest_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    tenure = serializers.IntegerField()

    def validate(self, attrs):
        customer_id = attrs['customer_id']
        loan_amount = attrs['loan_amount']
        interest_rate = attrs['interest_rate']
        tenure = attrs['tenure']

        try:
            customer = Customer.objects.get(customer_id=customer_id)
        except Customer.DoesNotExist:
            raise serializers.ValidationError("Customer does not exist.")

        current_loans = Loan.objects.filter(customer=customer, end_date__gte=now().date())
        sum_current_loans_amount = sum(loan.loan_amount for loan in current_loans)

        if sum_current_loans_amount > customer.approved_limit:
            credit_score = 0
            approval = False
        else:
            past_loans = Loan.objects.filter(customer=customer).exclude(end_date__gt=now().date())
            total_past_loans = past_loans.count()
            if total_past_loans > 0:
                on_time_loans = past_loans.filter(emis_paid_on_time__gte=0).count()
                paid_ratio = on_time_loans / total_past_loans
            else:
                paid_ratio = 1
            score_paid_on_time = round(paid_ratio * 20)

            score_num_loans = min(total_past_loans * 2, 10)

            this_year = now().year
            active_this_year = Loan.objects.filter(customer=customer, start_date__year=this_year).count()
            score_loan_activity = 10 if active_this_year > 0 else 0

            loan_volume_ratio = sum_current_loans_amount / customer.approved_limit if customer.approved_limit else 1
            score_loan_volume = max(0, int((1 - loan_volume_ratio) * 20))

            total_monthly_installments = sum(loan.monthly_repayment for loan in current_loans)
            if total_monthly_installments > Decimal('0.5') * customer.monthly_salary:
                approval = False
            else:
                approval = True

            credit_score = score_paid_on_time + score_num_loans + score_loan_activity + score_loan_volume
            credit_score = min(credit_score, 100)

        if credit_score > 50:
            approve = True
        elif 30 < credit_score <= 50:
            approve = (interest_rate > Decimal('12'))
        elif 10 < credit_score <= 30:
            approve = (interest_rate > Decimal('16'))
        else:
            approve = False

        corrected_interest_rate = None
        if approve:
            if credit_score > 50:
                min_allowed_rate = Decimal('0')
            elif 30 < credit_score <= 50:
                min_allowed_rate = Decimal('12.00')
            elif 10 < credit_score <= 30:
                min_allowed_rate = Decimal('16.00')
            else:
                min_allowed_rate = None

            if min_allowed_rate is not None and interest_rate < min_allowed_rate:
                corrected_interest_rate = min_allowed_rate
            else:
                corrected_interest_rate = interest_rate
        else:
            corrected_interest_rate = None

        monthly_installment = None
        message = ""
        if approve:
            principal = loan_amount
            annual_rate = (corrected_interest_rate or interest_rate) / Decimal('100')
            monthly_rate = annual_rate / Decimal('12')
            try:
                emi = (
                    principal * monthly_rate * ((1 + monthly_rate) ** tenure)
                ) / (((1 + monthly_rate) ** tenure) - 1)
                monthly_installment = emi.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                message = "Loan approved based on credit score and eligibility."
            except Exception:
                monthly_installment = None
                message = "Error calculating EMI."
        else:
            message = "Loan not approved based on credit score and eligibility."

        attrs.update({
            'approval': approve,
            'credit_score': credit_score,
            'corrected_interest_rate': corrected_interest_rate,
            'monthly_installment': monthly_installment,
            'message': message,
            'tenure': tenure,
            'interest_rate': interest_rate,
        })

        return attrs


class LoanCreateSerializer(serializers.ModelSerializer):
    customer_id = serializers.IntegerField(write_only=True)
    interest_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    tenure = serializers.IntegerField()

    class Meta:
        model = Loan
        fields = [
            'customer_id',
            'loan_amount',
            'interest_rate',
            'tenure',
            'monthly_repayment',
            'emis_paid_on_time',
            'start_date',
            'end_date',
        ]
        read_only_fields = ['monthly_repayment', 'emis_paid_on_time']

    def validate(self, attrs):
        customer_id = attrs['customer_id']
        loan_amount = attrs['loan_amount']
        interest_rate = attrs['interest_rate']
        tenure = attrs['tenure']

        try:
            customer = Customer.objects.get(customer_id=customer_id)
        except Customer.DoesNotExist:
            raise serializers.ValidationError("Customer does not exist.")

        current_loans = Loan.objects.filter(customer=customer, end_date__gte=now().date())
        sum_current_loans_amount = sum(loan.loan_amount for loan in current_loans)

        if sum_current_loans_amount + loan_amount > customer.approved_limit:
            raise serializers.ValidationError("Loan amount plus current loans exceeds approved limit.")

        total_monthly_installments = sum(loan.monthly_repayment for loan in current_loans)
        if total_monthly_installments > Decimal('0.5') * customer.monthly_salary:
            raise serializers.ValidationError("Total EMIs exceed 50% of customer's monthly salary.")

        if tenure <= 0:
            raise serializers.ValidationError("Tenure must be positive.")
        if interest_rate <= 0:
            raise serializers.ValidationError("Interest rate must be positive.")

        return attrs

    def create(self, validated_data):
        customer_id = validated_data.pop('customer_id')
        customer = Customer.objects.get(customer_id=customer_id)
        loan_amount = validated_data['loan_amount']
        interest_rate = validated_data['interest_rate']
        tenure = validated_data['tenure']
        principal = loan_amount
        annual_rate = interest_rate / Decimal('100')
        monthly_rate = annual_rate / Decimal('12')
        try:
            emi = (
                principal * monthly_rate * ((1 + monthly_rate) ** tenure)
            ) / (((1 + monthly_rate) ** tenure) - 1)
            emi = emi.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        except Exception:
            emi = Decimal('0.00')
        validated_data['monthly_repayment'] = emi
        validated_data['emis_paid_on_time'] = 0
        loan = Loan.objects.create(customer=customer, **validated_data)
        customer.current_debt += loan_amount
        customer.save()
        return loan


class LoanDetailSerializer(serializers.ModelSerializer):
    customer = CustomerSerializer()
    repayments_left = serializers.SerializerMethodField()

    class Meta:
        model = Loan
        fields = [
            'loan_id',
            'customer',
            'loan_amount',
            'tenure',
            'interest_rate',
            'monthly_repayment',
            'emis_paid_on_time',
            'start_date',
            'end_date',
            'repayments_left',
        ]

    def get_repayments_left(self, obj):
        # Calculate remaining installments
        left = obj.tenure - obj.emis_paid_on_time
        return max(left, 0)
