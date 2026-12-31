"""Synthetic fixture for direct released 0.59/0.65 -> 0.66. No user data."""
from migration_fixture065 import (FILES,COMMON_KEYS,EXTRA_KEYS,SEED_COMMON,SEED_EXTRA,
                                   VERIFY_COMMON,VERIFY_EXTRA)
BASELINES={59:"b85d27c08964e977de19f735b5fcadf8be6036cf",65:"4cf7fe0e089f295bfcce76f534cabaeb734c5db7"}
# Legacy catalogs are explicit: current 0.66 catalog is independently gated.
CATALOG=(("Pokaz polecenia 0.65","Wybierz temat nowych poleceń Boba 0.65."),
         ("Pokaz polecenia 0.65 rozmowa","Wróć do programu koszt.html"))
def seed(version):
 assert version in BASELINES
 return SEED_COMMON+(SEED_EXTRA if version==65 else ())
def verify(version):
 assert version in BASELINES
 return VERIFY_COMMON+(VERIFY_EXTRA if version==65 else ())+CATALOG
def keys(version):
 assert version in BASELINES
 return COMMON_KEYS+(EXTRA_KEYS if version==65 else ())
