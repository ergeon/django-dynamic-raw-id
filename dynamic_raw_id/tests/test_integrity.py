"""
Test the basic integrity of the app. We can't test the Javascript side
and all those fancy popups, but we can load an admin view and check that
dynamic_raw_id was successfully loaded and displays items properly.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from django.contrib import admin
from django.contrib.auth.models import User
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from pytest_django.asserts import assertContains, assertNotContains

from dynamic_raw_id.tests.testapp.models import (
    CharPrimaryKeyModel,
    IntPrimaryKeyModel,
    ModelToTest,
    UUIDPrimaryKeyModel,
)

if TYPE_CHECKING:
    from django.test import Client


@pytest.fixture()
def staff_user(db: Any) -> User:
    """Staff user with no additional permissions."""
    user = User.objects.create_user("staff", "", "staff")
    user.is_staff = True
    user.save()
    return user


@pytest.fixture()
def sample_obj(db: Any) -> dict[str, Any]:
    """
    Create a bit of sample data we can use to assign.
    """
    user1 = User.objects.create_superuser("jon", "jon@example.com", "")
    user2 = User.objects.create_superuser("jim", "jim@example.com", "")
    char = CharPrimaryKeyModel.objects.create(chr="helloworld")
    num = IntPrimaryKeyModel.objects.create(num=12345)
    uuid = UUIDPrimaryKeyModel.objects.create(
        uuid="9a10987b-51ba-472f-9dfe-175286e2258a"
    )

    obj = ModelToTest.objects.create(
        rawid_fk=user1,
        rawid_fk_limited=user1,
        dynamic_raw_id_fk=user1,
        dynamic_raw_id_fk_limited=user1,
        dynamic_raw_id_fk_int_pk=num,
        dynamic_raw_id_fk_char_pk=char,
        dynamic_raw_id_fk_uuid_pk=uuid,
    )
    obj.rawid_many.add(user1, user2)
    obj.dynamic_raw_id_many.add(user1, user2)

    return obj


def get_labelview_url(multi: bool = False) -> str:
    """
    Create a URL to the JSON view that creates the dynamic labels.
    """ ""
    name = multi and "dynamic_raw_id_multi_label" or "dynamic_raw_id_label"
    return reverse(
        f"dynamic_raw_id:{name}",
        kwargs={"app_name": "testapp", "model_name": "modeltotest"},
    )


def test_changelist_integrity(admin_client: Client, sample_obj: Any) -> None:
    """
    The `DynamicRawIDFilter` is hooked up in the right filter bar of the
    testapp changelist view.
    """
    list_url = reverse("admin:testapp_modeltotest_changelist")
    response = admin_client.get(list_url, follow=True)
    assert response.status_code == 200
    assertContains(response, "dynamic_raw_id-related-lookup")


def test_change_integrity(admin_client: Client, sample_obj: Any) -> None:
    """
    The `DynamicRawIDFilter` buttons are displayed next to the FK Widget.
    """
    list_url = reverse("admin:testapp_modeltotest_change", args=(sample_obj.pk,))
    response = admin_client.get(list_url, follow=True)
    assert response.status_code == 200
    assertContains(response, "dynamic_raw_id-clear-field")
    assertContains(response, "dynamic_raw_id-related-lookup")


def test_labelview_unauthed(client: Client, sample_obj: Any) -> None:
    """
    Label view required authentication and a staff account
    """
    response = client.get(get_labelview_url(), follow=True)
    assert response.status_code == 404


def test_labelview_no_permission(
    client: Client, staff_user: User, sample_obj: Any
) -> None:
    """
    Valid Label view request is denied if user has no change permisson for the app.
    """
    client.login(username="staff", password="staff")  # noqa: S106 Hardcoded password
    response = client.get(
        get_labelview_url(multi=True), {"id": sample_obj.pk}, follow=True
    )
    assert response.status_code == 403


@pytest.mark.parametrize("multi", [False, True])
def test_labelview_model_admin_grants_view(
    client: Client,
    staff_user: User,
    sample_obj: Any,
    monkeypatch: pytest.MonkeyPatch,
    multi: bool,
) -> None:
    """
    The ModelAdmin decides view access, so a staff user it admits gets the label
    without holding the Django view permission.
    """
    monkeypatch.setattr(
        admin.site._registry[ModelToTest],
        "has_view_permission",
        lambda request, obj=None: request.user.is_staff,
    )
    client.force_login(staff_user)
    response = client.get(get_labelview_url(multi=multi), {"id": sample_obj.pk})
    assert response.status_code == 200


@pytest.mark.parametrize("multi", [False, True])
@pytest.mark.parametrize("hidden_by", ["get_queryset", "has_view_permission"])
def test_labelview_hides_rows_the_model_admin_hides(
    admin_client: Client,
    sample_obj: Any,
    monkeypatch: pytest.MonkeyPatch,
    hidden_by: str,
    multi: bool,
) -> None:
    """
    A row the ModelAdmin leaves out of its queryset, or refuses per object, is
    answered like a missing one. Other rows keep their label.
    """
    hidden = ModelToTest.objects.create(
        rawid_fk=sample_obj.rawid_fk,
        rawid_fk_limited=sample_obj.rawid_fk_limited,
        dynamic_raw_id_fk=sample_obj.dynamic_raw_id_fk,
        dynamic_raw_id_fk_limited=sample_obj.dynamic_raw_id_fk_limited,
        dynamic_raw_id_fk_int_pk=sample_obj.dynamic_raw_id_fk_int_pk,
        dynamic_raw_id_fk_char_pk=sample_obj.dynamic_raw_id_fk_char_pk,
        dynamic_raw_id_fk_uuid_pk=sample_obj.dynamic_raw_id_fk_uuid_pk,
    )
    replacement = {
        "get_queryset": lambda request: ModelToTest.objects.exclude(pk=hidden.pk),
        "has_view_permission": lambda request, obj=None: obj != hidden,
    }[hidden_by]
    monkeypatch.setattr(admin.site._registry[ModelToTest], hidden_by, replacement)

    def get_label(ids: str) -> Any:
        return admin_client.get(get_labelview_url(multi=multi), {"id": ids})

    def change_url(obj: Any) -> str:
        return reverse("admin:testapp_modeltotest_change", args=[obj.pk])

    assertContains(get_label(str(sample_obj.pk)), change_url(sample_obj))

    refused = get_label(str(hidden.pk))
    missing = get_label("123456")
    assert (refused.status_code, refused.content) == (
        missing.status_code,
        missing.content,
    )
    if multi:
        response = get_label(f"{sample_obj.pk},{hidden.pk}")
        assertContains(response, change_url(sample_obj))
        assertNotContains(response, change_url(hidden))


def test_labelview_missing_row_of_another_model(
    admin_client: Client, sample_obj: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """
    A proxy's ModelAdmin may return its parent model's rows, whose `DoesNotExist`
    the proxy's own doesn't cover.
    """
    monkeypatch.setattr(
        admin.site._registry[ModelToTest],
        "get_queryset",
        lambda request: User.objects.none(),
    )
    response = admin_client.get(get_labelview_url(), {"id": sample_obj.pk})
    assert response.status_code == 400


@pytest.mark.parametrize("multi", [False, True])
def test_labelview_skips_changelist_prefetches(
    admin_client: Client,
    sample_obj: Any,
    monkeypatch: pytest.MonkeyPatch,
    django_assert_num_queries: Any,
    multi: bool,
) -> None:
    """
    Prefetches the ModelAdmin adds for its changelist don't run for a label.
    """
    url = get_labelview_url(multi=multi)
    with CaptureQueriesContext(connection) as plain:
        admin_client.get(url, {"id": sample_obj.pk})

    monkeypatch.setattr(
        admin.site._registry[ModelToTest],
        "get_queryset",
        lambda request: ModelToTest.objects.prefetch_related("rawid_many"),
    )
    with django_assert_num_queries(len(plain)):
        admin_client.get(url, {"id": sample_obj.pk})


def test_labelview(admin_client: Client, sample_obj: Any) -> None:
    """
    Call the labelview directly (what usually an Ajax JS call would do)
    and check for proper response.
    """
    response = admin_client.get(get_labelview_url(), {"id": sample_obj.pk}, follow=True)
    assert response.status_code == 200


def test_multi_labelview(admin_client: Client, sample_obj: Any) -> None:
    """
    Call the labelview directly (what usually an Ajax JS call would do)
    and check for proper response. Exect a multi response.
    """
    response = admin_client.get(
        get_labelview_url(multi=True), {"id": sample_obj.pk}, follow=True
    )
    assert response.status_code == 200


def test_invalid_id(admin_client: Client) -> None:
    """
    Test label view with where model primary key is invalid.
    """
    response = admin_client.get(get_labelview_url(), {"id": "wrong"}, follow=True)
    assert response.status_code == 400


def test_id_does_not_exist(admin_client: Client) -> None:
    """
    Test label view with where a model primary key does not exist.
    """
    response = admin_client.get(get_labelview_url(), {"id": "123456"}, follow=True)
    assert response.status_code == 400


def test_no_id(admin_client: Client) -> None:
    """
    Test label view with no ID given.
    """
    response = admin_client.get(get_labelview_url(), follow=True)
    assert response.status_code == 400


def test_invalid_appname(admin_client: Client) -> None:
    """
    Test label view with invalid app/model name.
    """
    url = get_labelview_url().replace("testapp", "foobar")
    response = admin_client.get(url, {"id": "123456"}, follow=True)
    assert response.status_code == 400
