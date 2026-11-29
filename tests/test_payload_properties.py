"""The payload reads back as itself, for every row a page can be given.

The example payloads in ``tests/test_page_output.py`` cover the shapes someone
thought to write: a station column two lists share, a railcard map in one order
and then another, a departure list. What ``encode_payload`` decides depends on
combinations no fixture names: whether every fare list agrees on a station's
columns, whether the party price is twice the adult price on every row, which
codec a ticket list needs. A row that survives one combination and not another
is invisible to an example test, and this project has fixed that class once
already (ADR-0069, and the byte gate that measured a payload it was not
naming).
"""

from __future__ import annotations

import json
import unittest

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from trainbudget.build.build_payload import decode_payload, encode_payload

#: Encode walks every fare list several times. Twenty examples cross both sides
#: of every branch the packer has and cost about a second on the 29 November
#: 2026 machine, most of it the process rather than the examples.
MANY = settings(deadline=None, suppress_health_check=[HealthCheck.too_slow], max_examples=20)

RAILCARD_STATES = ("eligible", "blocked", "unpriced")
RAILCARD_KEYS = ("YNG", "DIS", "TWO")

#: The places a row can name. A CRS and a name are drawn together, because the
#: feed never holds a row whose two disagree and a generator that paired them
#: independently would be testing the packer against an input no build writes.
PLACES = (("LCN", "LINCOLN"), ("NOT", "NOTTINGHAM"), ("SLP", "SLEAFORD"))


def _railcard_state() -> st.SearchStrategy[dict[str, object]]:
    return st.fixed_dictionaries(
        {
            "state": st.sampled_from(RAILCARD_STATES),
            "pricePence": st.none() | st.integers(min_value=0, max_value=100_000),
            "minimumFarePence": st.none() | st.integers(min_value=0, max_value=100_000),
            "rule": st.sampled_from(["0", "1", "2", "3"]),
        }
    )


def _railcards() -> st.SearchStrategy[dict[str, dict[str, object]] | None]:
    return st.none() | st.dictionaries(
        st.sampled_from(RAILCARD_KEYS), _railcard_state(), max_size=3
    )


@st.composite
def _ticket(draw: st.DrawFn) -> dict[str, object]:
    """One of a row's two tickets, both ends naming the same place."""
    place = draw(st.sampled_from(PLACES))
    ticket = {
        "ticket": draw(st.sampled_from(["SDR", "CDS", "CDR", "SDS"])),
        "fromCrs": "GRN",
        "fromName": "GRANTHAM",
        "toCrs": place[0],
        "toName": place[1],
        "adultPence": draw(st.integers(min_value=0, max_value=100_000)),
    }
    if draw(st.booleans()):
        ticket["extra"] = draw(st.integers(min_value=0, max_value=10))
    return ticket


def _departures() -> st.SearchStrategy[list[dict[str, object]]]:
    return st.lists(
        st.fixed_dictionaries(
            {
                "depart": st.integers(min_value=0, max_value=1439),
                "arrive": st.integers(min_value=0, max_value=2000),
                "changes": st.integers(min_value=0, max_value=2),
            },
            optional={"legs": st.lists(st.integers(min_value=0, max_value=300), max_size=2)},
        ),
        max_size=3,
    )


@st.composite
def _fare_row(draw: st.DrawFn, crs: str, name: str) -> dict[str, object]:
    """One row of a fare list, with the party price sometimes not double.

    A party price of twice the adult price is the case the page derives instead
    of carrying; three times it is the case where the derivation must not run.
    """
    adult = draw(st.integers(min_value=0, max_value=100_000))
    factor = draw(st.sampled_from([2, 2, 1, 3, 9]))
    return {
        "crs": crs,
        "name": name,
        "adultPence": adult,
        "partyPence": adult * factor,
        "destinationTypes": draw(st.lists(st.sampled_from(["city", "town", "heritage"]), max_size=2)),
        "railcards": draw(_railcards()),
        "tickets": draw(st.none() | st.lists(_ticket(), max_size=2)),
        "departures": draw(st.none() | _departures()),
    }


@st.composite
def _payload(draw: st.DrawFn) -> dict[str, object]:
    places = draw(
        st.lists(
            st.sampled_from(PLACES), min_size=1, max_size=3, unique_by=lambda place: place[0]
        )
    )
    destinations = [
        draw(_fare_row(crs, name))
        for crs, name in places[: draw(st.integers(1, len(places)))]
    ]
    singles = [
        draw(_fare_row(crs, name))
        for crs, name in places[: draw(st.integers(0, len(places)))]
    ]
    return {
        "origin": {"crs": "GRN", "name": "GRANTHAM"},
        "adults": draw(st.sampled_from([1, 2, 3])),
        "destinations": destinations,
        "singleDestinations": singles,
        "stations": [
            {"name": name.title(), "crs": crs, "href": f"/from/{crs.lower()}/"}
            for crs, name in places
        ],
    }


class PayloadRoundTripTest(unittest.TestCase):
    @MANY
    @given(_payload())
    def test_the_page_reads_back_what_the_build_wrote(self, payload: dict[str, object]) -> None:
        # The page receives JSON text, so a tuple or a frozenset that survived
        # encode would not survive the host. Reading through dumps is the path
        # every reader of the page takes, and an exact match covers the row
        # order and count that a separate assertion would only restate.
        encoded = encode_payload(payload)
        # An encoder that handed the payload back unpacked would round trip too,
        # so this says the table was built before the values are compared.
        self.assertIsInstance(
            encoded["destinations"], dict, "encode returned the payload unpacked"
        )
        self.assertEqual(decode_payload(json.loads(json.dumps(encoded))), payload)


class PartyPriceTest(unittest.TestCase):
    @MANY
    @given(st.integers(min_value=1, max_value=100_000), st.sampled_from([1, 2, 3, 9]))
    def test_only_a_party_of_two_is_read_back_by_doubling(self, adult: int, party: int) -> None:
        # The page multiplies the adult price when every fare row is a party of
        # two, and that is 27 KB of the Grantham page's 1.3 MB. A party of three
        # must arrive whole, because a page that derived anyway would quote
        # three at the price of two.
        payload = {
            "adults": party,
            "destinations": [
                {"crs": crs, "name": name, "adultPence": adult, "partyPence": adult * party}
                for crs, name in (("LCN", "LINCOLN"), ("NOT", "NOTTINGHAM"))
            ],
        }
        encoded = encode_payload(payload)
        self.assertEqual(
            "partyPence" in (encoded["destinations"].get("derived") or []), party == 2
        )
        self.assertEqual(
            [row["partyPence"] for row in decode_payload(encoded)["destinations"]],
            [adult * party] * 2,
        )


if __name__ == "__main__":
    unittest.main()
