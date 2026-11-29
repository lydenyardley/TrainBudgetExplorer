"""What a call's two clocks allow, and what a journey's duration is.

The set-down-only fix and the "a station called twice keeps its first call" fix
were both found as numbers on a page: Newark North Gate 0 minutes from Grantham,
and Georgemas Junction at 513 minutes in one place and 540 in another. Both are
consequences of a rule about a call's public times, so the rule is the thing to
hold: the working time is a stand-in only at a call that publishes no time at
all.
"""

from __future__ import annotations

import tempfile
import unittest
from datetime import date
from pathlib import Path

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from trainbudget.feeds import make_synthetic_feed as feed
from trainbudget.feeds.make_synthetic_feed import build_synthetic_timetable
from trainbudget.timetable.atoc_timetable import CallingPoint, TimetableDb

MANY = settings(deadline=None, suppress_health_check=[HealthCheck.too_slow], max_examples=50)
TIMETABLE = settings(deadline=None, suppress_health_check=[HealthCheck.too_slow], max_examples=6)

CLOCK = st.none() | st.integers(min_value=0, max_value=1439)


def _call() -> st.SearchStrategy[CallingPoint]:
    return st.builds(
        CallingPoint,
        tiploc=st.just("GRNT"),
        arrival=CLOCK,
        departure=CLOCK,
        public_arrival=CLOCK,
        public_departure=CLOCK,
    )


class CallingPointClockTest(unittest.TestCase):
    # The four branches of the public-time rule, one test each, and both clocks
    # asserted in every one: the set-down half alone is what the King's Cross to
    # Leeds fix was, and a test of one clock per branch lets the other regress.
    @MANY
    @given(_call())
    def test_a_set_down_only_call_alights_at_its_arrival(self, call: CallingPoint) -> None:
        if call.public_arrival is not None and call.public_departure is None:
            self.assertEqual(call.alight, call.public_arrival)
            self.assertIsNone(
                call.board,
                "a call that publishes only an arrival let a journey start there",
            )

    @MANY
    @given(_call())
    def test_a_pick_up_only_call_boards_at_its_departure(self, call: CallingPoint) -> None:
        if call.public_departure is not None and call.public_arrival is None:
            self.assertEqual(call.board, call.public_departure)
            self.assertIsNone(call.alight, "a pick-up-only call let a journey end there")

    @MANY
    @given(_call())
    def test_a_call_with_both_public_times_uses_them(self, call: CallingPoint) -> None:
        if call.public_arrival is not None and call.public_departure is not None:
            self.assertEqual(call.alight, call.public_arrival)
            self.assertEqual(call.board, call.public_departure)

    @MANY
    @given(_call())
    def test_the_working_times_stand_in_only_where_nothing_is_published(
        self, call: CallingPoint
    ) -> None:
        if call.public_arrival is None and call.public_departure is None:
            self.assertEqual(call.alight, call.arrival)
            self.assertEqual(call.board, call.departure)


@st.composite
def _one_train(draw: st.DrawFn) -> tuple[int, int]:
    # The day's last minute is 1439 and the bounds below cannot reach it:
    # 1200 plus 200 is 1400, so every generated train arrives the same day.
    return draw(st.integers(min_value=300, max_value=1200)), draw(
        st.integers(min_value=1, max_value=200)
    )


class JourneyDurationTest(unittest.TestCase):
    @TIMETABLE
    @given(_one_train())
    def test_a_direct_journey_lasts_from_one_clock_to_the_other(self, train: tuple[int, int]) -> None:
        departure, leg = train
        hour, minute = divmod(departure, 60)
        arrive = departure + leg
        kept = feed.TIMETABLE_TRAINS
        feed.TIMETABLE_TRAINS = (
            (
                "T90001",
                ("GRNT", f"{hour:02d}{minute:02d}"),
                (),
                ("LINC", f"{arrive // 60:02d}{arrive % 60:02d}"),
                "1111111",
                "P",
            ),
        )
        try:
            with tempfile.TemporaryDirectory() as tmp:
                db = TimetableDb().load_feed(build_synthetic_timetable(Path(tmp) / "timetable"))
                journey = db.best_journey("GRN", "LCN", day=date(2026, 9, 28))
                listed = db.departures("GRN", "LCN", day=date(2026, 9, 28))
        finally:
            feed.TIMETABLE_TRAINS = kept
        self.assertIsNotNone(journey, "a train on the day was not offered")
        self.assertEqual((journey.departure, journey.arrival, journey.duration), (departure, arrive, leg))
        self.assertGreaterEqual(journey.duration, 1, "a journey of zero minutes")
        self.assertEqual([option.departure for option in listed], [departure])


if __name__ == "__main__":
    unittest.main()
