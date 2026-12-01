from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse, reverse_lazy
from django.views.generic.detail import DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView

from django.views.generic.list import ListView

from status_pages.forms import StatusPageForm
from status_pages.models import StatusPage


class StatusPageListView(LoginRequiredMixin, ListView):
    model = StatusPage
    template_name = "status_pages/status_page_list.html"
    context_object_name = "status_pages"
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset().filter(
            owner=self.request.user
        ).prefetch_related("monitors")

        return queryset


class StatusPageDetailView(LoginRequiredMixin, DetailView):
    model = StatusPage
    template_name = "status_pages/status_page_detail.html"
    context_object_name = "status_page"

    def get_queryset(self):
        queryset = super().get_queryset().filter(
            owner=self.request.user
        ).prefetch_related("monitors")

        return queryset


class StatusPageCreateView(LoginRequiredMixin, CreateView):
    model = StatusPage
    form_class = StatusPageForm
    template_name = "status_pages/status_page_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user

        return kwargs

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        final_url = reverse("status_pages:detail_status_page", kwargs={"pk": self.object.pk})
        return final_url


class StatusPageUpdateView(LoginRequiredMixin, UpdateView):
    model = StatusPage
    form_class = StatusPageForm
    template_name = "status_pages/status_page_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user

        return kwargs

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.filter(owner=self.request.user)

    def get_success_url(self):
        final_url = reverse("status_pages:detail_status_page", kwargs={"pk": self.object.pk})
        return final_url


class StatusPageDeleteView(LoginRequiredMixin, DeleteView):
    model = StatusPage
    template_name = "status_pages/status_page_confirm_delete.html"
    context_object_name = "status_page"
    success_url = reverse_lazy("status_pages:list_status_pages")

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.filter(owner=self.request.user)


class PublicStatusPageDetailView(DetailView):
    model = StatusPage
    template_name = "status_pages/public_status_page.html"
    context_object_name = "status_page"
    slug_field = "slug"

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.filter(is_published=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["public_monitors"] = self.object.monitors.filter(owner_id=self.object.owner_id)
        return context
