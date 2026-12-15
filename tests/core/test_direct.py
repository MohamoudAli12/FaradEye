"""Direct-solver backends and the fallbacks between them, and reusing a solver as the
preconditioner of a slightly different matrix (the electro-thermal loop)."""
import numpy as np
import pytest
import scipy.sparse as sp

from faradeye.core.progress import NULL
from faradeye.core.solver import direct, spd
from faradeye.dc.solver.setup import SolveSettings


def _poisson(n=60, scale=None):
    """Grounded 2D Laplacian, SPD; ``scale`` multiplies each unknown's couplings (a
    conductance change, like copper warming up)."""
    t = sp.diags_array([-1.0, 2.0, -1.0], offsets=[-1, 0, 1], shape=(n, n))
    eye = sp.identity(n)
    A = (sp.kron(t, eye) + sp.kron(eye, t)).tocsr()
    if scale is not None:
        d = sp.diags_array(np.sqrt(scale))
        A = (d @ A @ d).tocsr()
    return A


def _rel(A, x, b):
    return np.linalg.norm(b - A @ x) / np.linalg.norm(b)


def _backends(monkeypatch, modules=None, problems=None):
    """Stand in for what was found loading the backends: ``modules`` loaded, ``problems``
    unusable; one in neither is looked for."""
    monkeypatch.setattr(direct, "_modules", dict(modules or {}))
    monkeypatch.setattr(direct, "_problems", dict(problems or {}))
    monkeypatch.setattr(direct, "_mkl", None)
    monkeypatch.setattr(direct, "_native_problem", None)
    monkeypatch.delenv("FARADEYE_DIRECT_SOLVER", raising=False)


@pytest.fixture
def no_backend(monkeypatch):
    _backends(monkeypatch, problems={"sparta": "test", "pardiso": "test"})


@pytest.fixture
def no_sparta(monkeypatch):
    """SPARTA unusable; PARDISO as this machine has it."""
    monkeypatch.setitem(direct._problems, "sparta", "test")
    monkeypatch.delitem(direct._modules, "sparta", raising=False)
    monkeypatch.delenv("FARADEYE_DIRECT_SOLVER", raising=False)


def test_superlu_fallback_when_no_backend_is_available(no_backend):
    A = _poisson()
    b = np.random.default_rng(0).standard_normal(A.shape[0])
    f = direct.factorize(A)
    assert f.name == "superlu"
    assert direct.backend() == "superlu"
    assert "SPARTA unavailable" in direct.backend_note()
    assert "PARDISO unavailable" in direct.backend_note()
    assert _rel(A, f(b), b) < 1e-12


def test_missing_pardiso_is_detected_once(monkeypatch):
    import builtins
    real_import = builtins.__import__
    calls = []

    def fail(name, *a, **k):
        if name == "pypardiso":
            calls.append(name)
            raise ImportError("No module named 'pypardiso'")
        return real_import(name, *a, **k)
    _backends(monkeypatch, problems={"sparta": "test"})
    monkeypatch.setattr(builtins, "__import__", fail)
    assert direct.backend() == "superlu"
    assert "pypardiso" in direct.backend_note()
    assert calls == ["pypardiso"]


def test_environment_variable_forces_superlu(monkeypatch):
    _backends(monkeypatch)
    monkeypatch.setenv("FARADEYE_DIRECT_SOLVER", "superlu")
    assert direct.backend() == "superlu"
    assert direct.factorize(_poisson()).name == "superlu"


class _AnyModule:
    pass


def test_sparta_comes_first(monkeypatch):
    _backends(monkeypatch, modules={"sparta": _AnyModule, "pardiso": _AnyModule})
    assert direct.backend() == "sparta"
    assert direct.backend_note().startswith("SPARTA")


@pytest.mark.parametrize("value, first", [("pardiso", "pardiso"), ("sparta", "sparta"),
                                          ("pardiso,sparta", "pardiso")])
def test_environment_variable_picks_the_backends(monkeypatch, value, first):
    _backends(monkeypatch, modules={"sparta": _AnyModule, "pardiso": _AnyModule})
    monkeypatch.setenv("FARADEYE_DIRECT_SOLVER", value)
    assert direct.backend() == first


