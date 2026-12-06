from rest_framework import serializers
from .models import QueryHistory


class PropertyRecordSerializer(serializers.Serializer):
    year = serializers.IntegerField(min_value=2000, max_value=2100)
    area = serializers.CharField(max_length=100, allow_blank=False, trim_whitespace=True)
    avgPrice = serializers.FloatField(min_value=0)
    demand = serializers.FloatField(min_value=0, max_value=100)
    avgSize = serializers.FloatField(min_value=0)
    transactions = serializers.IntegerField(min_value=0)

    def validate_avgPrice(self, value):
        if value <= 0:
            raise serializers.ValidationError("Must be greater than zero.")
        return value

    def validate_avgSize(self, value):
        if value <= 0:
            raise serializers.ValidationError("Must be greater than zero.")
        return value


class ChatHistoryMessageSerializer(serializers.Serializer):
    text = serializers.CharField(max_length=10000, trim_whitespace=True)
    isUser = serializers.BooleanField()


class ChatRequestSerializer(serializers.Serializer):
    message = serializers.CharField(max_length=4000, trim_whitespace=True)
    dataset = PropertyRecordSerializer(many=True, min_length=1, max_length=2000)
    history = ChatHistoryMessageSerializer(many=True, required=False, max_length=12)

    def validate_message(self, value):
        if not value:
            raise serializers.ValidationError("This field may not be blank.")
        return value


class QueryHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = QueryHistory
        fields = '__all__'