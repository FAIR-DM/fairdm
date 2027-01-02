"""Tests that the searches a list runs are served by the trigram indexes."""

import pytest
from django.db import connection
from mvp.filters import SearchFilter

from fairdm.contributors.models import Contributor
from fairdm.core.measurement.models import Measurement
from fairdm.core.sample.models import Sample
from fairdm.core.searching import SearchFields

pytestmark = pytest.mark.django_db


def plan(queryset):
    """Return PostgreSQL's plan for the queryset, with a sequential scan ruled out."""
    # Unordered, so the planner is not drawn to an index that returns rows in an order.
    sql, params = queryset.order_by().query.sql_with_params()
    with connection.cursor() as cursor:
        cursor.execute("SET LOCAL enable_seqscan = off")
        cursor.execute("SET LOCAL enable_indexscan = off")
        cursor.execute(f"EXPLAIN {sql}", params)
        return "\n".join(row[0] for row in cursor.fetchall())


class TestTrigramIndexes:
    def test_a_search_over_fields_of_one_table_reads_an_index_for_each_field(self):
        searches = {
            Sample: SearchFields.sample,
            Measurement: SearchFields.measurement,
            # A person's name fields sit on the contributor table. Searching through the
            # person table adds a join whose own index scans change with the table's
            # statistics, and would be counted as a field's.
            Contributor: SearchFields.person,
        }

        unserved = {}
        for model, fields in searches.items():
            queryset = SearchFilter(fields=fields).filter(
                model._base_manager.all(), "abc"
            )
            scans = plan(queryset).count("Bitmap Index Scan on")
            if scans < len(fields):
                unserved[model.__name__] = scans

        assert unserved == {}
