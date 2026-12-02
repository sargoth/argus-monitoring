from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse, reverse_lazy
from django.views.generic.detail import DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.views.generic.list import ListView

from maintenance.forms import MaintenanceWindowForm
from maintenance.models import MaintenanceWindow


class MaintenanceWindowListView(LoginRequiredMixin, ListView):
    model = MaintenanceWindow
    template_name = "maintenance/maintenance_window_list.html"
    context_object_name = "maintenance_windows"
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset().filter(
            owner=self.request.user
        ).prefetch_related("monitors")

        return queryset


class MaintenanceWindowDetailView(LoginRequiredMixin, DetailView):
    model = MaintenanceWindow
    template_name = "maintenance/maintenance_window_detail.html"
    context_object_name = "maintenance_window"

    def get_queryset(self):
        queryset = super().get_queryset().filter(
            owner=self.request.user
        ).prefetch_related("monitors")

        return queryset


class MaintenanceWindowCreateView(LoginRequiredMixin, CreateView):
    model = MaintenanceWindow
    form_class = MaintenanceWindowForm
    template_name = "maintenance/maintenance_window_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user

        return kwargs

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        final_url = reverse("maintenance_windows:detail_maintenance_window", kwargs={"pk": self.object.pk})
        return final_url


class MaintenanceWindowUpdateView(LoginRequiredMixin, UpdateView):
    model = MaintenanceWindow
    form_class = MaintenanceWindowForm
    template_name = "maintenance/maintenance_window_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user

        return kwargs

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.filter(owner=self.request.user)

    def get_success_url(self):
        final_url = reverse("maintenance_windows:detail_maintenance_window", kwargs={"pk": self.object.pk})
        return final_url


class MaintenanceWindowDeleteView(LoginRequiredMixin, DeleteView):
    model = MaintenanceWindow
    template_name = "maintenance/maintenance_window_delete.html"
    context_object_name = "maintenance_window"
    success_url = reverse_lazy("maintenance_windows:list_maintenance_windows")

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.filter(owner=self.request.user)
