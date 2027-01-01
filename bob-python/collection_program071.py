"""Trusted reviewed collection source/build backend; no arbitrary code or install."""
import collection_graph071 as g
from docx_program069 import toolchain
from document_program070 import inspect_fixed_built
KIND=g.KIND;STEM=g.STEM;NAMES=g.NAMES
source_goal=g.source_goal;source_archive=g.source_archive;package_for=g.package_for
def inspect_built(built,expected_source,tc=None):
    return inspect_fixed_built(built,expected_source,tc,source_goal,package_for,KIND,STEM,'pl.bob.collection.CollectionActivity')
def build_archive(raw):
    goal=source_goal(raw)
    if goal is None:raise ValueError('Niepotwierdzony program rejestru.')
    from app_build069 import build_verified
    tc=toolchain();built=build_verified(raw,NAMES,package_for(goal),KIND,STEM,tc)
    if inspect_built(built,raw,tc) is None:raise ValueError('Niepotwierdzony wynik kompilacji.')
    return built
