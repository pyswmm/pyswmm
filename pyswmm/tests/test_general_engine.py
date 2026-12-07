# -*- coding: utf-8 -*-
# -----------------------------------------------------------------------------
# Copyright (c) 2014 Bryant E. McDonnell
#
# Licensed under the terms of the BSD2 License
# See LICENSE.txt for details
# -----------------------------------------------------------------------------

# Standard library imports
import math
import re
import sys

import pytest

# Local imports
from pyswmm import Simulation
from pyswmm.tests.data import MODEL_WEIR_SETTING_PATH
from pyswmm.utils.fixtures import get_model_files
from pyswmm.swmm5 import PySWMM

# def test_engine_version():
# if sys.platform == 'darwin':
# pyswmm.lib.use("swmm5.dylib")
# elif sys.platform.startswith('linux'):
# pyswmm.lib.use("swmm5.so")
# else:
# if sys.maxsize > 2**32:
# pyswmm.lib.use("swmm5-x64.dll")
# else:
# pyswmm.lib.use("swmm5.dll")
##
##    sim = Simulation(MODEL_WEIR_SETTING_PATH)
# print(sim.engine_version)


def test_swmm_stride():
    swmmobject = PySWMM(*get_model_files(MODEL_WEIR_SETTING_PATH))
    swmmobject.swmm_open()
    swmmobject.swmm_start()

    i = 0
    while True:
        time = swmmobject.swmm_stride(600)
        i += 1

        if i == 10:
            break
    print(time)
    assert time == (600 * 10) / 86400
    swmmobject.swmm_end()
    swmmobject.swmm_close()


def _report_continuity_errors(rpt_path):
    """Runoff and flow-routing continuity errors (%) as written in the .rpt file."""
    with open(rpt_path) as f:
        text = f.read()
    return [
        float(x) for x in re.findall(r"Continuity Error \(%\) \.+\s+(-?[\d.]+)", text)
    ][:2]


def test_mass_balance_errors_match_report_after_with(tmp_path):
    rpt, out = str(tmp_path / "model.rpt"), str(tmp_path / "model.out")
    with Simulation(MODEL_WEIR_SETTING_PATH, rpt, out) as sim:
        for _ in sim:
            pass
    runoff, routing = _report_continuity_errors(rpt)
    assert runoff != 0.0  # this model has a non-zero runoff error (-0.116 %)
    assert sim.runoff_error == pytest.approx(runoff, abs=0.001)
    assert sim.flow_routing_error == pytest.approx(routing, abs=0.001)


def test_mass_balance_errors_match_report_after_execute(tmp_path):
    rpt, out = str(tmp_path / "model.rpt"), str(tmp_path / "model.out")
    sim = Simulation(MODEL_WEIR_SETTING_PATH, rpt, out)
    sim.execute()
    runoff, routing = _report_continuity_errors(rpt)
    assert sim.runoff_error == pytest.approx(runoff, abs=0.001)
    assert sim.flow_routing_error == pytest.approx(routing, abs=0.001)


def test_mass_balance_errors_before_end_warn():
    with Simulation(MODEL_WEIR_SETTING_PATH) as sim:
        for _ in sim:
            with pytest.warns(RuntimeWarning):
                assert math.isnan(sim.runoff_error)
            break
