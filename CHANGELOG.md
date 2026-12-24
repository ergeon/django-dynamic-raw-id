# Changelog

## v4.8 (2026-12-24)

- The label view reads rows through the ModelAdmin's `get_queryset` and checks
  `has_view_permission` on each, so it no longer shows the label of a row the
  admin hides. A hidden row is answered like a missing one.
  The queryset's prefetches are dropped, since a label doesn't need them.

## v4.7 (2026-12-11)

- The label view leaves view access to the ModelAdmin's `has_view_permission`,
  so admins that grant it without Django permissions get labels again.
- `DynamicRawIDMixin` is a plain mixin again, so it no longer forces an MRO
  conflict on admins that repeat a mixin before `ModelAdmin`.
- The widget renders without a lookup URL when the related model has no
  changelist in the admin site, instead of raising `NoReverseMatch`.

## v4.6 (2026-10-15)

- Django 5.2 compatibility and tests.
- Require Python 3.12+ (drop 3.9, 3.10, 3.11).
- Require Django 5.2+.

## v4.5 (2025-03-24)

- Merge upstream/main into main – Synchronize fork with latest upstream changes
- Updated package to support Python >=3.9,<3.13 and Django >=3.2,<5.2
- Fixed Union type notation for Python 3.9 compatibility
- Removed Python 3.8 support

## v4.4 (2024-11-23)

- Django 5.1 compatibility and tests.
- Empty filter form field after submission. https://github.com/lincolnloop/django-dynamic-raw-id/issues/109

## v4.3 (2024-06-28)

- Clear Button fixes.
- Better unittests.

## v4.2 (2024-06-18)

- Fix Multi Widgets which was showing multiple commas after save. #103

## v4.1 (2024-05-20)

- Overall code cleanup.
- Refactored tests. Now full test coverage.

## v4.0 (2024-04-21)

- Django 4.2 compatibility and tests.
- Django 5.0 compatibility and tests.
- Requires Python 3.8 or up.
- Switch package management to Poetry.

## v3.1 (2022-12-31)

- Fix compatibility issues with multiple admin sites

## v3.0 (2022-03-20)

- Django 4.0 compatibility and tests.
- Requires Django 3.2 or up.
- Requires Python 3.7 or up.
- _Note:_ You may now need to change the order and put the dynamic-raw-id
  include before the generic admin include. See Readme for details.

## v2.8 (2020-12-02)

- Django 3.1 compatibility and tests.

## v2.7 (2020-05-02)

- Django 3.0 compatibility and tests.

## v2.6 (2019-06-21)

- BACKWARDS INCOMPATIBLE: Dropped support for Django <1.11.
- BACKWARDS INCOMPATIBLE: Dropped support for Python 3.4.
- Django 2.2 compatibility and tests.
- General code cleanup.
- Pipenv support for local development.
- Some visual fixes around icons and alignment.

## v2.5 (2018-12-09)

- Django 2.1 compatibility and tests.

## v2.4 (2018-04-09)

- Fixes missing icons in Admin views.
- Fixes missing JS handling when using a custom /admin/ url.

## v2.3 (2018-01-18)

- BACKWARDS INCOMPATIBLE: Renamed the project to `django-dynamic-raw-id`.
  to reflect what it's actually doing.
- Fixed glass lookup icon in Django 1.10 and below.
- Specific ordering of media asset loading.

## v1.2 (2018-01-17)

- Multiple fixes and enhancements.
- Full Selenium based testsuite.
- Django 2.0 and Python 3 compatibility.
- pipenv support.
