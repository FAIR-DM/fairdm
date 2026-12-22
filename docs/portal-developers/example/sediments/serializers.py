from rest_framework import serializers

from fairdm.api.serializers import BaseMeasurementSerializer

from .models import GrainSizeMeasurement


class GrainSizeMeasurementSerializer(BaseMeasurementSerializer):
    result = serializers.CharField(source="__str__", read_only=True)

    class Meta(BaseMeasurementSerializer.Meta):
        model = GrainSizeMeasurement
        fields = [
            *BaseMeasurementSerializer.Meta.fields,
            "method",
            "value",
            "uncertainty",
            "result",
        ]
