"""
A car for every level that wins all three stars, and how it's driven. The build checks
each one fits its level; rattletrap.test.ts drives them in the real physics, so a level
(or a change to a part's numbers) that can't be won is caught.

parts: [across, down, kind, turn], as a car is saved. drive: what the driver does:
  "gas": the Right key, held while the car's slower than this (pixels a step; 99 is always)
  "fans": the x (in meters) each time Up is pressed, to switch them on or off
  "rockets": the x (in meters) each one's set off at
"""


def car(rows, turns=None):
    """A car drawn with letters, one row of the grid a string."""
    kinds = {"D": "driver", "C": "crate", "S": "steel", "o": "wheel", "O": "tire", "M": "motor", "F": "fan", "R": "rocket", "B": "balloon",
             "G": "spring", "A": "umbrella", "N": "snow", "U": "drum", "P": "paddle"}
    return [[c, r, kinds[ch], (turns or {}).get((c, r), 0)] for r, row in enumerate(rows) for c, ch in enumerate(row) if ch != " "]


CARS = [
    {"parts": car(["", "CDC", "o o"]), "drive": {}},
    {"parts": car(["", "CDM", "o o"]), "drive": {"gas": 99}},
    {"parts": car(["", "CDMC", "o  o"]), "drive": {"gas": 3}},
    {"parts": car(["", "CDMC", "O  O"]), "drive": {"gas": 99}},
    {"parts": car(["", "MDSS", "O  O"]), "drive": {"gas": 4}},
    {"parts": car(["", "CDF", "o o"]), "drive": {"fans": [0, 46, 66]}},
    {"parts": car(["", "", "SDSM", "O  O"]), "drive": {"gas": 99}},
    {"parts": car(["", "RDMC", "o  o"]), "drive": {"gas": 99, "rockets": [29]}},
    {"parts": car(["", " BB", "CDMC", "o  o"]), "drive": {"gas": 99}},
    {"parts": car(["", "", "MDMSS", "O   O"]), "drive": {"gas": 99}},
    {"parts": car(["", "BBB", "FDM", "o o"]), "drive": {"gas": 99, "fans": [0]}},
    {"parts": car(["", "", "CDMC", "O  O"]), "drive": {"gas": 99}},
    {"parts": car(["", "CDM", "N N"]), "drive": {"gas": 99}},
    {"parts": car(["", "CDM", "N N"]), "drive": {"gas": 99}},
    {"parts": car(["", "CDMS", "N  N"]), "drive": {"gas": 99}},
    {"parts": car(["", "CDM", "G G", "O O"]), "drive": {"gas": 99}},
    {"parts": car(["", "CDM", "G G", "O O"]), "drive": {"gas": 99}},
    {"parts": car(["A A", "CDM", "G G", "o o"]), "drive": {"gas": 99}},
    {"parts": car(["", "FDC", "o o"]), "drive": {"fans": [0]}},
    {"parts": car(["", "CDMS", "N  N"]), "drive": {"gas": 99}},
    {"parts": car(["A A", "CDM", "G G", "o o"]), "drive": {"gas": 99}},
    {"parts": car(["", "SDM", "G G", "N N"]), "drive": {"gas": 99}},
    {"parts": car(["", "A A", "CDM", "N N"]), "drive": {"gas": 99}},
    {"parts": car(["A A", "SDMS", "G  G", "N  N"]), "drive": {"gas": 99}},
    {"parts": car(["", "UDMU", "P  P"]), "drive": {"gas": 99}},
    {"parts": car(["", "UDMU", "P  P"]), "drive": {"gas": 99}},
    {"parts": car(["", "UDFU", "o  o"]), "drive": {"fans": [0]}},
    {"parts": car(["", "UDMU", "P  P"]), "drive": {"gas": 99}},
    {"parts": car(["", "UDMU", "P  P"]), "drive": {"gas": 99}},
    {"parts": car(["", "", "UDMU", "P  P"]), "drive": {"gas": 99}},
    {"parts": car(["", "A  A", "UDMU", "P  P"]), "drive": {"gas": 99}},
    {"parts": car(["", "UDMU", "G  G", "P  P"]), "drive": {"gas": 99}},
    {"parts": car(["", "UDMU", "P  P"]), "drive": {"gas": 99}},
    {"parts": car(["", "UDMU", "P  O"]), "drive": {"gas": 99}},
    {"parts": car(["", "A  A", "UDMMU", "P   P"]), "drive": {"gas": 99}},
    {"parts": car(["A  A", "UDMMU", "G   G", "P   O"]), "drive": {"gas": 99}},
]
