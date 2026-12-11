# Changelog

## v1.9.0 - December 11, 2026

### Added

- **Infinite scrolling for Glue choice widgets.**
  `search_and_select` and `multi_search_and_select` widgets (and their
  shared `dropdown_widget.js` helper) now load additional choice pages as the
  dropdown scrolls near the bottom via `django-glue` 1.7.0's
  `loadMoreChoices()`, `hasMoreChoices`, and `isLoadingMoreChoices` for both
  unfiltered and searched lists.

### Changed

- **Python 3.12+, Django 6.1.4, and `django-glue` 1.7.0.**
  - Upgraded the minimum supported Python version to `3.12+` across
    `.github/workflows/ci.yml`, `pyproject.toml`, and the SCSS customization
    guide.
  - Updated pinned dependencies to `django==6.1.4` and `django-glue==1.7.0`.

## v1.8.1 - December 1, 2026

### Fixed

- **Production `InvalidTemplateLibrary` crash when `pytest` is not installed.**
  Moved `django_spire/core/templatetags/tests/` to `django_spire/core/tests/test_templatetags/`
  and replaced `pytest.raises` in `test_django_spire_glue.py` with `self.assertRaises` so
  Django's template-tag loader no longer imports test modules (or dev-only `pytest`) when
  initializing the template engine in production.

## v1.8.0 - November 30, 2026

### Added

- **`TabsComponent` & `Tab` (`django_spire.core.components`) and `spireTabs` URL syncing.**
  - `TabsComponent` hosts lazy `component`, `view_url` (`GET`/`POST` via `Glue.view`),
    `template`, and `href` tabs with `?tab=...` URL query syncing (`history.replaceState`),
    per-tab caching (`cache_tabs = True`, overridable via `Tab(..., cache=False)`),
    `invalidateTab()`, `reloadTab()`, and the `tab_invalidated` Glue event.
  - Static Bootstrap tabs (`django_spire/tab/section.html` + `tab.html`) gain optional
    `spireTabs({urlParam})` URL syncing and initial tab restoration via `tab_url_param`.
- **`Spire.Form` and `Spire.ModelForm` (`django_spire.core.forms`).**
  Base form classes with single-round-trip `submit()` and a per-subclass `submitted` Glue
  event (`Spire.ModelForm` saves through `services.save_model_obj` with fallback to
  `form.save()`). `django_spire/glue/form/form.html` drops the redundant `.validate()`
  round-trip, and `crudScrollComponent` listens for `submitted` (falling back to `saved`).
- **`SearchAndSortScrollMixin` (`django_spire.core.components`).**
  Reusable mixin adding `search` and `sort` (`TextChoices` validation and auto-inferred
  `sort_choices`) to scroll components.
- **`GlueFormPath` & `glue_form_path` template tag (`django_spire_glue`).**
  Supports unquoted field path references in Glue form templates.
- **Flexible `ModelCrudScrollComponent` and `ModelFormComponent` hooks.**
  Added `ModelCrudScrollComponent.get_item_form_options()`, callable
  `FormOptions.component`, and `ModelFormComponent.get_initial()`.
- **Combobox widget, action choices, and `check_class` override.**
  - Added `django_spire/widget/combobox_widget.html` and
    `django_spire/glue/form/field/char/combobox_field.html` backed by `combobox.js`.
  - Added sticky `x_action_choices` items and pre-loaded/async choice support on
    `search_and_select_widget.html`.
  - Added optional `check_class` override on `django_spire/glue/form/field/boolean/field.html`
    (defaults to `'form-switch'`; pass `check_class=''` for a plain checkbox).
- **Keyboard navigation for Spire dropdown widgets.**
  `search_and_select_widget.html`, `multi_search_and_select_widget.html`, and
  `combobox_widget.html` share `Spire.widget.dropdown` (`dropdown_widget.js`) with
  `Alpine.bind('dropdownOption')`: `ArrowDown` and `ArrowUp` move and scroll the highlighted
  option (wrapping and skipping disabled choices), `Enter` selects or toggles it, and `Space`
  in multi-select toggles the highlighted choice while still allowing spaces in search text.
  *(Note: dropdown items inside `role="listbox"` now carry `role="option"`; browser tests
  that previously matched dropdown items with `get_by_role('button', ...)` should use
  `get_by_role('option', ...)`.)*
- **`EmailNotification.to` (`JSONField(default=list)`), `by_to_email()`, and `EmailListValidator`.**
  Adds validated multi-recipient primary delivery matching `cc` and `bcc` on `full_clean()`,
  `save()`, `bulk_create()`, `bulk_update()`, and queryset `update()` — non-lists, malformed
  emails, empty `to`, and case-insensitive duplicate recipients within or across
  `to`/`cc`/`bcc` raise `ValidationError`. `SendGridEmailHelper` formats `template_data['to']`
  as `', '.join(self.to)`. Migration `0004_emailnotification_to_and_more` backfills existing
  `v0` and `v1` rows in 1,000-row chunks without dropping `to_email_address`.
- **`Spire.date.addDays(isoDate, days)`:** a date input's `YYYY-MM-DD` value moved by a number
  of days, across months and years, and back for a negative number, counted in UTC so daylight
  saving changes never shift the day (`Spire.date.addDays('2026-12-20', 15)` is `'2027-01-04'`).
- **Select `x_choices` override and `title_modal_content.html` footer block.**
  `django_spire/glue/form/widget/select_widget.html` accepts an optional `x_choices`
  Alpine expression (defaulting to `field?.choices`), and
  `django_spire/modal/content/title_modal_content.html` exposes an optional
  `{% block modal_footer %}`.

### Fixed

- **Tab pane teardown order in `tabs.js`.** `disposePane()` now calls
  `Alpine.destroyTree(pane)` and clears the pane DOM before disposing Glue proxies so
  reactive expressions don't read disposed proxies during teardown.
- **Modal `renderToBody` reset in `dispatch_modal.js`.** Restores
  `#baseDispatchModalBody` inside `#baseDispatchModalContent` when a `renderToBody`
  modal opens after a full-content modal previously replaced the content container.

### Deprecated

- **`EmailNotification.to_email_address` is deprecated in favor of `EmailNotification.to` (`JSONField(default=list)`).**
  `to_email_address` remains on the model as a backwards-compatible field that stays automatically
  synced with `to` (`to=[to_email_address]` when legacy callers write `to_email_address`, emitting
  `DeprecationWarning`, and mirroring `to[0]` back to `to_email_address` on writes to `to`), and
  will be removed in a future release. Existing callers, queryset filters, and templates continue
  to work without breaking while you migrate:
  1. Replace `to_email_address=...` with `to=[...]` in `EmailNotification` creation and update calls.
  2. Replace `.filter(to_email_address=...)` with `EmailNotification.objects.by_to_email(email)`.
  3. Replace `{{ notification.email.to_email_address }}` in templates with `{{ notification.email.to|join:', ' }}`.

## v1.7.0 - November 24, 2026

### Changed

- **`ModelFormComponent.get_choices()` is removed.** It fed only the Glue
  model's own fields; the form a form component shows, at
  `component.model.form`, takes a relation's choices from its own field
  querysets, built with the row as `self.instance`. Narrow a field in the
  form's `__init__` instead, wrapped in `Glue.choices(..., search_fields=[...])`
  for a searchable field.
- `ModelCrudScrollComponent.load_item_form()` needs `ADD` access, the least
  that opens any form, and leaves `CHANGE` to the form it returns: its fields
  and save change a saved row only at `CHANGE`. It needed `CHANGE` for both,
  so a user who could add but not change could not create a row.

### Added

- `ModelFormComponent.get_required_access()` is `ADD` while the form creates
  a row and `CHANGE` while it edits one, so a form component that mixes in
  django-glue's `ModelAccessRequiredMixin` lets in only a user who may do
  what the form does: `class RoleFormComponent(Glue.ModelAccessRequiredMixin,
  ModelFormComponent)`. Requires django-glue 1.6.0 for the mixin.
- `ModelCrudScrollComponent.can_create` and `can_edit`, the counterparts of
  `can_delete`: true when the list creates or edits through a page, or
  through a form component and its access allows `ADD` or `CHANGE`. A list
  whose rows are never edited overrides `can_edit` to `False`, and
  `load_item_form()` then refuses a row.
- The single-select search field takes `include_empty` and `empty_label`, as
  the plain select does: an empty choice listed first, which clears a field
  that isn't required, such as a filter's "All accounts":
  `{ include 'django_spire/glue/form/field/choice/search_field.html' with glue_field='component.filters.account' include_empty=True empty_label='All accounts' }`.
