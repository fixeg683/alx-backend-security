from rest_framework import serializers
from .models import RequestLog, BlockedIP

class RequestLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = RequestLog
        fields = ['ip_address', 'timestamp', 'path', 'method', 'country', 'city']

class BlockedIPSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlockedIP
        fields = ['ip_address', 'reason', 'created_at']