def test_pardiso_when_sparta_is_unavailable(monkeypatch):
    _backends(monkeypatch, modules={"pardiso": _AnyModule}, problems={"sparta": "gone"})
    assert direct.backend() == "pardiso"
    assert "SPARTA unavailable: gone" in direct.backend_note()


class _BrokenSparta:
    @staticmethod
    def analyze(*a, **k):
        raise RuntimeError("SPARTA error")


class _WrongSparta:
    """Factorizes, then gives zeros."""
    class _Solver:
        def factorize(self, matrix=None):
            return self

        def solve(self, b):
            return np.zeros_like(b)

        solve_many = solve

        def destroy(self):
            pass

    @staticmethod
    def analyze(*a, **k):
        return _WrongSparta._Solver()


@pytest.mark.parametrize("sparta", [_BrokenSparta, _WrongSparta])
def test_a_failed_sparta_factorization_falls_back(monkeypatch, sparta):
    _backends(monkeypatch, modules={"sparta": sparta}, problems={"pardiso": "test"})
    warnings = []
    A = _poisson()
    b = np.ones(A.shape[0])
    f = direct.factorize(A, warnings.append)
    assert f.name == "superlu"
    assert warnings and warnings[0].startswith("SPARTA factorization failed")
    assert "using SuperLU" in warnings[0]
    assert _rel(A, f(b), b) < 1e-12


@pytest.mark.parametrize("sparta", [_BrokenSparta, _WrongSparta])
def test_a_failed_complex_sparta_factorization_falls_back(monkeypatch, sparta):
    _backends(monkeypatch, modules={"sparta": sparta}, problems={"pardiso": "test"})
    A = _ac_like(1e6)
    b = _complex_rhs(A.shape[0])
    for f in (direct.factorize_complex(A),
              direct.ComplexSeries().factorize(_upper(A))):
        assert f.name == "superlu"
        assert _rel(A, f(b), b) < 1e-10


def _sparta_here():
    if direct._module("sparta") is None:
        pytest.skip("SPARTA not available here")


def test_sparta_when_installed():
    _sparta_here()
    A = _poisson()
    b = np.random.default_rng(1).standard_normal(A.shape[0])
    f = direct.factorize(A)
    assert f.name == "sparta"
    x = f(b)
    assert x.dtype == float
    assert direct.backward_error(A, x, b) < 1e-15
    B = np.random.default_rng(2).standard_normal((A.shape[0], 3))
    assert _rel(A, f(B), B) < 1e-12


def test_complex_sparta_when_installed():
    _sparta_here()
    A = _ac_like(1e6)
    b = _complex_rhs(A.shape[0])
    f = direct.factorize_complex(A)
    assert f.name == "sparta"
    assert _rel(A, f(b), b) < 1e-10
    assert _rel(A, f(b[:, 0]), b[:, 0]) < 1e-10


def test_complex_series_keeps_sparta_s_analysis():
    _sparta_here()
    series = direct.ComplexSeries()
    series.factorize(_upper(_ac_like(1e3)))
    solver = series._sparta
    for omega in (1e6, 1e9):
        A = _ac_like(omega)
        b = _complex_rhs(A.shape[0])
        f = series.factorize(_upper(A))
        assert f.name == "sparta" and series._sparta is solver
        assert _rel(A, f(b), b) < 1e-10
    series.close()
    assert series._sparta is None


def test_failed_pardiso_factorization_falls_back_to_superlu(monkeypatch):
    class Broken:
        def __init__(self, *a, **k):
            pass

        def factorize(self, A):
            raise RuntimeError("PARDISO error -4")

    class FakeModule:
        PyPardisoSolver = Broken
    _backends(monkeypatch, modules={"pardiso": FakeModule}, problems={"sparta": "test"})
    warnings = []
    A = _poisson()
    b = np.ones(A.shape[0])
    f = direct.factorize(A, warnings.append)
    assert f.name == "superlu"
    assert warnings and "PARDISO" in warnings[0]
    assert _rel(A, f(b), b) < 1e-12


def test_inaccurate_pardiso_result_falls_back_to_superlu(monkeypatch):
    class Wrong:
        def __init__(self, *a, **k):
            pass

        def factorize(self, A):
            pass

        def solve(self, A, b):
            return np.zeros_like(b)

        def free_memory(self, everything=False):
            pass

    class FakeModule:
        PyPardisoSolver = Wrong
    _backends(monkeypatch, modules={"pardiso": FakeModule}, problems={"sparta": "test"})
    assert direct.factorize(_poisson()).name == "superlu"