- The single-select dropdown moved to
  `django_spire/widget/search_and_select_widget.html` and takes a `source`, as
  the multi-select does, with `placeholder` and `search_placeholder`. The Glue
  field widget includes it and renders as before. `searchAndSelect()` takes
  the source alone and sets its `value`. A template that overrode the Glue
  widget's `search_placeholder` block passes `placeholder` instead.
- `django_spire/dropdown/model_crud_actions_dropdown.html`, the ⋮ menu of a
  CRUD list's row. Its Edit and Delete call `editItem()` and `deleteItem()`,
  shown by `can_edit` and `can_delete`; `view_url` and `delete_label` adjust
  it. `ellipsis_dropdown.html` takes only URLs, so lists used to copy their
  own menu to call the list's actions.
- `DJANGO_SPIRE_AUTH_FIRST_LOGIN_PASSWORD_CHANGE`, default `True`: whether a
  user signing in for the first time is sent to change their password. A
  project's development settings can set it to `False`, so seeded users go
  straight in.

### Fixed

- **A Glue field's label is tied to its control.** Labels pointed at
  `field.id`, which Glue's field metadata doesn't have, so no label was tied
  to its input: clicking a label didn't focus its field or tick its checkbox,
  a screen reader read the field unnamed, and checkbox-group ids came out as
  `undefined-<value>`. Each field now gets its own id (`fieldId`, from
  Alpine's `$id`), unique even for the same field in every row of a formset;
  its label's `for` and its control's `id` use it, and a checkbox group or
  radio group is a `role="group"` labelled by it.
- **`hide_label` keeps the label for screen readers.** It hid the label by
  leaving it out, so the field had no name; it now renders it
  `visually-hidden`. `x_label` takes an Alpine expression for the label's
  text, and `x_placeholder` one for the placeholder, for a field repeated in
  rows: `x_label="`Apply to ${row.name}`"`.
- The account menu in the top navigation opens from a button named "Account
  menu", which the keyboard reaches; it was an icon. It had a fixed
  `id="dropdownMenuButton1"`, repeated wherever the menu is drawn twice on a
  page, and has none now.
- The password-changed page's Login button and the MFA form's redirect go to
  `LOGIN_REDIRECT_URL`. They named `home:page:home`, so a project without a
  URL of that name raised `NoReverseMatch` after a password change.
- A comment's ⋮ menu renders again, and opens Edit and Delete in a modal. It
  loaded a removed tag library and included removed dropdown item templates,
  so a comment list raised `TemplateSyntaxError`.
- The top navigation renders again for a superuser in a project without
  `django_spire.help_desk`. 1.6.0 reversed the help desk URL straight into the
  icon's link, so every page raised `NoReverseMatch`; it is reversed with
  `as` again, which gives an empty link when the URL is missing.

## v1.6.0 - November 20, 2026

### Changed

- A scroll component served with `as_view()` fills
  `django_spire/component/page/full_page.html` by default, so a list page no
  longer needs a page template of its own. `BaseScrollComponent` sets it as
  `view_template`; a subclass or `as_view(view_template=...)` still overrides
  it.
- A full page renders its navigation once. The mobile menu was a second copy
  of every link; below the lg breakpoint the side navigation is now the mobile
  menu itself, so each page is 13 to 20 KB smaller. The menu looks and
  behaves as before.
  **Recompile your theme** (`manage.py spire_compile_scss`) when upgrading:
  the mobile menu's styles are in spire's SCSS, and without them it does not
  open. The `mobile_navigation_links` block of `mobile_navigation.html` is
  removed; links come from `side_navigation_links`, as on desktop.
- A navigation link is no longer an Alpine component of its own. Each link
  binds `sideNavigationLink`, and the side navigation holds the current path
  once, so each page is 3 to 5 KB smaller, starts no Alpine component per link
  and no longer wakes every link on each click. `nav_link.js` and its
  `navLink` component are removed.
- A navigation link is styled by one `side-navigation-link` class in spire's
  SCSS in place of a string of utility classes, and the side navigation drops
  `text-link-side-navigation`, `text-side-navigation` and `ds-fs-9`, which no
  stylesheet defines. Nothing looks different.
- Spire's templates drop the `ds-fs-*` font-size classes (chat, the knowledge
  base, reports, the full page's side panels and `confirm_icon.html`'s default
  size). No stylesheet has defined them since v1.0.0, so nothing looks
  different. A project that passed a `ds-fs-*` size to `confirm_icon.html` was
  passing a class with no style.
- A glue form field takes its events and its input's name, state and validity
  from two binds, `glueFieldEvents` and `glueFieldInput`, in place of the same
  inline attributes on every field: about 300 bytes less per field. The events
  and attributes are the same. `glueField` and both binds are in
  `django_spire/glue/form/widget/js/widget.js`, which replaces
  `django_spire/js/glue_field.js`; a project that loads the old path itself
  loads the new one instead.
- The single and multiple file fields are components, `glueSingleFileField`
  and `glueMultiFileField`, in `django_spire/file/form/field/js/`, in place of
  their inline Alpine.
- **echarts loads only on a page that draws a chart.** `base.html` loaded it
  (1.1 MB, 369 KB compressed) on every page; a chart now loads it through
  `Spire.chart.loadEcharts()`, once per page, and a page that loads echarts
  itself keeps its own copy. Code that calls `echarts` directly and relied on
  spire's copy loads echarts itself or awaits `Spire.chart.loadEcharts()`.
- **`django_spire/icon/responsive_icon.html` is replaced by
  `django_spire/button/async_icon_button.html`**, the icon-only form of
  `async_button.html`: a button that awaits `x_button_click` through
  `asyncButton`, takes `button_icon` and `button_class`, and ignores clicks
  while its call runs. The old template's blocks and its `font_size`,
  `icon_color`, `hover_class`, `tooltip_text`, `x_icon`, `icon_wrapper_class`,
  `icon_attributes` and `hide_loading` parameters are gone, as is its
  `isActive` state, which nothing read. An icon that only links is a plain
  `<a>`. The top navigation's icons look the same, the search icon can be
  reached with Tab, and the notification bell no longer shows a second
  spinner over its own.
- **`django_spire/icon/confirm_icon.html` is removed.** Nothing in spire used
  it.

### Added

- `QuerySetScrollComponent`, `ModelFormComponent` and the model confirmation
  components name their model with `get_permission_model()`, so a component that
  mixes in django-glue's `ModelAccessMixin` takes its access from the user's
  permissions on that model with no other code:
  `class TaskListComponent(Glue.ModelAccessMixin, ModelCrudScrollComponent)`.
  The mixin is opt-in; a component without it keeps the access it is given.
  Requires django-glue 1.5.0.
- `ModelCrudScrollComponent.can_delete` says whether `deleteItem()` can delete
  a row, so a row template shows its delete under
  `{% if component.can_delete %}` instead of each list working it out from
  its access: it is true for a delete page, and for a confirmation when the
  list's access allows `DELETE`.

### Fixed

- The multiple file field shows an image's preview. It called
  `$forceUpdate()`, which Alpine does not have, so the preview never appeared
  and the page logged an error.
- The single file field no longer renders a second, broken label under the
  field's own, which logged an Alpine error on every page that showed it.
- Following a navigation link renders the page once. The link fetched the page
  to time the loading spinner and then loaded it again; it now loads it
  directly, and the spinner still appears only after a second.
- Ctrl-click, Cmd-click and Shift-click on a navigation link open it in a new
  tab or window, as a link does; they used to be swallowed.
- The user list no longer sends every user's password hash, email, staff and
  superuser flags, last login and permissions to the browser. It glued its
  users with `fields='__all__'`, so anyone with `view_authuser` received them
  all. It now exposes only what the list shows, searches and sorts by: `id`,
  `username`, `first_name`, `last_name`, `is_active` and `groups`.

## v1.5.1 - November 19, 2026

### Added

- API Access keys now track when one was last used. A successful `ApiKeySecurity`
  authentication stamps the key's `last_used_datetime` — at most once per hour per
  key, through a throttled write that records nothing in the history/activity feed
  — and it renders as "Last Used" (or "Never used") on the API Access list and
  detail pages and the admin list. `DJANGO_SPIRE_API_KEY_LAST_USED_THROTTLE_MINUTES`
  (default 60) sets the stamping window.

### Fixed

