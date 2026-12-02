from django.contrib import admin

from maintenance.models import MaintenanceWindow


@admin.register(MaintenanceWindow)
class MaintenanceWindowAdmin(admin.ModelAdmin):
    list_display = ["name", "owner", "starts_at", "ends_at", "created_at"]
    list_filter = ["starts_at", "ends_at"]
    list_select_related = ["owner"]
    search_fields = ["name", "owner__username"]
    ordering = ["-starts_at"]

    def get_readonly_fields(self, request, obj=None):
        return [f.name for f in [*self.model._meta.many_to_many, *self.model._meta.fields]]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
