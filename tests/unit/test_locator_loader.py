"""No-browser checks that the converted YAML locators load and look up correctly.

These run without Hub or Chromium (`pytest tests/unit -m unit`). They catch a
broken catalog or a renamed Katalon path before a live smoke pays OTP.

Flow (this file):
  1. Catalog size matches the conversion report
  2. Paths used by login + TC08/TC09 + CRDCDH-4006 still resolve
  3. Missing path raises
  4. Placeholder substitution (Katalon ${role} and {role})
  5. Data View and Validation Results controls resolve for DSFlow
"""

from __future__ import annotations

import pytest

from crdc_pw.locators.loader import LocatorLoader
from crdc_pw.pages import data_submission_details as detail


@pytest.mark.unit
def test_loader_loads_converted_yaml(locators: LocatorLoader) -> None:
    """Whole locators/CRDC tree loaded; counts come from locators/CONVERSION_REPORT.md."""
    # Base conversion report + SR import/export YAML added for CRDCDH-3948.
    assert locators.yaml_file_count >= 95
    assert locators.locator_count >= 725


@pytest.mark.unit
def test_login_and_header_paths_used_by_smoke(locators: LocatorLoader) -> None:
    """XPaths the live smoke (login, header, Manage Studies/Programs, Release Notes) actually clicks."""
    # Login.gov + system-use banner
    assert "user_email" in locators.get("CRDC/Login/Login.gov_UserEmail-TxtBx")
    assert locators.get("CRDC/Login/LoginPageLogin-Btn")
    assert locators.get("CRDC/AILocators/Home/LoginDialogLogin-Btn")
    assert locators.get("CRDC/Login/Login.gov-Btn")
    assert "system-use-warning-dialog" in locators.get(
        "CRDC/AILocators/Global/SystemUseWarning/Continue-Btn"
    )
    assert locators.get("CRDC/AILocators/Global/SystemUseWarning/Warning-Dialog")

    # Desktop header (username, Manage Studies / Programs)
    assert "navbar-dropdown-name" in locators.get(
        "CRDC/AILocators/Global/Header/Desktop/UserName-Btn"
    )
    assert locators.get("CRDC/AILocators/Global/Header/Desktop/ManageStudies-Link")
    assert locators.get("CRDC/AILocators/Global/Header/Desktop/ManagePrograms-Link")

    # TC08 Manage Studies list + filters (including dropdown option placeholders)
    assert locators.get("CRDC/AILocators/Studies/List/Container")
    assert locators.get("CRDC/AILocators/Studies/List/AddStudy-Btn")
    assert locators.get("CRDC/AILocators/Studies/List/ExportStudies-Btn")
    assert locators.get("CRDC/AILocators/Studies/List/ExportStudies-Tooltip")
    assert locators.get("CRDC/AILocators/GenericTable/TableRow")
    assert locators.get("CRDC/AILocators/Studies/List/Filters/StudyName-TxtBx")
    assert locators.get("CRDC/AILocators/Studies/List/Filters/Program-Ddn")
    assert locators.get("CRDC/AILocators/Studies/List/Filters/Status-Ddn")
    assert locators.get("CRDC/AILocators/Studies/List/Filters/AccessType-Ddn")
    program = locators.get(
        "CRDC/AILocators/Studies/List/Filters/Program-Option", program="AutoTest-Program"
    )
    assert "AutoTest-Program" in program
    status = locators.get(
        "CRDC/AILocators/Studies/List/Filters/Status-Option", status="Active"
    )
    assert "status-option-Active" in status

    # TC09 Manage Programs list + filters; TC15/TC16 Add/Edit Program form
    assert locators.get("CRDC/AILocators/Programs/List/Container")
    assert locators.get("CRDC/AILocators/Programs/List/AddProgram-Btn")
    assert locators.get("CRDC/AILocators/Programs/List/Filters/ProgramName-TxtBx")
    assert locators.get("CRDC/AILocators/Programs/List/Filters/StudyName-TxtBx")
    assert locators.get("CRDC/AILocators/Programs/Detail/Container")
    assert locators.get("CRDC/AILocators/Programs/Detail/ProgramName-TxtBx")
    assert locators.get("CRDC/AILocators/Programs/Detail/Abbreviation-TxtBx")
    assert locators.get("CRDC/AILocators/Programs/Detail/Save-Btn")
    assert locators.get("CRDC/AILocators/Programs/Detail/ProgramAddedSuccess-Msg")
    assert locators.get("CRDC/AILocators/Programs/Detail/DuplicateNameError-Msg")
    status_opt = locators.get("CRDC/AILocators/Programs/Detail/Status-Option", status="Active")
    assert "Active" in status_opt
    concierge_opt = locators.get(
        "CRDC/AILocators/Programs/Detail/DataConcierge-Option", concierge="Auto Concierge"
    )
    assert "Auto Concierge" in concierge_opt

    # TC13/TC14 Add/Edit Study form
    assert locators.get("CRDC/AILocators/Studies/Detail/Container")
    assert locators.get("CRDC/AILocators/Studies/Detail/Form")
    assert locators.get("CRDC/AILocators/Studies/Detail/StudyName-TxtBx")
    assert locators.get("CRDC/AILocators/Studies/Detail/GPAName-TxtBx")
    assert locators.get("CRDC/AILocators/Studies/Detail/OpenAccess-Chkbx")
    assert locators.get("CRDC/AILocators/Studies/Detail/Save-Btn")
    program_form_opt = locators.get(
        "CRDC/AILocators/Studies/Detail/Program-Option", program="auto_program"
    )
    assert "auto_program" in program_form_opt

    # CRDCDH-4006 Release Notes (footer link + page body)
    assert locators.get("CRDC/AILocators/Global/Footer/DesktopFooter")
    assert "/release-notes" in locators.get("CRDC/AILocators/Global/Footer/ReleaseNotes-Link")
    markdown = locators.get("CRDC/AILocators/ReleaseNotes/MarkdownContent")
    assert "release-notes-markdown" in markdown
    assert "Release Notes" in markdown
    assert "release-notes-error" in locators.get("CRDC/AILocators/ReleaseNotes/ErrorAlert")

    # TC01 Manage Users / Profile permission form
    assert locators.get("CRDC/AILocators/Global/Header/Desktop/ManageUsers-Link")
    assert locators.get("CRDC/AILocators/Global/Header/Desktop/UserProfile-Link")
    assert locators.get("CRDC/AILocators/Users/List/Container")
    assert locators.get("CRDC/AILocators/Users/List/UserFilter-TxtBx")
    assert locators.get("CRDC/AILocators/GenericTable/TableRow")
    assert locators.get("CRDC/ManageUsers/ManageUsersTable-Row")
    assert locators.get("CRDC/ManageUsers/PermissionsPanel-Ddn")
    assert locators.get("CRDC/ManageUsers/PbacOptions-Chkbx")
    assert locators.get("CRDC/AILocators/GenericTable/Pagination/NextPage-Btn")
    assert locators.get("CRDC/AILocators/Users/Profile/DataCommons-Ddn")
    assert locators.get("CRDC/AILocators/Users/Profile/DataCommons-Asterisk")
    assert locators.get("CRDC/AILocators/Users/Profile/Cancel-Btn")
    assert "access-request-dialog" in locators.get("CRDC/AILocators/AccessRequest/Dialog")
    assert locators.get("CRDC/AILocators/AccessRequest/Studies-Ddn")
    assert locators.get("CRDC/AILocators/AccessRequest/Institution-TxtBx")
    assert locators.get("CRDC/AILocators/AccessRequest/Organization-Fld")

    # TC08 GC metadata VR (create DS, upload, Validation Results)
    assert locators.get("CRDC/AILocators/Global/Header/Desktop/DataSubmissions-Tab")
    assert locators.get("CRDC/AILocators/DataSubmissions/List/Table/CreateDataSubmission-Btn")
    assert locators.get("CRDC/DataSubmissions/DataSubmissionName-Link")
    assert locators.get("CRDC/DataSubmissions/ChooseFiles-Btn")
    assert locators.get("CRDC/DataSubmissions/Validate-Btn")
    assert locators.get("CRDC/DataSubmissions/Validation/ValidationResults-Tab")
    assert locators.get("CRDC/DataSubmissions/Validation/Table-Row")
    assert locators.get("CRDC/AILocators/DataSubmissions/Detail/Tabs/DataView-Tab")
    assert locators.get("CRDC/AILocators/DataSubmissions/Detail/DataView/Filters/NodeType-Ddn")
    assert locators.get("CRDC/AILocators/DataSubmissions/Detail/DataView/Filters/DeleteNodeData-Btn")
    assert locators.get("CRDC/AILocators/DataSubmissions/Detail/DataView/HeaderCheckbox-Chkbx")
    assert locators.get("CRDC/AILocators/DataSubmissions/Detail/DataView/RowCheckbox-Chkbx")
    assert locators.get("CRDC/AILocators/DataSubmissions/Detail/DataView/DeletionAlert")
    assert locators.get("CRDC/AILocators/DeleteDialog/Dialog")
    assert locators.get("CRDC/AILocators/DeleteDialog/Confirm-Btn")
    node_opt = locators.get(
        "CRDC/AILocators/DataSubmissions/Detail/DataView/Filters/NodeType-Option", node="program"
    )
    assert "program" in node_opt

    # CRDCDH-3948 Submission Request form (TC01)
    assert locators.get("CRDC/AILocators/Global/Header/Desktop/SubmissionRequests-Tab")
    assert locators.get("CRDC/AILocators/SubmissionRequests/List/Container")
    assert locators.get("CRDC/SubmissionRequest/Start_a_SubmissionRequest-Btn")
    assert locators.get("CRDC/AILocators/SubmissionRequests/StatusBar/Status-Lbl")
    assert locators.get("CRDC/AILocators/SubmissionRequests/Form/Navigation/Save-Btn")
    assert "submission-form-save-button" in locators.get(
        "CRDC/AILocators/SubmissionRequests/Form/Navigation/Save-Btn-TooltipTrigger"
    )
    assert locators.get("CRDC/AILocators/SubmissionRequests/Form/ExportForm/ExportForm-Btn")
    assert locators.get("CRDC/AILocators/SubmissionRequests/Form/ImportForm/ImportForm-Btn")
    assert locators.get("CRDC/AILocators/SubmissionRequests/Form/ImportDialog/Upload-Input")
    assert locators.get("CRDC/AILocators/SubmissionRequests/Form/SectionA/PI-Address-TxtBx")
    assert locators.get("CRDC/AILocators/Global/Notistack-Snackbar")
    assert locators.get("CRDC/AILocators/SubmissionRequests/List/View-Btn")
    assert "reopen-application-button" in locators.get(
        "CRDC/AILocators/SubmissionRequests/List/Reopen-Btn"
    )
    assert locators.get("CRDC/AILocators/SubmissionRequests/List/Filters/ResetFilters-Btn")
    assert locators.get("CRDC/AILocators/SubmissionRequests/Form/Review/ProgressBar-Review")
    assert locators.get("CRDC/AILocators/SubmissionRequests/Form/Navigation/Inquire-Btn")
    inquire_confirm = locators.get(
        "CRDC/AILocators/SubmissionRequests/InquireDialog/ConfirmInquire-Btn"
    )
    assert "Confirm" in inquire_confirm
    assert "dialog" in inquire_confirm
    inquire_cancel = locators.get(
        "CRDC/AILocators/SubmissionRequests/InquireDialog/Cancel-Btn"
    )
    assert "Cancel" in inquire_cancel
    assert "Return request to user" in inquire_cancel
    assert "export-submission-request-button" in locators.get(
        "CRDC/AILocators/SubmissionRequests/Form/ExportForm/DownloadPdf-Btn"
    )
    assert "status-bar-history-dialog" in locators.get(
        "CRDC/AILocators/SubmissionRequests/StatusBar/History-Dialog"
    )
    assert "history-item-" in locators.get(
        "CRDC/AILocators/SubmissionRequests/StatusBar/History-Item-Status"
    )
    assert locators.get("CRDC/AILocators/DataSubmissions/HistoryDialog/Close-Btn")

    # CRDCDH-3952 Section D date tooltips
    assert "section-d-targeted-data-submission-delivery-date" in locators.get(
        "CRDC/AILocators/SubmissionRequests/Form/SectionD/TargetedDeliveryDate-TooltipTrigger"
    )
    assert "Toggle Tooltip" in locators.get(
        "CRDC/AILocators/SubmissionRequests/Form/SectionD/ExpectedPubDate-TooltipTrigger"
    )
    assert locators.get("CRDC/AILocators/SubmissionRequests/Form/Review/ProgressBar-SectionD")


