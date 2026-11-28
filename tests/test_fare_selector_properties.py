"""What the page may quote, for every fare the catalogue can describe.

Each of these generalizes a defect this project has already fixed: a fare the
catalogue calls NOT FOR TRAVEL reaching a page through the return selector's
missing guard, a tour operator's 999.00 placeholder being quoted as a price, a
corporate or staff ticket being offered, a family ticket being priced as though
one adult could hold it, and a discount applied where the .DIS table says X.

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
    ADVANCE_REASON,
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
NOT_STANDARD_SINGLE = "ticket_is_not_a_standard_single"
NOT_STANDARD_RETURN = "ticket_is_not_a_standard_return"
REASONS = frozenset(
    {
        None,
        CONDITIONAL_REASON,
        ADVANCE_REASON,
        PLACEHOLDER_REASON,
        NOT_FOR_SALE_REASON,
        NOT_STANDARD_SINGLE,
        NOT_STANDARD_RETURN,
    }
)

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


def _fare() -> st.SearchStrategy[Fare]:
    return st.builds(
        Fare,
        ticket_code=st.sampled_from(CODES) | st.text(max_size=3),
        pence=st.sampled_from(sorted(SENTINEL_FARE_PENCE))
        | st.integers(min_value=0, max_value=100_000),
        restriction_code=st.sampled_from(["", "0", "1", "2A", "X1"]),
    )


class SelectorReasonTest(unittest.TestCase):
    @MANY
    @given(_fare(), _ticket())
    def test_a_reason_is_one_the_page_knows(self, fare: Fare, ticket: TicketType) -> None:
        self.assertIn(SINGLE(fare, ticket), REASONS)
        self.assertIn(RETURN(fare, ticket), REASONS)

    @MANY
    @given(st.sampled_from(sorted(SENTINEL_FARE_PENCE)))
    def test_a_sentinel_price_is_never_quoted(self, pence: int) -> None:
        # 999.00 and its siblings are the catalogue saying "no price here", and
        # one reached a page as a fare before it was named.
        placeheld = Fare(ticket_code="SDR", pence=pence, restriction_code="")
        self.assertEqual(SINGLE(placeheld, _single()), PLACEHOLDER_REASON)
        self.assertEqual(RETURN(placeheld, _return()), PLACEHOLDER_REASON)

    @MANY
    @given(st.sampled_from(["ITX PLACEHOLDER", "ITX", "ITX SGL", "SAVER ITX R"]))
    def test_a_placeholder_name_is_never_quoted(self, name: str) -> None:
        self.assertEqual(SINGLE(CLEAN_FARE, _single(name)), PLACEHOLDER_REASON)
        self.assertEqual(RETURN(CLEAN_FARE, _return(name)), PLACEHOLDER_REASON)

    @MANY
    @given(st.sampled_from(sorted(PLACEHOLDER_TICKET_CODES)))
    def test_a_ticket_code_the_catalogue_reserves_is_never_quoted(self, code: str) -> None:
        # The guard reads the fare's code, which is the catalogue's own identity
        # for the product; the ticket record's code is a different field.
        fare = Fare(ticket_code=code, pence=1000, restriction_code="")
        self.assertEqual(SINGLE(fare, _single()), PLACEHOLDER_REASON)
        self.assertEqual(RETURN(fare, _return()), PLACEHOLDER_REASON)

    @MANY
    @given(st.sampled_from(sorted(CONDITIONAL_TICKET_CODES)))
    def test_a_conditional_ticket_needs_the_caller_to_ask_for_it(self, code: str) -> None:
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
        # called NOT FOR TRAVEL reached a page through the gap.
        self.assertEqual(
            SINGLE(CLEAN_FARE, _single(name)) == NOT_FOR_SALE_REASON,
            RETURN(CLEAN_FARE, _return(name)) == NOT_FOR_SALE_REASON,
        )
        self.assertEqual(
            SINGLE(CLEAN_FARE, _single(name)) == NOT_FOR_SALE_REASON,
            is_not_for_public_sale(name),
        )

    @MANY
    @given(_fare(), _ticket())
    def test_asking_for_more_never_refuses_more(self, fare: Fare, ticket: TicketType) -> None:
        # include_conditional and include_advance exist to widen the answer. If a
        # selector refuses a fare with both flags on, it must refuse it with them
        # off; the other direction would mean a flag is inverted, and nothing
        # else in the suite says so.
        if STRICT_SINGLE(fare, ticket) is None:
            self.assertIsNone(SINGLE(fare, ticket))
        if STRICT_RETURN(fare, ticket) is None:
            self.assertIsNone(RETURN(fare, ticket))


class SoldToOneAdultTest(unittest.TestCase):
    @MANY
    @given(
        st.integers(min_value=1, max_value=4),
        st.integers(min_value=0, max_value=4),
        st.none() | st.integers(min_value=0, max_value=4),
        st.integers(min_value=1, max_value=3),
    )
    def test_a_ticket_that_needs_a_child_is_never_one_adult_s(
        self, passengers: int, adults: int, most_adults: int | None, children: int
    ) -> None:
        ticket = TicketType(
            "FAM", "FAMILY SGL 1+1", STANDARD_CLASS, "S", False,
            min_passengers=passengers, min_adults=adults, max_adults=most_adults,
            min_children=children,
        )
        self.assertFalse(ticket.sold_to_one_adult)
        self.assertEqual(STRICT_SINGLE(CLEAN_FARE, ticket), CONDITIONAL_REASON)

    @MANY
    @given(
        st.integers(min_value=0, max_value=1),
        st.integers(min_value=0, max_value=1),
        st.none() | st.integers(min_value=1, max_value=4),
    )
    def test_a_ticket_one_adult_can_hold_is_quoted(
        self, passengers: int, adults: int, most_adults: int | None
    ) -> None:
        ticket = TicketType(
            "SDR", "ANYTIME DAY R", STANDARD_CLASS, RETURN_TYPE, False,
            min_passengers=passengers, min_adults=adults, max_adults=most_adults,
            min_children=0,
        )
        self.assertTrue(ticket.sold_to_one_adult)
        self.assertIsNone(STRICT_RETURN(CLEAN_FARE, ticket))


class UnionSelectorTest(unittest.TestCase):
    """"Every place the page can price" is its three modes and nothing else.

    The union exists so the chooser and the coverage report cannot measure
    different sets (audit A1), and its tally rides on one mode because the
    three share a loop (audit A3). Both are relations between the union and its
    parts, which is what makes them checkable over any budget rather than the
    one a test picked.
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

    @MANY
    @given(st.integers(min_value=0, max_value=200_000))
    def test_a_destination_priced_twice_is_named_once(self, budget: int) -> None:
        rows = self.db.priced_destinations_within("GRN", budget)
        self.assertEqual(len({row.crs for row in rows}), len(rows))

    @MANY
    @given(st.integers(min_value=0, max_value=200_000), st.integers(min_value=0, max_value=200_000))
    def test_a_larger_budget_keeps_every_priced_place(self, low: int, extra: int) -> None:
        cheap = {row.crs for row in self.db.priced_destinations_within("GRN", low)}
        dearer = {row.crs for row in self.db.priced_destinations_within("GRN", low + extra)}
        self.assertLessEqual(cheap, dearer)

    @MANY
    @given(st.integers(min_value=0, max_value=200_000))
    def test_the_union_counts_an_unnameable_row_once(self, budget: int) -> None:
        # The three modes share the loop that drops a destination the feed
        # cannot name, so a tally riding on all three would multiply it.
        union_tally: dict[str, int] = {}
        single_tally: dict[str, int] = {}
        self.db.priced_destinations_within("GRN", budget, tally=union_tally)
        self.db.page_destinations_within("GRN", budget, tally=single_tally)
        self.assertEqual(union_tally, single_tally)


if __name__ == "__main__":
    unittest.main()
