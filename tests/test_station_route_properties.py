"""A station's address is one address, whatever order the feed lists it in.

Audit finding A1 was a first-seen-wins rule: the single-origin build and the
all-origins build gave the same two stations different addresses, and one of
them 404'd. The rule that replaced it is an invariant, not an example, so it is
checked here over every set of names a feed can hold: the map is total, two
stations never share an address, and the order the feed happens to list them in
cannot change the answer.
"""

from __future__ import annotations

import unittest

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from trainbudget.build.build_assets import _slug_text, station_slugs_for, with_base
from trainbudget.fares.atoc_fare_declarations import Location

MANY = settings(deadline=None, suppress_health_check=[HealthCheck.too_slow], max_examples=50)

#: Names chosen so the collisions a real feed has are generated: two spellings
#: of one name, a name that slugifies to nothing, and a name another build
#: already wrote under a different CRS.
NAMES = (
    "NOTTINGHAM",
    "Nottingham",
    "ST. IVES",
    "St Ives",
    "BIRMINGHAM NEW STREET",
    "Birmingham New Street",
    "",
    "A",
    "Ünïcode",
    "Radcliffe on Trent",
    "NEWARK NGATE",
)


def _locations() -> st.SearchStrategy[dict[str, Location]]:
    """A feed's locations, keyed by the CRS the location itself names.

    A dict whose key and record disagree is not a feed this code ever reads,
    and generating one would test the slug map against an input it cannot get.
    """
    return st.lists(
        st.tuples(
            st.text(alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ", min_size=3, max_size=3),
            st.sampled_from(NAMES),
        ),
        min_size=1,
        max_size=5,
        unique_by=lambda pair: pair[0],
    ).map(
        lambda pairs: {
            crs: Location(nlc="0000", crs=crs, name=name, group_nlc="") for crs, name in pairs
        }
    )


class StationSlugTest(unittest.TestCase):
    @MANY
    @given(_locations())
    def test_every_station_gets_one_address(self, locations: dict[str, Location]) -> None:
        slugs = station_slugs_for(locations)
        self.assertEqual(set(slugs), set(locations))

    @MANY
    @given(_locations())
    def test_two_stations_never_share_an_address(self, locations: dict[str, Location]) -> None:
        # Two stations under one address is one page overwriting another, which
        # is how the A1 defect showed itself.
        slugs = station_slugs_for(locations)
        self.assertEqual(len(set(slugs.values())), len(slugs), slugs)

    @MANY
    @given(_locations())
    def test_an_address_is_a_path_segment(self, locations: dict[str, Location]) -> None:
        for slug in station_slugs_for(locations).values():
            self.assertRegex(slug, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
            self.assertLess(len(slug), 120)

    @MANY
    @given(_locations())
    def test_the_feed_s_order_cannot_change_an_address(
        self, locations: dict[str, Location]
    ) -> None:
        reversed_input = dict(reversed(list(locations.items())))
        self.assertEqual(station_slugs_for(locations), station_slugs_for(reversed_input))

    @MANY
    @given(_locations())
    def test_a_station_whose_name_is_unique_is_named_by_that_name(
        self, locations: dict[str, Location]
    ) -> None:
        # Two spellings that slugify the same are not unique names, however
        # different the strings are: the address is the slug, not the name.
        bases = [_slug_text(location.name) for location in locations.values()]
        slugs = station_slugs_for(locations)
        for crs, location in locations.items():
            if bases.count(_slug_text(location.name)) == 1:
                self.assertEqual(slugs[crs], _slug_text(location.name))


class WithBaseTest(unittest.TestCase):
    @MANY
    @given(st.text(alphabet="abcdefghijklmnopqrstuvwxyz/", min_size=1, max_size=6))
    def test_a_path_under_no_base_is_itself(self, path: str) -> None:
        self.assertEqual(with_base("", "/" + path), "/" + path)

    @MANY
    @given(
        st.text(alphabet="abcdefghijklmnopqrstuvwxyz-", min_size=1, max_size=8),
        st.from_regex(r"[a-z]{1,6}(?:/[a-z]{1,6}){0,2}", fullmatch=True),
    )
    def test_a_base_path_prefixes_an_internal_link(self, base: str, path: str) -> None:
        # A link that loses its base path is a 404 on every host that does not
        # serve the site at its root, which is the class ADR-0024 covers.
        joined = with_base("/" + base, "/" + path)
        self.assertTrue(joined.startswith("/" + base))
        self.assertTrue(joined.endswith("/" + path))
        self.assertNotIn("//", joined)


if __name__ == "__main__":
    unittest.main()
