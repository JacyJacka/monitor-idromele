"""Verifica che il workspace sia montato correttamente."""

import sys
from importlib.metadata import version

import comune


def test_comune_e_installata():
    assert comune.__doc__
    assert version("comune") == "0.1.0"


def test_versione_di_python():
    assert sys.version_info[:2] == (3, 13)
