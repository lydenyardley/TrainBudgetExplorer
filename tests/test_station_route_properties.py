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

from trainbudget.build.build_assets import station_slugs_for, with_base
from trainbudget.fares.atoc_fare_declarations import Location

MANY = settings(deadline=None, suppress_health_check=[HealthCheck.too_slow], max_examples=50)

#: Names chosen so the collisions a real feed has are generated, two spellings
#: of one name and a name that slugifies to nothing, beside the address each one
#: gets when it stands alone. The table is the public answer ``station_slugs_for``
#: gives for a one-station feed, so the slug rule is pinned without reaching into
#: the private function that applies it.
ADDRESSES = {
    "NOTTINGHAM": "nottingham",
    "Nottingham": "nottingham",
    "ST. IVES": "st-ives",
    "St Ives": "st-ives",
    "BIRMINGHAM NEW STREET": "birmingham-new-street",
    "Birmingham New Street": "birmingham-new-street",
    "": "station",
    "A": "a",
    "Ünïcode": "n-code",
    "Radcliffe on Trent": "radcliffe-on-trent",
    "NEWARK NGATE": "newark-ngate",
}


def _locations() -> st.SearchStrategy[dict[str, Location]]:
    """A feed's locations, keyed by the CRS the location itself names.

    A dict whose key and record disagree is not a feed this code ever reads,
    and generating one would test the slug map against an input it cannot get.
    """
    return st.dictionaries(
        st.text(alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ", min_size=3, max_size=3),
        st.sampled_from(sorted(ADDRESSES)),
        min_size=1,
        max_size=5,
    ).map(
        lambda names: {
            crs: Location(nlc="0000", crs=crs, name=name, group_nlc="")
            for crs, name in names.items()
        }
    )


class StationSlugTest(unittest.TestCase):
    @MANY
    @given(_locations())
    def test_each_station_gets_one_usable_address(self, locations: dict[str, Location]) -> None:
        slugs = station_slugs_for(locations)
        self.assertEqual(set(slugs), set(locations), "a station has no address")
        # Two stations under one address is one page overwriting another, which
        # is how the A1 defect showed itself.
        self.assertEqual(len(set(slugs.values())), len(slugs), slugs)
        for slug in slugs.values():
            self.assertRegex(slug, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
            self.assertLess(len(slug), 120)

    @MANY
    @given(_locations())
    def test_the_feed_s_order_cannot_change_an_address(
        self, locations: dict[str, Location]
    ) -> None:
        slugs = station_slugs_for(locations)
        self.assertTrue(slugs, "an empty map would make this order test pass for free")
        reversed_input = dict(reversed(list(locations.items())))
        self.assertEqual(slugs, station_slugs_for(reversed_input))

    def test_a_station_alone_is_addressed_by_its_name(self) -> None:
        # Two spellings that slugify the same are not unique names, however
        # different the strings are: the address is the slug, not the name.
        for name, address in ADDRESSES.items():
            with self.subTest(name=name):
                alone = {"AAA": Location(nlc="0000", crs="AAA", name=name, group_nlc="")}
                self.assertEqual(station_slugs_for(alone), {"AAA": address})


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
