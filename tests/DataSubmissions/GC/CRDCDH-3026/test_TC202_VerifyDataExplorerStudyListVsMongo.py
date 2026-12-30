"""Katalon CRDCDH-3026 TC202: compare the complete Data Explorer study list with MongoDB.

Flow:
  1. Open the unfiltered Data Explorer list as Admin.
  2. Run the ReleaseStudies aggregation on the same environment.
  3. Compare the total and exact study pairs across all pages.
"""

from __future__ import annotations

import logging

import pytest

from crdc_pw.hub import Hub
from crdc_pw.pages.data_explorer_list import DataExplorerListPage
from crdc_pw.utils.data_explorer_results import diff_study_list
from crdc_pw.utils.mongo import RELEASE_STUDIES, Mongo, skip_if_mongo_unset

log = logging.getLogger("crdc_pw.tc202")

pytestmark = [pytest.mark.CRDC_DSFlow, pytest.mark.CRDC_Regression]


def test_TC202_VerifyDataExplorerStudyListVsMongo(hub: Hub) -> None:
    skip_if_mongo_unset(hub.settings)

    # 1. Use the Admin fixture and leave all studies visible.
    explorer = DataExplorerListPage(hub)
    explorer.open_settled()

    # 2. Read the expected studies before paging through the UI.
    with Mongo(hub.settings) as mongo:
        documents = mongo.aggregate("release", RELEASE_STUDIES)

    # 3. Verify every name and abbreviation, independent of sort order.
    studies = explorer.read_all_study_rows()
    problems = diff_study_list(documents, studies)
    assert not problems, "Data Explorer vs ReleaseStudies:\n" + "\n".join(problems)
    log.info("All %d Data Explorer studies match ReleaseStudies", len(studies))
