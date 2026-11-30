from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic.detail import DetailView

from django.views.generic.list import ListView

from incidents.models import Incident


class IncidentListView(LoginRequiredMixin, ListView):
    model = Incident
    template_name = "incidents/incident_list.html"
    context_object_name = "incidents"
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset().filter(
            monitor__owner=self.request.user
        ).select_related("monitor")
        status = self.request.GET.get("status")

        if status == "ongoing":
            queryset = queryset.filter(resolved_at__isnull=True)
        elif status == "resolved":
            queryset = queryset.filter(resolved_at__isnull=False)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        status = self.request.GET.get("status")

        if status == "ongoing":
            context["selected_status"] = "ongoing"
        elif status == "resolved":
            context["selected_status"] = "resolved"
        else:
            context["selected_status"] = "all"

        return context


class IncidentDetailView(LoginRequiredMixin, DetailView):
    model = Incident
    template_name = "incidents/incident_detail.html"
    context_object_name = "incident"

    def get_queryset(self):
        queryset = super().get_queryset().filter(
            monitor__owner=self.request.user
        ).select_related("monitor")

        return queryset
