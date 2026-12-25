from rest_framework import serializers

from fairdm.api.serializers import RecordListSerializer, RecordReferenceField

from .models import Loan


class LoanSerializer(serializers.ModelSerializer):
    """A loan, with the sample and the borrower named as the rest of the API names records."""

    url = serializers.HyperlinkedIdentityField(view_name="api:loan-detail")
    sample = RecordReferenceField(read_only=True)
    borrower = RecordReferenceField(read_only=True)

    class Meta:
        model = Loan
        fields = ["url", "id", "sample", "borrower", "purpose", "status", "requested"]
        list_serializer_class = RecordListSerializer
