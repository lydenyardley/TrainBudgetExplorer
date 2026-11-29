"""What the page may quote, for every fare the catalogue can describe.

Each of these generalizes a defect this project has already fixed: a fare the
catalogue calls NOT FOR TRAVEL reaching a page through the return selector's
missing guard, a tour operator's 999.00 placeholder being quoted as a price, a
corporate or staff ticket being offered, and a family ticket being priced as
though one adult could hold it.

The example tests in ``tests/test_fare_shapes.py`` and ``tests/test_atoc_fares.py``
pin one record each. These pin the rule: any fare, not the one someone wrote.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from trainbudget.fares.atoc_fare_declarations import (
    CONDITIONAL_REASON,
    CONDITIONAL_TICKET_CODES,
    PLACEHOLDER_TICKET_CODES,
    RETURN_TYPE,
    SENTINEL_FARE_PENCE,
    STANDARD_CLASS,
    Fare,
    TicketType,
    is_not_for_public_sale,
)
from trainbudget.fares.atoc_fares import FaresDb
from trainbudget.feeds.make_synthetic_feed import build_synthetic_feed

MANY = settings(deadline=None, suppress_health_check=[HealthCheck.too_slow], max_examples=50)

PLACEHOLDER_REASON = "ticket_is_a_catalogue_placeholder"
NOT_FOR_SALE_REASON = "ticket_is_not_for_public_sale"

#: Names the catalogue really uses, and the markers the guard is written around.
NAMES = (
    "ANYTIME DAY R",
    "OFF-PEAK R",
    "SUPER OFF-PEAK SGL",
    "ADVANCE SINGLE",
    "NOT FOR TRAVEL",
    "NOT FOR SALE",
    "STAFF TRAVEL",
    "CORPORATE",
    "STANDARD PREMIUM",
    "ITX PLACEHOLDER",
    "FAMILY SGL 1+1",
    "CHILD SINGLE",
)

CODES = ("SDR", "CDR", "SDS", "CDS", "XAR", "8AE", "ITX", "ZZZ")

#: A fare with nothing wrong with it, so a property can vary the one field it
#: is about without a sentinel price or a placeholder name answering first.
CLEAN_FARE = Fare(ticket_code="SDR", pence=1000, restriction_code="")


class _Rules:
    """A restriction index that refuses nothing, so the fare is the only input.

    The selectors ask the index two questions. Answering both with False makes
    every rejection below the selector's own, which is what these properties
    are about; the restriction half has its own tests.
    """

    parsed_records = 0

    def requires_another_ticket(self, code: str) -> bool:
        return False

    def binds_to_date_and_train(self, code: str) -> bool:
        return False


SINGLE = FaresDb._displayable_single_rejection(_Rules(), include_conditional=True, include_advance=True)
RETURN = FaresDb._displayable_return_rejection(_Rules(), include_conditional=True)
STRICT_SINGLE = FaresDb._displayable_single_rejection(_Rules())
STRICT_RETURN = FaresDb._displayable_return_rejection(_Rules())


def _single(name: str = "ANYTIME DAY R", code: str = "SDR") -> TicketType:
    return TicketType(code, name, STANDARD_CLASS, "S", False)


def _return(name: str = "ANYTIME DAY R", code: str = "SDR") -> TicketType:
    return TicketType(code, name, STANDARD_CLASS, RETURN_TYPE, False)


def _ticket() -> st.SearchStrategy[TicketType]:
    return st.builds(
        TicketType,
        code=st.sampled_from(CODES),
        name=st.sampled_from(NAMES) | st.text(max_size=20),
        tkt_class=st.sampled_from([STANDARD_CLASS, "1"]),
        tkt_type=st.sampled_from(["S", "R"]),
        restricted_by_train=st.booleans(),
        min_passengers=st.integers(min_value=0, max_value=4),
        min_adults=st.integers(min_value=0, max_value=2),
        max_adults=st.none() | st.integers(min_value=0, max_value=4),
        min_children=st.integers(min_value=0, max_value=3),
    )


class SelectorMarkerTest(unittest.TestCase):
    # The four tests below read constants rather than generated fares, so they
    # are loops: a sampled_from over a set of 110 would run at most the
    # example count and say it held every member of the set.
    def test_a_sentinel_price_is_never_quoted(self) -> None:
        # 999.00 and its siblings are the catalogue saying "no price here", and
        # one reached a page as a fare before it was named.
        for pence in sorted(SENTINEL_FARE_PENCE):
            with self.subTest(pence=pence):
                placeheld = Fare(ticket_code="SDR", pence=pence, restriction_code="")
                self.assertEqual(SINGLE(placeheld, _single()), PLACEHOLDER_REASON)
                self.assertEqual(RETURN(placeheld, _return()), PLACEHOLDER_REASON)

    def test_a_placeholder_name_is_never_quoted(self) -> None:
        for name in ("ITX PLACEHOLDER", "ITX", "ITX SGL", "SAVER ITX R"):
            with self.subTest(name=name):
                self.assertEqual(SINGLE(CLEAN_FARE, _single(name)), PLACEHOLDER_REASON)
                self.assertEqual(RETURN(CLEAN_FARE, _return(name)), PLACEHOLDER_REASON)

    def test_a_ticket_code_the_catalogue_reserves_is_never_quoted(self) -> None:
        # The guard reads the fare's code, which is the catalogue's own identity
        # for the product; the ticket record's code is a different field.
        for code in sorted(PLACEHOLDER_TICKET_CODES):
            with self.subTest(code=code):
                fare = Fare(ticket_code=code, pence=1000, restriction_code="")
                self.assertEqual(SINGLE(fare, _single()), PLACEHOLDER_REASON)
                self.assertEqual(RETURN(fare, _return()), PLACEHOLDER_REASON)

    def test_a_conditional_ticket_needs_the_caller_to_ask_for_it(self) -> None:
        for code in sorted(CONDITIONAL_TICKET_CODES):
            with self.subTest(code=code):
                fare = Fare(ticket_code=code, pence=1000, restriction_code="")
                self.assertEqual(STRICT_SINGLE(fare, _single()), CONDITIONAL_REASON)
                self.assertEqual(STRICT_RETURN(fare, _return()), CONDITIONAL_REASON)
                self.assertIsNone(SINGLE(fare, _single()))
                self.assertIsNone(RETURN(fare, _return()))


class SelectorGuardParityTest(unittest.TestCase):
    @MANY
    @given(st.sampled_from(NAMES) | st.text(max_size=20))
    def test_both_selectors_read_the_catalogue_s_name_the_same_way(self, name: str) -> None:
        # The return selector once had no not-for-sale test at all, and a fare
        # called NOT FOR TRAVEL reached a page through the gap. A selector that
        # returned nothing would fail the second comparison, because the names
        # include ones the catalogue marks.
        single = SINGLE(CLEAN_FARE, _single(name)) == NOT_FOR_SALE_REASON
        self.assertEqual(single, RETURN(CLEAN_FARE, _return(name)) == NOT_FOR_SALE_REASON)
        self.assertEqual(single, is_not_for_public_sale(name))


class SoldToOneAdultTest(unittest.TestCase):
    @MANY
    @given(st.integers(min_value=1, max_value=3))
    def test_a_ticket_that_needs_a_child_is_never_one_adult_s(self, children: int) -> None:
        # A family ticket is priced for an adult with a child, so one adult
        # alone cannot hold it however well its price matches the adult fare.
        # The other passenger fields are at their blank defaults, which is what
        # a record that wrote only the child minimum reads as.
        ticket = TicketType(
            "FAM", "FAMILY SGL 1+1", STANDARD_CLASS, "S", False, min_children=children
        )
        self.assertFalse(ticket.sold_to_one_adult)
        self.assertEqual(STRICT_SINGLE(CLEAN_FARE, ticket), CONDITIONAL_REASON)


class UnionSelectorTest(unittest.TestCase):
    """Every place the page can price is its three modes and nothing else.

    The union exists so the chooser and the coverage report cannot measure
    different sets (audit A1): the chooser measured the anytime mode alone while
    King's Cross published 171 returns from the other two. The relation is
    checkable over any budget rather than the one a test picked, and a union
    that returned nothing would fail it wherever the three modes price a place.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        feed = build_synthetic_feed(
            Path(cls._tmp.name) / "fares",
            include_real_shapes=True,
            include_restrictions=True,
        )
        cls.db = FaresDb().load_feed(feed)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def _parts(self, budget: int) -> set[str]:
        return {
            row.crs
            for query in (
                self.db.page_destinations_within,
                self.db.page_single_destinations_within,
                self.db.publishable_destinations_within,
            )
            for row in query("GRN", budget)
        }

    @MANY
    @given(st.integers(min_value=0, max_value=200_000))
    def test_the_union_is_exactly_its_three_modes(self, budget: int) -> None:
        union = {row.crs for row in self.db.priced_destinations_within("GRN", budget)}
        self.assertEqual(union, self._parts(budget))


if __name__ == "__main__":
    unittest.main()