def _stiff_sheet(n=40, contrast=1e12):
    """A sheet held at one corner whose couplings grow 1e12 across it, like a board's
    copper with vias and series links far stiffer than the planes: an exact solve leaves a
    relative residual above 1e-8 from rounding alone."""
    t = sp.diags_array([-1.0, 2.0, -1.0], offsets=[-1, 0, 1], shape=(n, n)).tolil()
    t[0, 0] = t[n - 1, n - 1] = 1.0
    eye = sp.identity(n)
    A = (sp.kron(t, eye) + sp.kron(eye, t)).tolil()
    A[0, 0] += 1.0
    d = sp.diags_array(np.sqrt(np.geomspace(1.0, contrast, n * n)))
    return (d @ A.tocsr() @ d).tocsr()


def test_an_exact_solve_of_a_stiff_system_is_kept(monkeypatch):
    # #163: PARDISO's result is judged by its backward error, not the relative residual,
    # which rounding pushes past 1e-8 on a big board though the solve is exact (SuperLU's
    # is no better).
    from scipy.sparse.linalg import splu

    class Exact:                       # PARDISO stood in for by an exact factorization
        def __init__(self, *a, **k):
            pass

        def factorize(self, upper):
            full = upper + sp.triu(upper, 1).T
            self.lu = splu(sp.csc_matrix(full), permc_spec="COLAMD")

        def solve(self, upper, b):
            return self.lu.solve(b)

        def free_memory(self, everything=False):
            pass

    class FakeModule:
        PyPardisoSolver = Exact
    _backends(monkeypatch, modules={"pardiso": FakeModule}, problems={"sparta": "test"})
    A = _stiff_sheet()
    b = np.ones(A.shape[0])
    warnings = []
    f = direct.factorize(A, warnings.append)
    x = f(b)
    assert _rel(A, x, b) > 1e-8                     # what the old check refused
    assert direct.backward_error(A, x, b) < 1e-15
    assert f.name == "pardiso" and not warnings


def test_backward_error_flags_a_wrong_solution():
    A = _poisson()
    b = np.ones(A.shape[0])
    assert direct.backward_error(A, np.zeros_like(b), b) == 1.0
    x = direct._superlu(A)(b)
    assert direct.backward_error(A, x, b) < 1e-15
    assert direct.backward_error(A, x * (1 + 1e-6), b) > direct.CHECK_TOL


def test_pardiso_when_installed(no_sparta):
    if direct.backend() != "pardiso":
        pytest.skip("PARDISO not available here")
    A = _poisson()
    b = np.random.default_rng(1).standard_normal(A.shape[0])
    f = direct.factorize(A)
    assert f.name == "pardiso"
    assert _rel(A, f(b), b) < 1e-12


# --- complex symmetric series (AC sweeps) ----------------------------------------------

def _ac_like(omega, n=40):
    """Complex symmetric, shaped like an AC model: a conductance network plus jωC to
    ground on every node."""
    A = _poisson(n).astype(complex)
    return (A + sp.identity(A.shape[0]) * (1j * omega * 1e-3)).tocsr()


def _upper(A):
    return sp.triu(A, format="csr")


def _complex_rhs(n, k=3):
    rng = np.random.default_rng(4)
    return rng.standard_normal((n, k)) + 1j * rng.standard_normal((n, k))


def test_complex_series_solves_each_matrix():
    series = direct.ComplexSeries()
    for omega in (1e3, 1e6, 1e9):
        A = _ac_like(omega)
        b = _complex_rhs(A.shape[0])
        f = series.factorize(_upper(A))
        assert f.name == direct.backend()
        assert _rel(A, f(b), b) < 1e-10
    series.close()


def test_complex_series_handles_a_new_pattern():
    series = direct.ComplexSeries()
    series.factorize(_upper(_ac_like(1e6, 30)))
    A = _ac_like(1e6, 31)
    b = _complex_rhs(A.shape[0])
    assert _rel(A, series.factorize(_upper(A))(b), b) < 1e-10


def test_complex_series_with_no_backend(no_backend):
    A = _ac_like(1e6)
    b = _complex_rhs(A.shape[0])
    f = direct.ComplexSeries().factorize(_upper(A))
    assert f.name == "superlu"
    assert _rel(A, f(b), b) < 1e-10


