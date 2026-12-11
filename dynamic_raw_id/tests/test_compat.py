from __future__ import annotations

from typing import Any

from django.contrib import admin
from django.contrib.auth.models import Permission

from dynamic_raw_id.admin import DynamicRawIDMixin
from dynamic_raw_id.widgets import DynamicRawIDWidget


def test_mixin_combines_with_mixins_repeated_before_model_admin() -> None:
    """
    A project mixin that bundles DynamicRawIDMixin with other mixins can be
    followed by one of those mixins again, ahead of ModelAdmin.
    """

    class ActionsMixin:
        pass

    class ProjectAdminMixin(DynamicRawIDMixin, ActionsMixin):
        pass

    class ProjectAdmin(ProjectAdminMixin, ActionsMixin, admin.ModelAdmin):
        pass

    assert issubclass(ProjectAdmin, DynamicRawIDMixin)


def test_widget_renders_for_a_model_missing_from_the_admin_site(db: Any) -> None:
    """ContentType has no admin, so there is no changelist to look it up in."""
    rel = Permission._meta.get_field("content_type").remote_field  # noqa: SLF001
    html = DynamicRawIDWidget(rel, admin.site).render("content_type", None, {"id": "id_ct"})
    assert 'name="content_type"' in html
