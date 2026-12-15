(sg-solvers)=
# Linear solvers

Every analysis ends in a large sparse system of equations, one unknown per mesh node. DC and thermal systems are symmetric positive definite; AC systems are complex. How FaradEye solves them:

```{list-table}
:header-rows: 1
:class: faradeye-table

* - Solver
  - How it works
  - Used for
* - SPARTA (`sparta-solver`)
  - A parallel sparse direct solver: it factorizes the matrix once, on every CPU core, then each right-hand side is a fast forward and back substitution. Handles complex systems too. Installed with FaradEye on every platform.
  - Every direct solve, up to 1M unknowns.
* - PARDISO (Intel MKL)
  - Intel's parallel sparse direct solver. Optional, and only for x86-64 Windows and Linux.
  - A backup, if SPARTA cannot load or fails on a system.
* - SuperLU (SciPy)
  - A sparse direct solver like the others, but single-threaded. Always installed.
  - The last resort, up to 200k unknowns.
* - AMG-CG
  - Conjugate gradients, an iterative solver, preconditioned by algebraic multigrid (pyamg). Uses much less memory than a factorization, but has to iterate for every right-hand side.
  - DC and thermal systems above the direct limit.
```

FaradEye tries SPARTA first, then PARDISO where it is installed, then SuperLU. A direct solver is worth having because a factorization is reused for every load, power-tree iteration and AC port, which an iterative solver cannot do, so fine meshes stay fast. Factorizing is the slow step, and the multithreaded solvers use every core:

```{list-table} One DC factorization and solve on the multiphase buck board, meshed finer and finer
:header-rows: 1
:class: faradeye-table

* - Unknowns
  - SPARTA
  - PARDISO
  - AMG-CG
* - 163k
  - 1.6 s
  - 1.2 s
  - 6.2 s
* - 321k
  - 2.6 s
  - 1.6 s
  - 11.7 s
* - 639k
  - 6.1 s, 1.1 GB
  - 2.6 s, 0.7 GB
  - 21 s, 0.4 GB
```

On AC sweeps SPARTA is as fast as PARDISO (about 4 s for three frequencies of a 304k-unknown model, against 89 s with SuperLU): the pattern of an AC model is the same at every frequency, and both solvers analyze it once per sweep.

Each factorization is checked by its backward error, the smallest relative change to the system that would make the solution exact; a working solve gives about 1e-16 however stiff the board's copper and vias make the system. A solver that is missing, cannot load, or returns an inaccurate result is passed over for the next one, and the results are the same either way. SPARTA runs on the CPU in double precision; its GPU mode computes in single precision, which is not accurate enough for these checks. *About → Copy version info* says which solver is in use. Because the multithreaded solvers use every core, the machine running the simulation will really stretch its legs: expect high CPU utilization and higher junction temperatures, at the gain of simulation speed.

PARDISO is an optional install (the `pypardiso` package, with Intel MKL, about 600 MB installed). It is offered the first time FaradEye starts (or sets up, standalone) on a computer that can have it, and can be turned down there or removed later under *About → Manage dependencies…*. While SPARTA works, it is not used. To compare the two, set `FARADEYE_DIRECT_SOLVER` to the solvers to try, in order: `pardiso`, `sparta`, `pardiso,sparta` or `superlu`.