def test_complex_series_falls_back_when_native_fails(monkeypatch, no_sparta):
    def broken(self, upper):
        raise RuntimeError("PARDISO error -4")
    monkeypatch.setattr(direct._NativePardiso, "factorize", broken)
    warnings = []
    A = _ac_like(1e6)
    b = _complex_rhs(A.shape[0])
    f = direct.ComplexSeries().factorize(_upper(A), warnings.append)
    assert f.name in ("pardiso (real form)", "superlu")
    assert _rel(A, f(b), b) < 1e-10
    if direct.backend() == "pardiso":
        assert warnings and "Complex PARDISO" in warnings[0]


def test_inaccurate_native_result_falls_back(monkeypatch, no_sparta):
    def wrong(self, upper):
        return direct.ComplexFactor(lambda b: np.zeros_like(b), "pardiso")
    monkeypatch.setattr(direct._NativePardiso, "factorize", wrong)
    A = _ac_like(1e6)
    b = _complex_rhs(A.shape[0])
    f = direct.ComplexSeries().factorize(_upper(A))
    assert f.name != "pardiso"
    assert _rel(A, f(b), b) < 1e-10


def test_rhs_block_fits_the_budget():
    assert direct.rhs_block(10) == 64
    assert direct.rhs_block(2_000_000) == 16
    assert direct.rhs_block(10**9) == 1


@pytest.fixture
def amg_only(monkeypatch):
    monkeypatch.setattr(spd, "DIRECT_SOLVE_MAX_UNKNOWNS", 0)
    monkeypatch.setattr(spd, "DIRECT_SOLVE_MAX_UNKNOWNS_MULTITHREADED", 0)


def _hot_spot(n):
    """Up to 30% lower conductance in a hot spot."""
    return 1 / (1 + 0.3 * np.exp(-np.linspace(-3, 3, n) ** 2))


def test_previous_amg_hierarchy_preconditions_a_warmer_matrix(amg_only):
    s = SolveSettings()
    A0 = _poisson()
    n = A0.shape[0]
    b = np.random.default_rng(2).standard_normal(n)
    first = spd.SpdSolver(A0, s, NULL, {})
    first.solve(b, NULL)
    A1 = _poisson(scale=_hot_spot(n))
    stats = {}
    second = spd.SpdSolver(A1, s, NULL, stats, previous=first)
    assert second.reused
    x = second.solve(b, NULL)
    assert stats["method"] == "amg-cg (reused hierarchy)"
    assert stats["iterations"] > 0
    assert _rel(A1, x, b) <= s.tol * spd.CG_ACCEPT_FACTOR


def test_direct_factorization_is_not_reused():
    s = SolveSettings()
    A0 = _poisson()
    first = spd.SpdSolver(A0, s, NULL, {})
    assert first.lu is not None
    A1 = _poisson(scale=_hot_spot(A0.shape[0]))
    second = spd.SpdSolver(A1, s, NULL, {}, previous=first)
    assert not second.reused and second.lu is not None
    b = np.ones(A0.shape[0])
    assert _rel(A1, second.solve(b, NULL), b) < 1e-12


def test_reused_hierarchy_that_fails_sets_up_afresh(amg_only, monkeypatch):
    monkeypatch.setattr(spd, "CG_REUSED_MAX_ITERATIONS", 2)
    s = SolveSettings()
    A0 = _poisson()
    first = spd.SpdSolver(A0, s, NULL, {})
    A1 = _poisson(scale=np.random.default_rng(3).uniform(0.2, 1.0, A0.shape[0]))
    b = np.ones(A0.shape[0])
    stats = {}
    second = spd.SpdSolver(A1, s, NULL, stats, previous=first)
    x = second.solve(b, NULL)
    assert not second.reused
    assert _rel(A1, x, b) < 1e-10
    # Later right-hand sides use the new setup.
    assert _rel(A1, second.solve(2 * b, NULL), 2 * b) < 1e-9


def test_different_size_is_not_reused(amg_only):
    s = SolveSettings()
    first = spd.SpdSolver(_poisson(30), s, NULL, {})
    second = spd.SpdSolver(_poisson(31), s, NULL, {}, previous=first)
    assert not second.reused
