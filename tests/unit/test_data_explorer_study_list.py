"""Data Explorer study list checks without a browser or database.

Flow:
  1. Compare release documents with study rows, including duplicates and empty lists.
  2. Exercise pagination with simulated page ranges, missing rows and changing totals.
"""

from unittest.mock import Mock

import pytest

from crdc_pw.pages.data_explorer_list import DataExplorerListPage
from crdc_pw.utils.data_explorer_results import diff_study_list
from crdc_pw.utils.table_helpers import DisplayedRows

pytestmark = pytest.mark.unit


def test_study_pairs_ignore_order_and_trim_mongo_values() -> None:
    """Match distinct Mongo pairs without treating null as the string 'None'."""
    documents: list[dict[str, str | None]] = [
        {"studyName": " Alpha ", "studyAbbreviation": " A "},
        {"studyName": "Beta", "studyAbbreviation": None},
        {"studyName": "Alpha", "studyAbbreviation": "A"},
    ]
    assert diff_study_list(documents, [("Beta", ""), ("Alpha", "A")]) == []


def test_study_list_reports_both_sides_of_a_mismatch() -> None:
    """An equal total cannot mask an incorrect study abbreviation."""
    documents = [{"studyName": "Alpha", "studyAbbreviation": "A"}]
    assert diff_study_list(documents, [("Alpha", "B")]) == [
        "Missing from UI: [('Alpha', 'A')]",
        "Unexpected in UI: [('Alpha', 'B')]",
    ]


def test_duplicate_study_rows_are_not_collapsed() -> None:
    """A duplicate UI study must fail even when the unique pairs match."""
    documents = [{"studyName": "Alpha", "studyAbbreviation": "A"}]
    assert diff_study_list(documents, [("Alpha", "A")] * 2) == [
        "Study count: Mongo 1, UI 2",
        "Duplicate in UI: [('Alpha', 'A')]",
    ]


def test_empty_list_requires_an_explicit_zero_total() -> None:
    """A missing pagination label is not an empty study list."""
    page = Mock(spec=DataExplorerListPage)
    page.read_displayed_rows.return_value = None
    with pytest.raises(AssertionError, match="study total"):
        DataExplorerListPage.read_all_study_rows(page)
    page.read_displayed_rows.return_value = DisplayedRows(0, 0, 0)
    page.read_table_rows.return_value = []
    assert diff_study_list([], DataExplorerListPage.read_all_study_rows(page)) == []
    page.go_to_next_page.assert_not_called()


def test_study_list_reads_through_last_partial_page() -> None:
    """Switch to 50 rows and keep the final study with full name and abbreviation in the right order."""
    page = Mock(spec=DataExplorerListPage)
    page.read_displayed_rows.side_effect = [
        DisplayedRows(1, 20, 51), DisplayedRows(1, 50, 51), DisplayedRows(51, 51, 51),
    ]
    rows = [[f" S{i} ", f" Study {i} ", "CDS"] for i in range(51)]
    page.read_table_rows.side_effect = [rows[:50], rows[50:]]
    assert DataExplorerListPage.read_all_study_rows(page) == [(f"Study {i}", f"S{i}") for i in range(51)]
    page.change_rows_per_page.assert_called_once_with(50)
    page.go_to_next_page.assert_called_once_with()


@pytest.mark.parametrize("second", [DisplayedRows(1, 1, 2), DisplayedRows(2, 2, 3)])
def test_study_list_rejects_unstable_pages(second: DisplayedRows) -> None:
    """Fail if the page stalls or the total changes during collection."""
    page = Mock(spec=DataExplorerListPage)
    first = DisplayedRows(1, 1, 2)
    page.read_displayed_rows.side_effect = [first, first, second]
    page.read_table_rows.return_value = [["A", "Alpha"]]
    with pytest.raises(AssertionError, match="pagination|total changed"):
        DataExplorerListPage.read_all_study_rows(page)
    page.change_rows_per_page.assert_not_called()
    page.go_to_next_page.assert_called_once_with()


def test_study_list_rejects_a_short_page() -> None:
    """A partial read must not look like a complete table."""
    page = Mock(spec=DataExplorerListPage)
    page.read_displayed_rows.return_value = DisplayedRows(1, 2, 2)
    page.read_table_rows.return_value = [["A", "Alpha"]]
    with pytest.raises(AssertionError, match="pagination"):
        DataExplorerListPage.read_all_study_rows(page)
