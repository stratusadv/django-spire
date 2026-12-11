from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from playwright.sync_api import expect

from test_project.app.showcase.tests.factories import (
    create_test_showcase_category,
    create_test_showcase_tag,
)
from test_project.app.showcase.tests.test_e2e import (
    close_multi_picker,
    field_widget,
    open_multi_picker,
    open_showcase_form,
    single_select_trigger,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from limelight import Demo
    from playwright.sync_api import Locator, Page

pytestmark = [pytest.mark.e2e, pytest.mark.playwright]


def _scroll_listbox_to_bottom(listbox: Locator) -> None:
    listbox.evaluate('el => { el.scrollTop = el.scrollHeight; }')


class TestChoiceWidgetInfiniteScroll:
    def test_single_search_widget_infinite_scrolls_unfiltered_and_searched_choices(
        self, page: Page, demo_start: Callable[..., Demo], transactional_db: None
    ) -> None:
        del transactional_db

        for index in range(1, 36):
            create_test_showcase_category(name=f'Category {index:02d}')

        demo = demo_start()
        open_showcase_form(demo, page)

        widget = field_widget(page, 'Category')
        trigger = single_select_trigger(page, 'Category')
        trigger.click()

        listbox = widget.locator('[role="listbox"]')
        options = listbox.locator('[data-choice-item]')
        load_more_button = listbox.locator('[data-load-more-choices]')

        expect(options).to_have_count(25)
        expect(load_more_button).to_be_visible()

        _scroll_listbox_to_bottom(listbox)

        expect(options).to_have_count(35)
        expect(load_more_button).to_be_hidden()

        option_35 = listbox.locator('[data-choice-item]', has_text='Category 35')
        expect(option_35).to_be_visible()
        option_35.click()
        expect(trigger).to_have_value('Category 35')

        trigger.click()
        widget.locator('input.form-control-sm').fill('Category')

        expect(options).to_have_count(25)
        expect(load_more_button).to_be_visible()

        _scroll_listbox_to_bottom(listbox)

        expect(options).to_have_count(35)
        expect(load_more_button).to_be_hidden()

    def test_multi_search_widget_infinite_scrolls_and_selects_across_pages(
        self, page: Page, demo_start: Callable[..., Demo], transactional_db: None
    ) -> None:
        del transactional_db

        for index in range(1, 36):
            create_test_showcase_tag(name=f'Tag {index:02d}')

        demo = demo_start()
        open_showcase_form(demo, page)

        widget = field_widget(page, 'Search tags')
        open_multi_picker(widget)

        listbox = widget.locator('[role="listbox"]')
        options = listbox.locator('[data-choice-item]')
        load_more_button = listbox.locator('[data-load-more-choices]')

        expect(options).to_have_count(25)
        expect(load_more_button).to_be_visible()

        _scroll_listbox_to_bottom(listbox)

        expect(options).to_have_count(35)
        expect(load_more_button).to_be_hidden()

        listbox.locator('[data-choice-item]', has_text='Tag 01').click()
        listbox.locator('[data-choice-item]', has_text='Tag 35').click()
        close_multi_picker(widget)

        expect(widget.locator('button.form-control .badge')).to_have_text(['Tag 01', 'Tag 35'])
