from django.test import TestCase
from django.contrib.auth.models import Group


class GroupPermissionTests(TestCase):
    def setUp(self) -> None:
        self.operators = Group.objects.get(name="Monitoring Operators")
        self.auditors = Group.objects.get(name="Monitoring Auditors")

    def test_monitoring_operators_permissions(self):
        operator_permissions = set(self.operators.permissions.values_list(
            "content_type__app_label", "codename"
        ))
        expected_permissions = {
            ('incidents', 'view_incident'), ('status_pages', 'view_statuspage'), ('monitors', 'change_tag'),
            ('monitors', 'view_monitor'), ('monitors', 'view_monitorcheck'), ('monitors', 'view_tag'),
            ('monitors', 'add_monitor'), ('maintenance', 'view_maintenancewindow'), ('monitors', 'change_monitor'),
            ('monitors', 'add_tag')
        }
        self.assertEqual(operator_permissions, expected_permissions)

    def test_monitoring_auditors_permissions(self):
        auditor_permissions = set(self.auditors.permissions.values_list(
            "content_type__app_label", "codename"
        ))
        expected_permissions = {
            ('incidents', 'view_incident'), ('maintenance', 'view_maintenancewindow'), ('monitors', 'view_monitor'),
            ('monitors', 'view_monitorcheck'), ('monitors', 'view_tag'), ('status_pages', 'view_statuspage')
        }
        self.assertEqual(auditor_permissions, expected_permissions)
