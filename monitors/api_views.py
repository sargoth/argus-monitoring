from django.db.models.functions import Lower
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import SessionAuthentication
from monitors.models import Monitor
from monitors.pagination import MonitorPagination
from monitors.serializers import MonitorSerializer


class MonitorAPIView(generics.ListAPIView):
    serializer_class = MonitorSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [SessionAuthentication]
    pagination_class = MonitorPagination

    def get_queryset(self):
        return Monitor.objects.filter(owner=self.request.user).order_by(Lower("name"), "pk")


class MonitorDetailAPIView(generics.RetrieveAPIView):
    serializer_class = MonitorSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [SessionAuthentication]

    def get_queryset(self):
        return Monitor.objects.filter(owner=self.request.user)
