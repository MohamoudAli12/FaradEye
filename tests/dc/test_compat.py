"""Results files saved by earlier FaradEye versions, before the modules moved into
faradeye.core and faradeye.dc, and results of electro-thermal solves."""
import gzip
import pickle
import re

import pytest

from faradeye import compat
from faradeye.core.results_io import LegacyResults
from faradeye.dc.pi.report import load_results, save_results
from faradeye.dc.thermal.cosim import solve_electrothermal
from faradeye.dc.thermal.model import ThermalSettings
from faradeye.dc.viz.results import build_result_scene
from tree_boards import board, setup


@pytest.mark.parametrize("old, new", [
    (("faradeye.pi.tree", "TreeResult"), ("faradeye.dc.pi.tree", "TreeResult")),
    (("faradeye.solver.post", "ViaResult"), ("faradeye.dc.solver.post", "ViaResult")),
    (("faradeye.solver.direct", "DirectFactor"), ("faradeye.core.solver.direct", "DirectFactor")),
    (("faradeye.solver.fem", "_Factor"), ("faradeye.core.solver.spd", "SpdSolver")),
    (("faradeye.viz.results", "ResultScene"), ("faradeye.dc.viz.results", "ResultScene")),
    (("faradeye.viz.meshes", "NetScene"), ("faradeye.core.viz.meshes", "NetScene")),
    (("faradeye.mesh.mesher", "NetMesh"), ("faradeye.core.mesh.mesher", "NetMesh")),
    (("faradeye.model.board", "Pad"), ("faradeye.core.model.board", "Pad")),
    (("faradeye.thermal.cosim", "ThermalResult"), ("faradeye.dc.thermal.cosim", "ThermalResult")),
    (("faradeye.core.kicad_io.snapshot", "load"), ("faradeye.core.model.snapshot_io", "load")),
    (("faradeye.kicad_io.snapshot", "load"), ("faradeye.core.model.snapshot_io", "load")),
    (("faradeye.dc.pi.tree", "TreeResult"), ("faradeye.dc.pi.tree", "TreeResult")),
    (("numpy", "ndarray"), ("numpy", "ndarray")),
])
def test_moved_modules(old, new):
    assert compat.moved(*old) == new


def _solved():
    snap = board()
    s = setup("ldo", iq=0.01, ground=True)
    s.thermal = ThermalSettings(enabled=True, iterations=2)
    tree = solve_electrothermal(snap, s, s.thermal)
    temp = tree.thermal.sampler()
    scenes = {n: build_result_scene(snap, g.result, temperature=temp)
              for n, g in tree.groups.items()}
    return snap, s, tree, scenes


@pytest.fixture(scope="module")
def solved():
    return _solved()


def test_electrothermal_results_save_and_load(solved, tmp_path):
    snap, s, tree, scenes = solved
    back = load_results(save_results(tmp_path / "r.faradeye-results", tree, snap, s))
    assert back["tree"].thermal.t_max == pytest.approx(tree.thermal.t_max)
    assert [l.drop for l in back["tree"].loads] == [l.drop for l in tree.loads]
    # The live temperature field is not saved; its effect on resistivity is.
    r = back["tree"].groups[tree.loads[0].group].result.solution
    assert r.problem.temperature is None and r.tri_rho_factor is not None


class _OldPaths(pickle._Pickler):
    """Names classes by where 0.6 kept them: faradeye.core.x and faradeye.dc.x were faradeye.x."""

    def save_global(self, obj, name=None):
        name = name or getattr(obj, "__qualname__", None) or obj.__name__
        module = pickle.whichmodule(obj, name)
        if not module.startswith("faradeye."):
            return super().save_global(obj, name)
        self.save(re.sub(r"^faradeye\.(?:core|dc)\.", "faradeye.", module))
        self.save(name)
        self.write(pickle.STACK_GLOBAL)
        self.memoize(obj)


def test_results_saved_with_the_old_module_paths_still_load(solved, tmp_path):
    snap, s, tree, scenes = solved
    payload = {"format": 1, "saved": "2026-01-01 00:00:00",
               "board": snap.board_name, "tree": tree, "scenes": scenes, "setup": s}
    path = tmp_path / "old.faradeye-results"
    with gzip.open(path, "wb") as fh:
        _OldPaths(fh, protocol=4).dump(payload)
    with gzip.open(path, "rb") as fh:
        old = fh.read()
    assert b"faradeye.pi.results" in old and b"faradeye.dc." not in old and b"faradeye.core." not in old
    with pytest.raises(ModuleNotFoundError):
        pickle.loads(old)
    with pytest.raises(LegacyResults):
        load_results(path)                      # pickles open only when asked for (#99)
    back = load_results(path, legacy=True)
    assert back["legacy"]
    assert type(back["tree"]).__module__ == "faradeye.dc.pi.results"
    assert [l.drop for l in back["tree"].loads] == [l.drop for l in tree.loads]
    name = next(iter(scenes))
    assert type(back["scenes"][name]).__module__ == "faradeye.dc.viz.results"


def test_results_file_names_say_whether_thermal_was_solved(solved):
    from faradeye.dc.pi.report import results_suffix
    from faradeye.dc.pi.tree import solve_tree
    snap, s, tree, _ = solved
    assert results_suffix(tree) == ".faradeye-dc-thermal-results"
    assert results_suffix(solve_tree(snap, setup("ldo"))) == ".faradeye-dc-results"
