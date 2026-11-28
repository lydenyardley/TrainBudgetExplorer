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

from hypothesis import HealthCheck, assume, given, settings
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
    @MANY
    @given(_call())
    def test_a_set_down_only_call_cannot_be_boarded(self, call: CallingPoint) -> None:
        if call.public_arrival is not None and call.public_departure is None:
            self.assertIsNone(
                call.board,
                "a call that publishes only an arrival let a journey start there",
            )

    @MANY
    @given(_call())
    def test_a_pick_up_only_call_cannot_be_alighted(self, call: CallingPoint) -> None:
        if call.public_departure is not None and call.public_arrival is None:
            self.assertIsNone(call.alight)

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

    @MANY
    @given(_call())
    def test_a_boarded_call_is_one_the_reader_can_use(self, call: CallingPoint) -> None:
        # Whatever the fallback does, a clock the page prints is either a
        # published time or a working one, never neither.
        if call.board is not None:
            self.assertIn(call.board, {call.public_departure, call.departure})
        if call.alight is not None:
            self.assertIn(call.alight, {call.public_arrival, call.arrival})


@st.composite
def _one_train(draw: st.DrawFn) -> tuple[int, int]:
    departure = draw(st.integers(min_value=300, max_value=1200))
    leg = draw(st.integers(min_value=1, max_value=200))
    assume(departure + leg < 1440)
    return departure, leg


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
