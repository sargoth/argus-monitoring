from django.contrib import admin

from status_pages.models import StatusPage


@admin.register(StatusPage)
class StatusPageAdmin(admin.ModelAdmin):
    list_display = ["name", "owner", "slug", "is_published", "created_at", "updated_at"]
    list_filter = ["is_published", "created_at"]
    list_select_related = ["owner"]
    search_fields = ["name", "slug", "owner__username"]

    def get_readonly_fields(self, request, obj=None):
        return [f.name for f in [*self.model._meta.many_to_many, *self.model._meta.fields]]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