@pytest.mark.unit
def test_data_view_controls(locators: LocatorLoader) -> None:
    """Resolve the export and delete controls and the multi-word data file option without a browser."""
    for key in (
        detail._DV_PAGINATION,
        detail._DV_EXPORT,
        detail._DV_EXPORT_TOOLTIP,
        detail.VR_EXPORT,
        detail.VR_EXPORT_TOOLTIP,
        detail._DV_DELETE,
        detail._DV_DELETE_TOOLTIP,
    ):
        assert locators.get(key)
    assert "data file" in locators.get(detail._DV_NODE_OPTION, node="data file")


@pytest.mark.unit
def test_missing_path_raises(locators: LocatorLoader) -> None:
    """A typo in a page constant should fail here, not as a 15s Playwright timeout."""
    with pytest.raises(KeyError, match="Locator not found"):
        locators.get("CRDC/DoesNotExist/Missing-Btn")


@pytest.mark.unit
def test_katalon_placeholder_substitution(locators: LocatorLoader) -> None:
    """YAML still uses Katalon ${role}; loader must splice the value into the XPath."""
    xpath = locators.get("CRDC/ManageUsers/RoleDdn-Option", role="Admin")
    assert xpath == "//li[text()='Admin']"


@pytest.mark.unit
def test_brace_placeholder_substitution(locators: LocatorLoader) -> None:
    """Same path also accepts Python-style {role} kwargs."""
    xpath = locators.get("CRDC/ManageUsers/RoleDdn-Option", role="Submitter")
    assert "Submitter" in xpath