- Knowledge base sub-nav links (a collection's Add Entry, Import Entry,
  Edit and Delete, and an entry's Rename, Edit and Delete) no longer
  404 on `DEBUG=False` deployments. The transformation services
  prefixed each URL with the current site's domain without a scheme,
  which the browser resolved as a relative path and embedded the
  domain in the path. The URLs are now plain `reverse()` paths that
  resolve against the current origin, on any deployment.
- The entry form's post-save redirect and the Ctrl+K search detail
  link now pass the entry version's pk to the version editor URL
  instead of the entry's pk, which 404s once the two sequences
  drift. Search also stops listing entries without a current version.

## v1.5.0 - November 13, 2026

### Changed

- Requires django-glue 1.4.0, whose breaking changes reach a Spire project in
  these places (django-glue's changelog has them in full):
  - A glued form offers the browser Glue's default `save()` only when its model
    form's `Meta` sets `glue_default_save = True`. Spire's form components save
    through `save_model_obj` and are unaffected. `glue/inline/editable_field.html`
    saves through its owner's `save()`, so on a glued form that form must opt in;
    on a `Glue.model` it works as before.
  - A callable's arguments are checked against their annotations, so a value
    the annotation refuses fails the call with `invalid_kwargs`.
  - Code that reads a Glue response directly, usually a test, follows Glue's
    new names: a derived value is `computed_data['values'][name]`, a field's
    errors are `computed_data['value_attributes'][name]`, the field map is
    `static_data['value_attributes']`, and a bound attribute's `.definition` is
    `.attribute`. Spire's own tests are updated.

### Added

- From django-glue 1.4.0: an attribute typed as a Django form class holds that
  form as a component's state, which Spire's field templates bind to as
  `component.<attribute>.$fields.<name>`, and a formset builds its rows with
  `form_kwargs`.

## v1.4.4 - November 10, 2026

### Added

- A form component can name its form in the template's Alpine scope with
  `glue_form_object_name` (default `glue_form`), so a partial reads
  `account_form.name` instead of `glue_form.name`. `form.html` and
  `modal_form.html` use it for the binding, the save and the saved toast;
  before, `modal_form.html` always bound `glue_form` and a component had no
  way to pass the name. A `glue_form_object_name` in the template context
  still wins.
- A confirmation template can act once the action is done, such as showing a
  toast: its `on_confirmed` block runs in the browser after a successful
  `confirm()`, with what `on_confirm()` returned as `result`, as a form's
  `glue_form_on_saved` block does after a save. `confirm()` now answers with
  `{'confirmed': True, ...}` plus that detail, instead of nothing; a refused
  action still answers with its message and no result.

### Changed

- The template variable that names the form in `form.html`'s Alpine scope is
  now `glue_form_object_name`, matching the new component attribute. A
  template that included `form.html` with `glue_form_property_name` passes
  `glue_form_object_name` instead.
- `ModelFormComponent`'s row parameter is now `model_pk`, so it no longer
  reads as the component's own primary key. `pk` still works as a deprecated
  alias, both as a parameter (`ModelFormComponent(pk=...)`) and as an
  attribute (`self.pk`), and raises a `DeprecationWarning`; passing both is an
  error. A form rendered before the upgrade, whose signed identity still
  carries `pk`, is rebuilt through the same alias.
- Requires django-glue 1.3.1. Its relation fields keep their choices once
  loaded: in 1.3.0 a field's choices cache key changed after its choices
  loaded, so an open search-and-select dropdown could empty and re-render
  under the user's click.

## v1.4.3 - November 10, 2026

### Added

- The multi-select dropdown works over any list of values, not only a Glue
  form field. `django_spire/widget/multi_search_and_select_widget.html` takes
  a `source`: `field` for a Glue form field, or one built with
  `Spire.widget.choiceSource({choices, getSelected, setSelected})`, such as
  over a component's editable attribute. It also takes `empty_label`,
  `search_placeholder` and `max_height`. The Glue field widget now includes
  it, and renders as before.

### Changed

- The multi-select choice item moved from
  `django_spire/glue/form/widget/item/multi_search_and_select_choice_item.html`
  to `django_spire/widget/item/multi_search_and_select_choice_item.html`, and
  reads the label through the dropdown's `labelHtml(choice)`. A project that
  overrides the item template moves its override to the new path.

### Fixed

- The report page's Browse toggle hides when the report sidebar is empty,
  such as on a report's own page. Its `x-show` sat beside Bootstrap's
  `d-flex`, whose `display: flex !important` overrode the `display: none`, so
  the toggle always showed; the `x-show` is now on a wrapper.
- The Celery sweep runs the stale-task reaper on its first pass, as intended.
  The time of the last run started at 0 on a clock that counts from boot, so
  on a machine up for less than
  `DJANGO_SPIRE_CELERY_SWEEP_REAPER_INTERVAL_SECONDS` the first run waited
  until uptime reached the interval.

### Docs

- The v1.4.2 entry said the Browse toggle "hides again when the report
  sidebar is empty". It did not, because of the `d-flex` above; the v1.4.2
  entry is corrected.

## v1.4.2 - November 4, 2026

### Fixed

- The report page no longer throws `has_content is not defined` on load. Its
  Browse toggle still called the global `has_content()`, which was replaced
  by `Spire.ui.hasContent()`; it now calls the replacement.
- `CeleryTaskMeta.estimated_progress` no longer returns `None` once a task's
  estimated completion time has passed: it falls back to the task's real
  progress, so a long-running task that outlasts its ETA keeps reporting its
  actual progress instead of the web side reading zero.
- `prune_stale_started_celery_tasks` now collects stale CeleryTasks in every
  non-terminal state (including custom progress states such as `GENERATING`),
  not only `STARTED`: ones whose backend already reached a terminal state are
  synced, stale PENDING/RECEIVED ones are skipped as before, and the rest are
  marked FAILURE behind the same live-worker and active-task guards. The
  sweep thread now also runs the command periodically, every
  `DJANGO_SPIRE_CELERY_SWEEP_REAPER_INTERVAL_SECONDS` (default 600; 0
  disables), so a worker that dies mid-task no longer leaves a permanent
  non-terminal row behind.

## v1.4.1 - October 29, 2026

### Added

- A confirmation component can refuse its action. `on_confirm()`, or a model
  confirmation's `perform_action()`, raises `ConfirmationRefusedError` when the
  action cannot be performed, such as one on a row that changed while the
  prompt was open: `confirmed` is not fired, and the prompt stays open and
  shows the error's message. Before, the call failed or reported success.
- A project adds its own controls to the top bar by overriding
  `django_spire/navigation/top/menu/project_buttons.html`, which is empty by
  default. The top bar's buttons include it first, on desktop and in the
  mobile header, so a project no longer copies `buttons.html` to add one.

### Fixed

- `metric_build --registry` no longer flags rows declared by other registered
  registries as orphaned; the orphan pass now runs only on a full build.
- `metric_build` no longer crashes when a `REMOTE`-targeted registry is
  registered: build mode skips each one with a printed line, and `--check`
  still probes it. A remote registry's keys are not counted as declared for
  the orphan pass, since they describe rows on the target installation.
- `JsonTreeWidget` no longer crashes on a JSON object with a key named
  `items`: the tree template's `dict.items` resolved to that key's value
  before the dict's `.items()` method, so the key/value loop tried to unpack
  it. The tree now iterates an explicit `dict_items` filter.

### Docs

- The v1.4.0 entry said the API `MetricKey` pattern "no longer accepts
  underscores or `--`". It accepts `--`, because the API takes the stored key
  form; the v1.4.0 entry is corrected.

## v1.4.0 - October 27, 2026

### Breaking

- `FormComponent` and `ModelFormComponent` are reworked. A subclass written for 1.3
  updates these names:
  - `form` is renamed `form_class`.
  - `attr` is removed. The child is always `form` on a `FormComponent` and `model` on a
    `ModelFormComponent`, so a template that reached it by a custom name, such as
    `modal.time_entry.form`, reads `modal.model.form`. Templates that use
    `component.glue_form_path` need no change.
  - `ModelFormComponent.model_class` is removed; the model is the form's own. `fields` is
    optional and defaults to the form's fields.
  - `build_child()` is removed. Override `get_form()`, or the hooks on
    `ModelFormComponent`, instead.
  - `ModelFormComponent` no longer inherits from `FormComponent`. Both inherit from the new
    `BaseFormComponent`.
- The components moved from `django_spire.core.glue.components` to
  `django_spire.core.components`, with no alias at the old path. Import every component
  from there: `from django_spire.core.components import ModelFormComponent`.
- `django_spire/js/search_palette.js` moved to `django_spire/js/components/search_palette.js`,
  beside the other scripts that register an Alpine component. Spire's `base.html` loads it
  from there; a project that loads it by path updates the path.
- The metric stored-key separator changes from `__` to `--`
  (`store--web`, `store--orders--created`); the migration
  `0012_metric_key_object_separator` rewrites the existing rows in the four metric tables.
  Metric spec keys are strict lowercase slugs (underscores are rejected), the API
  `MetricKey` pattern no longer accepts underscores (it accepts `--`, because the
  API takes the stored key form), and the click-tracking settings
  `DJANGO_SPIRE_METRIC_STATISTIC_KEY` and `DJANGO_SPIRE_METRIC_SUB_DOMAIN_KEY`
  must use the stored key form.
- `BaseReport.add_column()`'s `type` argument is renamed `column_type`. Positional
  calls are unaffected; a report that passes `type=` by keyword raises `TypeError`
  until the name is updated.
- The `password_reset_key_form`, `password_reset_key_form_done` and `password_set_form`
  URLs in `django_spire:auth:admin:` are removed, with their views and their
  `password_reset_key_form_page.html`, `password_reset_key_done_page.html` and
  `password_set_form_page.html` templates. Nothing linked to them, and their pages linked
  to URLs Spire does not have. The password reset flow is unchanged.

### Added

- Scroll components, in `django_spire.core.components`, for infinite lists
  built as Glue components. The template scroll in `django_spire/glue/scroll/` is unchanged
  (ADR 0002):
  - `BaseScrollComponent` lists items of any kind. A subclass writes
    `get_items(offset, limit)`, `get_item(key)` and `get_item_key(item)`.
    `item_template` is the markup for one row, rendered on the server. Controls are
    editable attributes the subclass declares, and the template's `reloadItems()` applies
    them.
  - `QuerySetScrollComponent` lists the rows of `get_queryset()`, by primary key when it has
    no ordering. `get_instance(pk)` returns one row of that queryset for a callable that
    acts on it, and reports a row outside the list as a 404.
  - `glue_items = True` on a queryset scroll sends each row as the Glue model its
    `get_glue_item(item, name)` builds, drawn in the browser in the template's `scroll_item`
    block, so row markup can call the model's Glue methods and services and save its fields.
    The browser loads these rows with the `load_glue_items` and `load_glue_item` callables.
  - `ModelCrudScrollComponent` adds create, edit and delete, configured with option
    classes it carries as attributes. `item_form_options` is a
    `ModelCrudScrollComponent.FormOptions`, which shows a form component in a modal, or a
    `ModelCrudScrollComponent.PageFormOptions`, which sends the user to a page.
    `item_delete_options` is a `ModelCrudScrollComponent.DeleteOptions`, which shows a
    confirmation component in a modal and soft-deletes by default, or a
    `ModelCrudScrollComponent.PageDeleteOptions`, which sends the user to a delete page.
    The classes are defined in the form and confirmation packages. A page link carries a `return_url`: the route named by the options'
    `return_url_name`, or the address the list is shown at. The template gains
    `createItem()`, `editItem(item)` and `deleteItem(item)`. The browser fetches the modal
    components with the `load_item_form` and `load_item_delete_confirmation` callables,
    which check the user's access and that the row is in the list.
  - One row is updated at a time with the template's `addItem(key)`, `refreshItem(key)` and
    `removeItem(key)`, or by firing `item_added`, `item_changed` or `item_removed` from a
    callable.
  - Templates are `django_spire/component/scroll/scroll.html`, `table_scroll.html` and
    `crud_scroll.html`, with `item/item.html` and `item/table_item.html` for
    server-rendered rows.
  - The client behaviour is the `scrollComponent` and `crudScrollComponent` Alpine
    components in `django_spire/js/components/scroll.js`, which Spire's `base.html` loads.
- `django_spire/button/async_button.html`, a button that runs one awaited call and is off,
  showing a spinner, until it settles. It takes `x_button_click`, `button_text`,
  `button_class`, `button_icon` and `button_title`. Buttons given the same `x_busy` flag
  take turns. The behaviour is `asyncButton` in
  `django_spire/js/components/async_button.js`, which any element can use directly with
  one attribute: `x-bind="asyncButton(() => component.save())"`.
- A project that does not extend Spire's `base.html` must load the scripts in
  `django_spire/js/components/` itself.
- Confirmation components, in `django_spire.core.components`.
  `BaseConfirmationComponent` asks the user to confirm one action and fires `confirmed` or
  `cancelled`. Its prompt is worded with `title`, `message` and `confirm_label` when it is
  built. Cancelling makes no request: the template raises `cancelled` in the browser with
  Glue's `$dispatch`, which needs `django-glue` 1.3.0.
  - `BaseModelActionConfirmationComponent` confirms one action on one model row, built as
    `(instance=row)`. A subclass writes `perform_action()`, and `confirmed` carries the
    row's `pk`.
  - `BaseModelDeleteConfirmationComponent` words that as a delete and requires `DELETE`
    access. `ModelSetDeletedConfirmationComponent` soft-deletes the row with
    `set_deleted()`, and `ModelDeleteConfirmationComponent` deletes it from the database.
    Both work for any model with no subclass.
- `ScrollComponent`, a Playwright helper in `django_spire.testing.playwright` for the new
  scroll.
- `django_spire/component/page/full_page.html`, a full page whose content is one Glue
  component. A component served as a page names it as its `view_template`.
- A form component can be built without a subclass:
  `ModelFormComponent(form_class=TaskForm, template='task/form.html', pk=pk)`. The form
  class must be defined at module level.
- The metric registry, a declarative way to declare and sync the metric structure
  (domains, sub-domains, statistic groups, and statistics) in code instead of the admin.
  - `Metric` (in `django_spire.metric.metric`) declares the structure with nested spec
    constructors: a subclass sets `domains` to a list of `Metric.Domain` specs, each
    holding `Metric.SubDomain` and `Metric.StatisticGroup` specs, and each group holding
    `Metric.Statistic` specs. The first argument of every constructor is the **key**, a
    lowercase slug, and the remaining fields mirror the model fields (`name`,
    `description`, `sub_domain_name`, `interval`, `value_type`).
  - The registry is registered in settings: `DJANGO_SPIRE_METRIC_REGISTRY` is a list of
    dotted paths to `Metric` subclasses (default `[]`).
  - Specs are validated when the class is defined: a `target` that is not a
    `Metric.Target`, a non-spec entry, empty `domains`, a non-slug key, `--` in a key,
    duplicate keys, an unknown `interval` or `value_type`, and a stored key over
    64 characters all raise immediately.
  - `Domain` and `StatisticGroup` gain a unique `key` field, backfilled from the name for
    existing rows. Stored keys are namespaced by their parents, joined with `--` as the
    object separator (`store--web`, `store--orders--created`), so the same local key can
    be reused under different domains. Renaming a spec's **name** is safe; changing a
    **key** after values have been recorded gives the row a new key and orphans the old
    one.
  - `Metric.build()` syncs the structure into the database: it find-or-creates every
    level by key, updates `name`, `description`, `sub_domain_name`, `interval` and
    `value_type` when they drifted from the spec, never touches `is_active` or
    `is_deleted`, and reports a soft-deleted row as an error instead of resurrecting it.
  - `Metric.check()` performs the same walk without writing: a row whose fields drifted
    from the spec is reported as an error, so a drifted structure fails the check. For a
    `REMOTE` target it probes the remote installation's API, and a probe that fails — an
    HTTP error or a network error — is counted as missing, so a downed remote reports as
    drift instead of crashing the check.
  - `Metric.record(domain_key, sub_domain_key, statistic_group_key, statistic_key,
    reference, value=1, *, source_model=None)` writes a value. It validates the keys
    against the declared spec synchronously (an unknown key or sub-domain raises
    `ValueError`), then dispatches the write to a bounded worker pool (sized by
    `DJANGO_SPIRE_METRIC_RECORD_WORKERS`, default 2) and returns a handle whose
    `join()` waits for the write, so a record never blocks the caller or raises: a failed
    write is logged and dropped, and the worker closes its own database connections when
    the task finishes. `reference` is required and must be a list of strings — a bare
    string is rejected with `TypeError` — and the segments are joined with `:` for
    storage. A saved Django model instance passed as `source_model` appends
    `<app_label>.<model_name>:<pk>` to the stored reference, so `['order', 'created']`
    plus a task with pk 7 stores `order:created:myapp.task:7`.
  - A registry targets `Metric.Target.LOCAL` (the default), which stores `StatisticValue`
    rows in this database, or `Metric.Target.REMOTE` with a `remote_target` name, which
    posts to that installation through the `DJANGO_SPIRE_METRIC_REMOTE_TARGETS` setting
    (a name-to-`{url, api_key}` mapping, falling back to `DJANGO_SPIRE_REMOTE_API_URL`
    and `DJANGO_SPIRE_REMOTE_API_KEY`). A remote registry can `record()` and `check()`
    against its target but not `build()`; run the build on the target installation.
  - The `metric_build` management command builds every registered registry. `--check`
    validates without writing and exits non-zero when anything is missing or drifted, for
    a CI gate, and `--registry` builds one registry by its dotted path.
  - The build also flags orphans: rows that exist in the database but are declared in no
    registry are listed as warnings (never deleted) and get `is_orphaned` set to `True`,
    while rows the registry declares get it cleared. The flag is idempotent — it mirrors
    the registry state at the last build — and `--check` never writes it. The domain,
    sub-domain, group, and statistic pages show a warning "Orphaned" badge (with a hover
    explanation) on list rows, detail cards, the statistics and storage tables, and the
    edit forms, and the admin lists the flag for domains and sub-domains.
  - Docs: `docs/app_guides/metric/registry.md`.
- `Seeder.unique(...)`, a field seed that guarantees the values it generates are unique
  both within the seeded batch and against rows already in the database. It takes exactly
  one base-value source: `field_seed=` (another field seed), `row_field=` (a row field
  name to copy from), or `row_value_callable=` (a callable that receives the row values
  generated so far). A collision gets a numeric suffix (`a`, `a-2`, `a-3`, ...) truncated
  to the field's `max_length`, and the seed disables the seed cache for its seeder.
  `UserSeeder`'s `username` is now seeded this way from the seeded email, so seeded users
  keep unique usernames within a batch, against existing users, and across re-seeds.

### Changes

- Migrated from `django-glue` v1.2.2 to v1.3.0. A confirmation's Cancel uses `$dispatch`,
  which arrived in 1.3.0.
- `FormComponent.form` and `ModelFormComponent.model` are declared with Glue's
  `Glue.child`, which replaces a `Glue.property` that returns a Glue object. A child
  declared this way is sent with each call its component makes, so a callable on a
  subclass can read `self.form` or `self.model` with what the user typed. Those calls are
  larger as a result; nothing else changes.
- A `ModelFormComponent` whose row no longer exists reports Glue's
  `model_instance_not_found` error, a 404, in place of a server error. A CRUD scroll's
  edit and delete actions report the same for a row outside its queryset.
- A failed Glue call tells the user. Spire's `base.html` registers `Glue.onError`, which
  shows one of three fixed messages as an error toast: the item no longer exists, the user
  lacks permission, or something went wrong. A component's own `onError`, or an
  application's `Glue.onError`, replaces it.
- A CRUD scroll removes a row from the list when editing or deleting it finds the row is
  gone.
- The `--primary` custom property is defined again, as Bootstrap's `--bs-primary`. Its
  definition was removed with the theme picker while the loader, the item hover, the
  panel borders, the button focus outline and the stepper went on using it, so those
  rules were dropped by the browser. A project gets it by compiling its theme again.
- The field seeding bot generates a row in a single forward pass split around the LLM
  fields by declaration order, instead of every non-LLM field before the LLM ones. A
  field declared after an LLM field can now consume the LLM-generated value (which
  `UserSeeder`'s `username` uses), and the fields declared before it still form the LLM
  prompt's context.
- The metric seeders' unique keys survive re-seeding: the `SubDomain`, `Statistic`, and
  `VisualRegion` seeders wrap their curated key lists in `Seeder.unique`, and the
  `Signage` seeder seeds its UUID key with `Seeder.fake.uuid4()`. Seeding onto an existing
  database, or seeding with `SEEDING_MULTIPLIER` above 1.0, now produces suffixed (or
  fresh) unique keys instead of a duplicate-key error.
- The Django admin's site header and title now read `Django <version> Spire
  <version> Admin Panel`, with `Glue <version>` included when django-glue is
  installed, applied from the core app config on startup.

### Fixes

- The page a password reset email links to renders again. Since 1.1.0 it raised
  `ValueError` for every link, because it still used the Glue field API from before 1.1.0.
  It is now a plain form like the other auth pages: it shows the form's errors, and a used
  or expired link asks the user to request a new one.
- `django_spire/form/delete_form.html`, included by `form/card/delete_form_card.html`,
  renders again. It raised the same `ValueError`; it now posts `should_delete` from a hidden
  input.
- The iOS install prompt on the auth pages shows Spire's icon by default. Its `app_icon`
  block pointed at `favicons/android-chrome-192x192.png`, which Spire does not ship; it now
  uses `favicons/android-icon-192x192.png`. A project that overrides `app_icon` is
  unaffected.
- The search, notification and account buttons in the open mobile menu take the side
  navigation's link color (`--side-navigation-link-color`). They used the primary color, so
  a theme whose side navigation background is its primary showed only the close button, and
  no way to log out. Themes whose link color is their primary, like the default, look the
  same. A project with its own compiled theme runs `spire_compile_scss` to pick this up.
- The account menu opened from the mobile menu keeps Bootstrap's dropdown colors. The side
  navigation's link colors reached its links, so a theme with white navigation links
  showed Change Password and Logout as white on the white dropdown. Side navigation link
  styles now leave links inside a `.dropdown-menu` alone.

### Chores

- Spire's Alpine components have JavaScript unit tests, run with `bun test` and in CI.

## v1.3.0

### Features

- The Celery task system was rebuilt as a worker/web split design (this module is in a working alpha state):
  - Worker tasks are authored with the `celery_task` decorator and run on a
    `CeleryTaskRunner` (a plain Celery `Task` subclass). `self.tracker` reports
    progress (`set_started`, `set_completed`, `update_state`, `update_count_progress`,
    cumulative progress, `set_retries`), and a `TaskDataModel` subclass registered
    as `meta_data_model` types `tracker.meta.data`. Mid-run updates are coalesced by
    a flusher thread that pushes them to the result backend at a fixed interval, so
    task code never blocks on backend I/O.
  - The worker writes only to the Celery result backend; the web process is the single
    writer of the `CeleryTask` row, syncing from the backend on every request through a
    state machine that drops stale and backwards transitions and keeps progress
    monotonic. Task outcomes are derived from the `CeleryTask` rows themselves.
  - `BaseCeleryTaskManager.send_task` validates kwargs, retries the send with
    exponential backoff, stamps `spire_*` headers, and records a FAILURE `CeleryTask`
    carrying a `CeleryExceptionResult` when the send itself fails (surfaced via
    `send_error_message` / `send_error_details`). Managers can opt into
    `dedupe_unready = True` to reuse an existing unready task instead of re-sending.
  - FAILURE tasks store a pickled `CeleryExceptionResult` (exception type, message,
    traceback) in the result column plus a formatted `exception_traceback` column,
    rendered in the task UI and the admin change page.
  - A new `celery:task:cancel` view (and an admin action) cancels a running task.
  - An embedded cron scheduler: subclass `CeleryScheduler` with `SchedulerTask` entries
    (an existing `BaseCeleryTaskManager` subclass + a 5-field cron string), register the
    class in `DJANGO_SPIRE_CELERY_SCHEDULER_CLASSES`, and a daemon thread in the web
    process sends the task when its cron slot is due — no beat server. Slot claims are
    atomic per entry on a `CelerySchedulerTask` row, so multiple web instances agree, a
    down instance fires at most once on recovery, and missed slots are never replayed.
  - A background sweep thread resolves non-ready `CeleryTask` rows from the result
    backend in batches (up to `DJANGO_SPIRE_CELERY_SWEEP_TASK_LIMIT` per
    `DJANGO_SPIRE_CELERY_SWEEP_INTERVAL_SECONDS`), keeping task status fresh even when
    no page is viewing it. The `prune_stale_started_celery_tasks` management command
    resolves stuck STARTED tasks: it syncs tasks whose backend reached a terminal
    state, skips tasks still active on any worker, and marks the rest FAILURE. With
    `--include-pending`, stale PENDING tasks are synced when the backend already
    reached a terminal state and skipped (never stamped) otherwise, and the reaper
    pings the workers before stamping and skips the FAILURE stamp entirely when no
    live worker answers, so an unacked message that may still be requeued is not
    marked failed.
  - The scheduler and sweep threads start only in web processes:
    `is_web_server_process` requires a `runserver` / `runserver_plus` child or a
    WSGI/ASGI server binary (gunicorn, uwsgi, uvicorn, daphne, hypercorn), so Celery
    workers and scripts never run redundant background threads. The detection can be
    forced with the `DJANGO_SPIRE_CELERY_WEB_PROCESS` environment variable (true/1/yes
    or false/0/no).
  - A `check_celery_threads` management command reports OK/STALE/SKIPPED for the
    background sweep and cron scheduler threads from the freshness of each thread's
    claim row, with `--fail` exiting 1 on any STALE for cron/monitoring use.
  - New settings: `DJANGO_SPIRE_CELERY_SCHEDULER_CLASSES`,
    `DJANGO_SPIRE_CELERY_SCHEDULER_ENABLED`, `DJANGO_SPIRE_CELERY_SCHEDULER_TICK_SECONDS`,
    `DJANGO_SPIRE_CELERY_SWEEP_ENABLED`, `DJANGO_SPIRE_CELERY_SWEEP_INTERVAL_SECONDS`,
    and `DJANGO_SPIRE_CELERY_SWEEP_TASK_LIMIT`.
- A `scripts/git-hooks/pre-commit` hook lints staged Python files with ruff and
  blocks the commit on findings; install it with `just install-hooks`.

### Changes

- `Spire.ajax` honors a custom `CSRF_COOKIE_NAME`: it reads the cookie name from a
  `spire-csrf-cookie-name` meta tag (served by the `django_spire` context processor from
  `settings.CSRF_COOKIE_NAME`) instead of a hardcoded `csrftoken`.

### Fixes

- `Spire.ajax` no longer raises on a non-JSON response body (such as an HTML error
  page): a failed response resolves with `data: null`.
- Fixed typo in the rest api access list card to properly read `API Docs`.

## v1.2.3

### Fixes

- Moved as much inline CSS, JS and Alpine into separate files reducing base HTML size by 40% on average.

## v1.2.2

### Breaking

- Migrated from `django-glue` v1.2.1 to v1.2.2. A Glue component in a directory inside a
  `components` package now has that directory in its tag: a class in
  `app/components/cards/fancy.py` is `app/cards/fancy`, where it was `app/fancy`, and the
  old tag raises `GlueComponentRegistrationError`. Add the directory to the tag, or import
  the class in `components/__init__.py` to keep the short one. A component in a module
  directly inside `components/` is unaffected, and Spire's own components need no change.
  The [django-glue changelog](https://django-glue.stratusadv.com) has the full list.

### Added

- `tabular-nums`, a utility class that sets `font-variant-numeric: tabular-nums` so the
  digits in a column of amounts line up.
- A stepper, for a numbered sequence of steps with done, current and upcoming states. It
  is a set of classes with no template: `stepper` on the list, `stepper-step` on each
  step with `is-done` or `is-current`, and `stepper-mark` on the circle. `stepper-vertical`
  stacks the steps and `stepper-connected` draws a line between them. See
  [Stepper](../components/stepper.md).

## v1.2.1 - October 8, 2026

### Changed

- Migrated from `django-glue` v1.2.0 to v1.2.1. It fixes a formset refusing a new
  `ModelForm` row, with "Submitted form token does not belong to this formset row", after
  that row had made a call of its own, such as loading a field's choices or validating.

## v1.2.0 - October 6, 2026

### Breaking

- Migrated from `django-glue` v1.1.0 to v1.2.0. The changes a project is most likely to
  meet (the [django-glue changelog](https://django-glue.stratusadv.com) has the full list):
  - `DJANGO_GLUE_COMPONENTS_ROOT` is removed. Replace it with
    `DJANGO_GLUE_COMPONENTS = {'DIRS': [<root>], 'APP_DIRS': True}`, which is shaped like
    Django's `TEMPLATES`. A project that still sets the old name fails the system check
    `django_glue.E004`.
  - The component modules moved into the `django_glue.glue.components` package.
    `django_glue.glue.component` and `django_glue.glue.component_registry` no longer
    exist; import `Component` and `component_registry` from `django_glue.glue.components`,
    or subclass `Glue.Component`.
  - A component's re-render keeps the child components already on the page instead of
    re-stamping them. A child that must redraw with its parent declares `rerender_on` or
    is stamped with `rerender_with_parent`.
  - A formset's `save()` saves nothing when any row is invalid; it previously saved the
    valid rows.
  - A component is set up in `__post_init__(self, request)`. `get_view_kwargs()` and
    `get_context_data()` are removed, and a class that still defines one raises
    `TypeError` when it is defined. `mount()` is deprecated; rename it to `__post_init__`.
    A component's template reads its values from `component`, and page context such as
    navigation goes in `self.context_data`.
  - `layout_template` is renamed `view_template`, as a class attribute and as an
    `as_view()` argument.
- `FormComponent` no longer defines `get_context_data()`, so its template context no longer
  has `glue_form`. A template rendered by a `FormComponent` reads the form's path as
  `{{ component.glue_form_path }}`. `django_spire/glue/form/modal_form.html` falls back to
  it, so a template that extends it needs no change. A subclass that overrode
  `get_context_data()` moves that code to `__post_init__` or onto the component.
- Removed the `django_spire.contrib.session` package, as it was no longer used. Session
  management is handled by `django-glue` going forward. This removes:
  - `django_spire.contrib.session.controller.SessionController`.
  - The `session_controller_to_json` template tag
    (`django_spire.contrib.session.templatetags.session_tags`).
  - The client `Spire.session.Controller` class. `django_spire/js/session.js` is deleted
    and no longer loaded by `django_spire/base/base.html`.
- `django_spire.testing.playwright.components.base_session_filter_form` is renamed to
  `django_spire.testing.playwright.components.filter_form`. `FilterForm` is still exported
  from `django_spire.testing.playwright.components`, so only imports of the module path
  need updating.
- `DJANGO_SPIRE_INTERNAL_METRIC_STATISTIC_KEY` and
  `DJANGO_SPIRE_INTERNAL_METRIC_SUB_DOMAIN_KEY` are renamed to
  `DJANGO_SPIRE_METRIC_STATISTIC_KEY` and `DJANGO_SPIRE_METRIC_SUB_DOMAIN_KEY`, the
  statistic and sub-domain that metric click tracking records against. A project that
  still sets the old names silently loses its tracking target; rename them in settings.

### Features

- New `RemoteClickMiddleware`
  (`django_spire.metric.domain.statistic.middleware.remote`) for sites that track clicks
  without running the metric database themselves: each tracked click (same rules as the
  local `LocalClickMiddleware`: GET, 200, `text/html`, skipping `/admin/`, `/api/`,
  and XHR) is POSTed to
  `{DJANGO_SPIRE_REMOTE_API_URL}/api/v1/metric/domain/statistic/{statistic_key}/record`
  with an `X-API-Key` header. It dispatches on a background thread by default, imports
  no `django_spire` modules (stdlib + `requests` + `django.conf` only), and is a no-op
  unless `DJANGO_SPIRE_REMOTE_API_URL`, `DJANGO_SPIRE_REMOTE_API_KEY`,
  `DJANGO_SPIRE_METRIC_STATISTIC_KEY`, and `DJANGO_SPIRE_METRIC_SUB_DOMAIN_KEY` are all
  set.
- The metric visual "Generate Stoplight" action is removed, with its
  `set_default_conditions` URL and `visual.services.factory.create_default_conditions()`.

### Changes

- A metric visual's detail card links to its statistic group and its statistic separately.
- Monthly chart labels always show the year, as `Jan 26`.
- `FormComponent` subclasses `Glue.Component` instead of importing `Component` from a
  `django-glue` internal module.
- `spire_startapp` no longer scaffolds session-backed list filtering. A generated app has:
  - no `constants.py` (it only held `LIST_FILTERING_SESSION_KEY`), no
    `<Model>ListFilterForm`, and no list filter form template;
  - a queryset that subclasses `HistoryQuerySet` alone, without `SearchQuerySetMixin`,
    `SessionFilterQuerySetMixin`, or a `bulk_filter` method;
  - list page and list items views that load `objects.active()` instead of calling
    `process_session_filter`, and no `filter_session` in the page context.
- The knowledge entry form view no longer glues an unused `entry` model.

### Fixes

- The comment modal no longer crashes on open. Its `Glue.model` call now exposes the
  `information` field at `CHANGE` access, so the comment text is editable.
- Metric charts and indicators fill their cards on signage displays and presentation
  slides. Their heights are set by `--spire-chart-height` (default `350px`) and
  `--spire-indicator-min-height` (default `240px`).
- A new visual condition, visual reference or signage presentation is added at the next
  free order position.
- A visual ignores its deleted conditions when it works out its current condition and
  gauge maximum.
- A visual with no conditions no longer shows a "No data" status badge.

### Chores

- Removed the "QuerySet Utilities" guide (`docs/app_guides/contrib/queryset.md`) from the
  docs. It described `django_spire.contrib.queryset`, which no longer exists.
- `.backplan/` is ignored by git.

## v1.1.0 - September 27, 2026

### Breaking

- Migrated from `django-glue` v1.0.1 to v1.1.0. The most visible changes:
  - `django_glue.middleware.GlueViewMiddleware` is now required as the **last** entry in
    `MIDDLEWARE` (a system check errors if it is missing or misordered).
  - Sub-services are exposed with `Glue.namespace(...)` instead of `Glue.attr(...)`;
    `@Glue.attr` now marks individual service methods the client may call.
  - `GlueResponse` takes the redirect directly (`GlueResponse(redirect={'url': ...})`)
    instead of nesting it under `result`.
  - The Alpine core is no longer loaded from the CDN: `django-glue` bundles it (with its
    morph plugin) and owns Alpine startup. The `@alpinejs/*` plugin scripts stay in
    `base.html` and register against the runtime Glue exposes.

### Features

- New `FormComponent` / `ModelFormComponent` (in `django_spire.core.glue.components`) for
  exposing a single form as a Glue component, with `Spire.modal.dispatchGlueComponent()`
  and `Spire.modal.dispatchGlueHtml()` client helpers that show Glue-rendered content in
  the dispatch modal and resolve when it closes.
- Choice fields can render HTML labels: pass `label_formatter` to `Glue.choices(...)` to
  pre-render each choice label (see the showcase `formatted_category` widget).
- Glue scroll lists (notification dropdown/list, task list, and the shared
  `glue/scroll/scroll.html`) now load pages through the queryset's own continuation with
  generation-ordered loads, so an overtaken reset or a page load in flight can no longer
  overwrite newer results. Querysets bound for scrolling accept `batch_size`.
- Metric visuals: charts now display a unit-based window (`display_unit_count` on the
  visual, defaulting to 8 days / 12 weeks / 13 months) with period labels ("Today",
  "Week to date", "Month to date"), a `value_date` browse parameter on the detail page
  for historical dates, and a distinct "no matching data" state instead of a false zero.
  Gauge, pie, and line/bar rendering were reworked (unit x-axis labels, overlapping
  labels hidden, nicer axis ceilings). The signage display page was updated to match.
- Celery admin: a state filter (standard plus observed states), human-readable state
  display, and a readable result column on the `CeleryTask` change form.

### Changes

- The `Visual.date` field was removed; visuals are always computed as of today, and the
  detail page's `value_date` parameter browses history (migrations `0007_remove_visual_date`,
  `0008_visual_display_unit_count`).
- Celery race-condition fixes: the tracker pushes state/meta to the Celery backend instead
  of writing the `CeleryTask` row directly, and `CeleryTaskService` merges the completed
  meta into the row when it polls a ready result (meta `data` is merged, not replaced).
- The help desk ticket list now exposes explicit Glue fields instead of `__all__`.
- Test project Celery app now runs with `task_acks_late`, `task_reject_on_worker_lost`,
  soft/hard time limits, and broker retry on startup.

### Fixes

- `CeleryTaskTracker.update_cumulative_progress` now raises `ValueError` (instead of
  `TypeError`) when no cumulative target was set, and clamps progress at the target.
- The Celery admin change form no longer crashes on task rows with an empty or corrupt
  result blob.

### Chores

- `playwright-limelight` (dev) is pinned from PyPI instead of a git revision.

## v1.0.4 - September 21, 2026

### Fixes

- Fixed the `Signage` displays to be more compatible with a wider variety of physical displays.

### Changes

- `Statistic` now includes the `StatisticGroup` when being referenced or generating a key for accessing via internal 
  and external API's.

## v1.0.3 - September 16, 2026

### Changes

- The search palette (Ctrl/Cmd-K) now covers the metric and API apps: domains, sub-domains, statistic groups, statistics, visuals, presentations, signages, and API access keys, each with permission-gated create commands.
- API access keys now have a detail page (user access, base permission, key hint, and created date) and the API access list page includes a recent activity log.
- Seeding now scales requested seed counts by the `SEEDING_MULTIPLIER` environment variable (default `1.0`, configured in `django_spire.contrib.seeding.seeding_settings`), with an `ignore_multiplier` flag on `Seeder` to opt a seeder out and always seed at the exact requested count.

### Fixes

- Fixed API keys with `has_super_access` being rejected by the base and user permission checks in `ApiKeySecurity.authenticate`.
- Widened the Celery task `state` field to 32 characters (previously 16) so longer states such as `RECEIVED` save correctly, with over-long states truncated with an ellipsis and states rendered as human-readable labels on the task page.
- Fixed the navigation-link click prefetch not sending the `X-Requested-With` header, which broke the click-tracking feature.
- Fixed submit button labels becoming unreadable on the primary color in dark mode (buttons now force white text).
- Deleting a domain, statistic group, or statistic now detaches its visuals (their statistic reference is cleared) instead of leaving them pointing at deleted statistics; deleting a visual now soft-deletes its conditions and references and detaches its regions and slide sections.
- Fixed visual and slide-section forms listing soft-deleted statistics/visuals as selectable options.
- Fixed the signage form allowing a slide display duration of zero seconds.

## v1.0.2 - September 9, 2026

### Fixes

- Fixed broken permission guarding for navigation links to knowledge base
- Fixed missing permission group allocation for knowledge base collections
- Fixed collections unable to be assigned no parent upon edit
- Fixed issue causing `Seeder.fake.date_between` to attemtp to make the date timezone aware 

## v1.0.1 - September 3, 2026

### Fixes

- Updated API security logic to match forms & display.
- Fixed Auth User page from displaying 2 dispatch modals.
- A required `select_widget.html` field with no placeholder no longer looks filled in while actually submitting empty.
- Glue scroll lists (`glue/scroll/scroll.html`) now bust their cached query results on reset, so a row removed or filtered out elsewhere (e.g. by a delete, or an edit that changes which list it belongs in) no longer reappears from stale cached data.

## v1.0.0 - September 2, 2026

### Overview

First stable release of the v1 line. Everything the 0.x series shipped is here (last
release: v0.32.11), rebuilt on Django 6, `django-glue` v1.0.0, and Python 3.12. v1 adds
four new framework apps (API, Celery, file, metric), a rewritten seeding system, a
service layer, an event-based activity/audit trail, a global search palette, and an
overhauled admin, navigation, and front-end stack.

### Breaking

- Migrated from `django-glue` v0.8.x to `django-glue` v1.0.0. Every glue-enabled
  template, view, and client call uses the new attribute/widget syntax; `js_url` was
  renamed to `glue_url` and moved onto the `Glue` client global.
- Minimum Python raised to 3.12; test project restructured from a flat layout to an
  app-based layout (`test_project/app/`).
- `ApiAccessLevelChoices` replaced by `ApiPermissionChoices` (level → permission), with
  granular view/add/change/delete API permissions.
- `django_spire.sync` removed (synchronization functionality dropped) and
  `django_spire.contrib.sync` with it.
- `django_spire.changelog` app removed, replaced by the `render_markdown` template tag.
- Profiling middleware removed; `django_spire.theme` app removed (theming now lives in
  `core` SCSS variables + `theme.js`).
- Seeding rewritten: `cache_enabled` removed, seeder API and configuration changed, old
  seeders must be migrated to the new field-seeder types.
- Per-app view-level auth controllers (`django_spire.auth.controller`,
  `help_desk/auth/controller.py`, etc.) removed. Use the `permission_required` decorator
  (`django_spire.auth.permissions`) instead.
- `spire_opencode` management command and bundled agent/skill files no longer ship in the
  package.
- Legacy `django_spire.core` modules relocated to the package root (`constants.py`,
  `conf.py`, `exceptions.py`, `settings.py`, `shortcuts.py`, `tools.py`, `urls.py`);
  `contrib.breadcrumb` replaced by `contrib.navigation`.
- App URL patterns are auto-discovered through `URLPATTERNS_INCLUDE` +
  `URLPATTERNS_NAMESPACE`; apps now split URL config into `urls/page_urls.py` and
  `urls/form_urls.py`.
- `distinct` query handling removed from scroll/querysets.
- Contrib helpers consolidated: `pagination`, `progress`, `performance`, `gamification`,
  `html_renderer`, `generic_views`, `help`, `choices`, and `service` were removed or
  merged into `responses`, `form`, `ordering`, and `constructor`.
- New installs must add `django_spire.history.activity.middleware.ActivityUserMiddleware`
  to `MIDDLEWARE` after `AuthenticationMiddleware` (system checks `W001`–`W003` flag it).
- `Site` object now reads `DJANGO_SITE_NAME`/`DJANGO_SITE_DOMAIN` instead of a fixed host.
- `Domain.set_delete()` overridden so deleting a domain cascades through sub-domains,
  statistic groups, and statistics.

### Features

- **`django_spire.api`** — REST API backend (django-ninja, mounted at `api/v1/`) with
  hashed API-key authentication, granular permission levels, and an access management UI.
- **`django_spire.celery`** — Celery task queue support: task manager, progress tracking,
  results, toast/detail UI, and infinite-loop detection and prevention.
- **`django_spire.file`** — generic file management: uploader/handler, extensions,
  temporary media, AJAX upload endpoints, admin, and seeding.
- **`django_spire.metric`** — metrics system:
  - `domain` — domain/sub-domain CRUD, admin panels, infinite scrolling, auto-slugged
    sub-domain keys, and seeding.
  - `statistic` — statistics grouped under a domain with daily/weekly/monthly intervals
    and number/percentage/currency values; `StatisticValue` rows per reference, indexed
    for interval/reference lookups; page-view and click tracking via
    `StatisticClickMiddleware` written by a background queue; a REST API
    (`metric/domain/statistic`) to record and read values; aggregations, retention
    pruning (`prune_metric_statistic_values`), and tracking caps.
  - `visual` — indicator, line, bar, area, pie, and gauge ECharts; threshold conditions
    with state colors and tolerance; references for dataset series; named, optionally
    live-updating visual regions rendered anywhere via `render_visual_region`.
  - `presentation` — slide-based presentations with grid-positioned sections.
  - `signage` — signage displays with ordered presentation links and a public display view.
  - `report` — report registry and rendering with sub-navigation and a print view.
- **`django_spire.contrib.rest`** — queryset-like access layer for external REST sources:
  schema/schema-set architecture, bearer auth, pagination, and prefetch support.
- **`django_spire.contrib.converters`** — convert Django models to Pydantic classes,
  data dicts, and enums.
- **`django_spire.contrib.navigation`** — navigation/breadcrumb model extracted from the
  old breadcrumb module.
- **`django_spire.contrib.chart`** — ECharts helpers for visual components.
- **Activity & audit trail** (`django_spire.history.activity`) — event-based activity
  records: automatic `created`/`updated`/`deleted` on save and soft-delete, bulk
  activities for `bulk_create`/`bulk_update`/`update`/`delete`, m2m `added`/`removed`
  activities, request-user attribution via `ActivityUserMiddleware`, and
  `activity_user()` for off-request work (Celery tasks, management commands).
- **Search palette** (`django_spire.core.search`) — Ctrl/Cmd-K global search across
  registered models and commands via a `Search` subclass registry
  (`DJANGO_SPIRE_SEARCH_REGISTRY`), with per-model searchable fields, commands, and
  permissions.
- **Seeding system overhaul** — new field seeder types (callable, custom, exclude, file,
  index, mutate, model with ordered/random foreign keys, LLM, static), seeding meta,
  init/mutate seed logic, multi-FK support, and optional faker/LLM data.
- **Infinite scrolling** — `GlueScroll` for task, domain, sub-domain, statistic, and
  notification lists with customizable scroll increments and ordering/filtering overrides.
- **Task app** — infinite nested tasks, rich task cards, task duplication, interactive
  status updates, and child lists.
- **Auth** — password change enforcement on first login, email lowercase normalization,
  user and group management pages with permission matrices, MFA page, SMS verification
  (`auth/sms`) with `DJANGO_SPIRE_AUTH_SMS_*` settings, and full password reset flows.
- **Glue widgets** — required-field red asterisks, `field-input`/`field-change`/
  `field-focus`/`field-blur` events, search-and-select and multi-search widgets, decimal
  precision, and multi-file upload support.
- **Markdown rendering** — `render_markdown` template tag with code blocks, fenced-code
  rendering, and Editor.js support, replacing the changelog app.
- **Front-end** — button loading states, slide button component, brand logo, `.woff2`
  fonts, consolidated SCSS with theme CSS variables, tightened navigation with responsive
  icons and FOUC prevention, and `preconnect`/`defer` for first-load performance.
- **Knowledge** — entity admin panels, collection navigation and reordering, entry import,
  version editor and publish flow, code blocks, SMS integration with webhook handling and
  `KnowledgeSearchRouter` intent routing, and a search-index rebuild command.
- **Help desk** — full CRUD refactor with action buttons, sorting, breadcrumbs, and a
  services layer.
- **Comment / notification / file / REST client** — CRUD pages, breadcrumbs, app
  notification list/dropdown, and AJAX endpoints.
- **Admin** — `SpireModelAdmin` (`model_class` self-configuration, auto `list_display`
  and `search_fields` that exclude secret fields, `list_select_related` population),
  admin link helpers (`admin_change_link`, `external_link`, ...), query-count guarded
  admin tests, and a Playwright walkthrough of every changelist and change form.
- **Tooling** — `spire_startapp` (interactive app generator), `spire_flush`,
  `spire_remove_migration`, `spire_compile_scss`, `prune_metric_statistic_values`, and
  `rebuild_knowledge_search_index` management commands; per-app test suites, a REST test
  app, and Playwright E2E CI.
- **New settings** — `DJANGO_SPIRE_SEARCH_REGISTRY`, `DJANGO_SPIRE_AUTH_SMS_*`,
  `DJANGO_SPIRE_DEFAULT_THEME_MODE`, `DJANGO_SPIRE_METRIC_VISUAL_REGIONS`,
  `DJANGO_SPIRE_METRIC_TRACKING_VALUES_MAX`, `DJANGO_SPIRE_METRIC_RETENTION_DAYS`,
  `DJANGO_SPIRE_METRIC_TRACKING_QUEUE_MAXSIZE`, and
  `DJANGO_SPIRE_INTERNAL_METRIC_STATISTIC_KEY`/`SUB_DOMAIN_KEY`.

### Changes

- Dependencies: `django-glue` v0.8.x → v1.0.0, `django` bumped to ≥ 6.0.6, Dandy updated
  for AI model configuration, `robit` pinned to v0.4.9.
- All buttons converted to styled template components; error pages and field/scroll
  templates rewritten.
- View and pagination code refactored to the glue v1 attribute patterns.
- Fonts switched from `.ttf` to `.woff2`; SCSS/CSS packaging consolidated and hardcoded
  colors moved to CSS variables.
- Breadcrumbs standardized across every app via the navigation module.
- Session controller hardened against redefinition and `KeyError` purges.
- Auth group permission data now loads through Glue computed attributes instead of a
  separate template-context payload.
- `multi_file_field.html`, AI chat, and knowledge views updated for `django-glue` v1.0.0.
- Infinite-scroll ordering and filtering can be left empty/overridden on the glue base
  scroll.
- Knowledge, help-desk, comment, notification, file, and REST client broken links and
  breadcrumbs fixed.

### Security

- `AuthUser` admin no longer renders `password` as a plain-text input (editing a user
  previously stored the typed value unhashed).
- MFA codes no longer appear in the `MfaCode` admin list or search, and `MfaCode` is
  read-only; codes can be deleted but not created/edited.
- `ApiAccess` can no longer be created through the admin; keys are generated and hashed
  through the API access form. `ApiAccess.permission` is editable again.
- Notification URLs pointing at `javascript:`/`data:` render as text, and external links
  carry `rel="noopener noreferrer"`.

### Fixes

- Admin `format_html` calls pass url/label as arguments (fixes `TypeError` on Django 6.0).
- Generic foreign key columns in comment, file, history, activity, and viewed admins no
  longer 500 when the related model is not registered in the admin; related objects are
  prefetched to avoid one query per row.
- `ChatMessage.intel` and `Domain`/`SubDomain` admin search no longer raise `FieldError`/
  `ValidationError`; per-row `count()` queries replaced with queryset annotations.
- Bulk tagging in knowledge admins is capped at 25 rows to avoid request timeouts;
  all-read-only admins no longer offer a blank add form.
- Decimal Glue fields accept arbitrary precision; slate select widgets no longer freeze
  the browser on foreign-key choice fields; search-and-select dropdown positioning fixed
  inside modals.
- Help-desk and metric domain/sub-domain services are no longer exposed as deletable Glue
  attributes.
- App notifications and dropdowns restored; `safe_redirect_url` adopted across domain,
  statistic, REST, and task redirects.
- Celery infinite-loop detection hardened; `SessionController` guard and purge fixed.
- Tag rendering bug in the task app, missing login-required decorators on several views,
  and mobile navigation links fixed.
- Seeder OOM issues, LLM error handling, and foreign-key seeding bugs fixed.

### Removals

- `django_spire.sync` and synchronization functionality.
- `django_spire.changelog` app.
- Profiling middleware and `django_spire.theme` app.
- Per-app auth controllers and the `spire_opencode` command.
- `ApiAccessLevelChoices` (replaced by `ApiPermissionChoices`).
- `cache_enabled` from the seeder configuration.
- `distinct` query functionality and tests.
- Hardcoded color values (migrated to CSS variables).

### Upgrade notes

1. Read the breaking-change list above before upgrading; the glue v1 migration and the
   seeding rewrite require the most rework in existing apps.
2. Add `ActivityUserMiddleware` to `MIDDLEWARE` and confirm the system checks are clean.
3. Regenerate or migrate existing seeders to the new field-seeder API.
4. Replace any `javascript:`/`data:` notification URLs and re-issue API keys (old keys
   were hashed under the previous scheme).
