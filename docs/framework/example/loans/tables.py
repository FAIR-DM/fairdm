import django_tables2 as tables

from .models import Loan


class LoanTable(tables.Table):
    class Meta:
        model = Loan
        fields = ["sample", "borrower", "status", "requested"]
        order_by = "-requested"
