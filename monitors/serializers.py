from rest_framework import serializers

from monitors.models import Monitor


class MonitorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Monitor
        fields = ["id", "name", "url", "status", "is_enabled", "created_at", "updated_at"]
        read_only_fields = ["id", "name", "url", "status", "is_enabled", "created_at", "updated_at"]
