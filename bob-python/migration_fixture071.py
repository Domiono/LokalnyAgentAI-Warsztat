"""Direct exact released 0.59/0.69/0.70 -> 0.71 synthetic fixture."""
from migration_fixture070 import *
import migration_fixture070 as legacy

BASELINES={**legacy.BASELINES,70:"fb93a7b38a586c87269f9265ae34af8543622679"}
def prior_legacy_version(version):
 assert version in BASELINES
 return 69 if version==70 else version
def seed(version):return legacy.seed(prior_legacy_version(version))
def verify(version):return legacy.verify(prior_legacy_version(version))
def keys(version):return legacy.keys(prior_legacy_version(version))
