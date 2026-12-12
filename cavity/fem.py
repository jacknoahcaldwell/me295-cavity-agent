r"""fem.py -- HFSS-free FEM eigenmodes of a cavity void (NGSolve assembly + scipy ARPACK).

    solid (any OCC solid, mm)  ->  curved-tet mesh  ->  H(curl) eigenmodes, PEC walls
    ->  fields sampled on caller-supplied points  ->  basis dict

The eigen-solve is the one validated against HFSS on 15 revolved geometries
(design_kit/work/validation.md: median frequency error 0.46 %, worst mode 0.96 %).
`solve_solid` accepts any solid, which is what tier 2 (non-axisymmetric designs)
needs; `solve_profile` is the tier-1 wrapper for a revolved (r, y) polygon.

Why ARPACK and not NGSolve's ArnoldiSolver: ArnoldiSolver returned good eigenvalues
but unreliable eigenvectors on these meshes (checked 2026-11-13 by Rayleigh quotient).
Shift-invert Lanczos with the shift at the band centre keeps the curl-curl null space
(gradients, k^2 = 0) farther away than either band edge.
"""
from __future__ import annotations

import os
import time

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import LinearOperator, eigsh

from . import geometry

C0 = 299792458.0
EPS_OIL = geometry.EPS_OIL
FMIN_OIL = 2.0      # GHz, oil frame: lower band edge
FMAX_OIL = 6.3      # GHz, oil frame: solve slightly past the 6 GHz instrument ceiling
K_MAX = 260         # eigenpair cap: a 500 mL cavity holds ~110 modes in 2-6.3 GHz (Weyl)


def build_revolved_solid(profile):
    """OCC solid of revolution about global Y of the closed (r, y) polygon (mm in, m out)."""
    from netgen.occ import WorkPlane, Axes, Axis, X, Y, Z
    v = np.asarray(profile, float) * 1e-3
    area2 = np.sum(v[:, 0] * np.roll(v[:, 1], -1) - np.roll(v[:, 0], -1) * v[:, 1])
    if area2 < 0:                                   # counter-clockwise -> face normal +Z
        v = v[::-1]
    wp = WorkPlane(Axes((0, 0, 0), n=Z, h=X)).MoveTo(float(v[0, 0]), float(v[0, 1]))
    for r, y in v[1:]:
        wp = wp.LineTo(float(r), float(y))
    face = wp.Close().Face()
    return face.Revolve(Axis((0, 0, 0), Y), 360)


def _csr(mat):
    rows, cols, vals = mat.COO()
    return sp.csr_matrix((np.asarray(vals), (np.asarray(rows), np.asarray(cols))),
                         shape=(mat.height, mat.width))


RESID_MAX = 1e-6        # an eigen residual above this from the fast factorisation -> solve again with the default


def inverse_type():
    """Direct factorisation of the shifted matrix: "" = NGSolve's default (a general, serial LU here;
    every solve up to 2026-12-03 used it), or an NGSolve inverse name.  "sparsecholesky" (symmetric,
    multithreaded) gives the same eigenpairs several times faster with a third of the memory
    (D6_DESIGN.md, "Equivalence check"); it does not pivot and the shifted matrix is indefinite, hence
    the residual check and the fallback in solve_solid.  Set by ME295_INVERSE, or by the one-line file
    cavity/solver_inverse.txt, which also reaches runs whose environment is already fixed (every
    solve is a new process).  "default" or an empty value mean the default."""
    v = os.environ.get("ME295_INVERSE")
    if v is None:
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "solver_inverse.txt"), encoding="utf-8") as fh:
                v = fh.read()
        except OSError:
            v = ""
    v = v.strip()
    return "" if v == "default" else v


def solve_solid(solid, pts_mm, dV_mm3, maxh_mm=5.0, order=2, fmin_oil=FMIN_OIL,
                fmax_oil=FMAX_OIL, extra_pts_mm=None, verbose=False, max_dofs=None, with_curl=False, on_meshed=None):
    """Eigenmodes of the void `solid` (OCC, metres) in [fmin_oil, fmax_oil] GHz (oil frame).

    pts_mm: (N, 3) sample points inside the void (mm); fields are sampled there and each
    mode is normalised to unit discrete energy, sum |E|^2 dV = 1.  extra_pts_mm (optional,
    e.g. probe tips) are sampled with the same normalisation and returned as E_extra.
    Returns a basis dict: pts_mm, dV_mm3, E (M,N,3) float32, freq_GHz (oil), freq_vac_GHz,
    eps_bg, n_tets, n_dofs, solve_s, eigen_residual_max, inverse (and E_extra if requested).
    with_curl=True adds H (M,N,3) float32 = curl E / k at the same points with the same
    normalisation, so that sum |H|^2 dV is 1 as well (equal electric and magnetic energy).
    on_meshed(n_dofs) is called once the mesh exists and is within max_dofs, i.e. just before the
    expensive part (assembly, factorisation, eigen solve) starts."""
    import ngsolve
    from netgen.occ import OCCGeometry
    from ngsolve import Mesh, HCurl, BilinearForm, curl, dx, GridFunction

    t0 = time.time()
    geo = OCCGeometry(solid)
    mesh = Mesh(geo.GenerateMesh(maxh=maxh_mm * 1e-3))
    mesh.Curve(3)
    fes = HCurl(mesh, order=order, dirichlet=".*")
    if max_dofs and fes.ndof > max_dofs:
        # the direct factorisation would not fit in RAM on this machine (a 2026-11-14 round hung
        # for hours on such a design); fail fast with a reason instead
        raise ValueError("mesh too large for this machine: %d unknowns > %d (thin or long pins "
                         "and large volumes refine the mesh; use a thicker/shorter pin or less volume)"
                         % (fes.ndof, max_dofs))
    if on_meshed is not None:
        on_meshed(int(fes.ndof))
    u, v = fes.TnT()
    lam_lo = (2 * np.pi * fmin_oil * np.sqrt(EPS_OIL) * 1e9 / C0) ** 2
    lam_hi = (2 * np.pi * fmax_oil * np.sqrt(EPS_OIL) * 1e9 / C0) ** 2
    sigma = 0.5 * (lam_lo + lam_hi)
    radius = 0.5 * (lam_hi - lam_lo)
    a = BilinearForm(fes); a += curl(u) * curl(v) * dx
    m = BilinearForm(fes); m += u * v * dx
    ks = BilinearForm(fes); ks += curl(u) * curl(v) * dx - sigma * u * v * dx
    _threads = int(os.environ.get("ME295_THREADS", "0") or 0)    # parallel runs: share the cores
    if _threads > 0:
        try:
            ngsolve.SetNumThreads(_threads)
        except Exception:
            pass
    inverse = inverse_type()
    with ngsolve.TaskManager():
        a.Assemble(); m.Assemble(); ks.Assemble()
        try:
            inv = ks.mat.Inverse(fes.FreeDofs(), inverse=inverse) if inverse else ks.mat.Inverse(fes.FreeDofs())
        except Exception:
            if not inverse:
                raise
            inverse, inv = "default (fallback: no %s)" % inverse, ks.mat.Inverse(fes.FreeDofs())
    free = np.fromiter((bool(b) for b in fes.FreeDofs()), bool, count=fes.ndof)
    A = _csr(a.mat)[free][:, free]
    M = _csr(m.mat)[free][:, free]
    nfree = int(free.sum())

    def spectrum(inv, threaded):
        """Eigenpairs in the window by shift-invert Lanczos.  threaded: the back-solves of the fast
        factorisation only run in parallel inside the TaskManager (outside it they are slower than
        the default's)."""
        rhs, sol = ks.mat.CreateColVector(), ks.mat.CreateColVector()

        def opinv(xv):
            rhs.FV().NumPy()[:] = 0.0
            rhs.FV().NumPy()[free] = xv
            sol.data = inv * rhs
            return sol.FV().NumPy()[free].copy()

        OP = LinearOperator((nfree, nfree), matvec=opinv, dtype=float)
        k = 36
        while True:
            if threaded:
                with ngsolve.TaskManager():
                    w, V = eigsh(A, k=k, M=M, sigma=sigma, which="LM", OPinv=OP, tol=1e-9)
            else:
                w, V = eigsh(A, k=k, M=M, sigma=sigma, which="LM", OPinv=OP, tol=1e-9)
            phys = w > 0.02 * lam_hi
            if (np.abs(w - sigma).max() >= radius) or (not phys.all()) or k >= K_MAX:
                break
            k = min(K_MAX, int(k * 1.6))
        keep = phys & (w >= lam_lo * 0.98) & (w <= lam_hi * 1.0)
        w, V = w[keep], V[:, keep]
        o = np.argsort(w)
        w, V = w[o], V[:, o]
        resid = [float(np.linalg.norm(A @ V[:, j] - w[j] * (M @ V[:, j])) /
                       max(np.linalg.norm(A @ V[:, j]), 1e-300)) for j in range(len(w))]
        return w, V, resid, k

    fast = bool(inverse) and not inverse.startswith("default")
    try:
        w, V, resid, k = spectrum(inv, fast)
        redo = fast and bool(resid) and max(resid) > RESID_MAX
    except Exception:
        if not fast:
            raise
        redo = True
    if redo:                                                    # the unpivoted factorisation failed on this matrix
        inverse = "default (fallback from %s)" % inverse
        with ngsolve.TaskManager():
            inv = ks.mat.Inverse(fes.FreeDofs())
        w, V, resid, k = spectrum(inv, False)
    t_solve = time.time() - t0
    f_vac = C0 * np.sqrt(w) / (2 * np.pi) / 1e9
    if verbose:
        print("  mesh %d tets, %d dofs, %d modes in %.1f-%.1f GHz (oil), solve %.0f s, "
              "worst eigen-residual %.1e (k=%d)" % (mesh.ne, fes.ndof, len(w), fmin_oil,
                                                    fmax_oil, t_solve, max(resid) if resid else 0, k))

    def sample(points):
        mp = mesh(points[:, 0] * 1e-3, points[:, 1] * 1e-3, points[:, 2] * 1e-3)
        ok = mp["nr"] >= 0
        return ok, mp

    pts = np.asarray(pts_mm, float)
    ok, mp = sample(pts)
    pts, mp = pts[ok], mp[ok]
    gf = GridFunction(fes)
    E = np.empty((len(w), len(pts), 3), np.float32)
    H = np.empty((len(w), len(pts), 3), np.float32) if with_curl else None
    nrm = np.empty(len(w))
    for j in range(len(w)):
        gf.vec.FV().NumPy()[:] = 0.0
        gf.vec.FV().NumPy()[free] = V[:, j]
        val = np.asarray(gf(mp), float)
        nrm[j] = np.sqrt((val ** 2).sum() * dV_mm3) or 1.0
        E[j] = val / nrm[j]
        if with_curl:
            H[j] = np.asarray(curl(gf)(mp), float) / (np.sqrt(w[j]) * nrm[j])
    out = dict(pts_mm=pts, dV_mm3=float(dV_mm3), E=E, freq_GHz=f_vac / np.sqrt(EPS_OIL),
               freq_vac_GHz=f_vac, eps_bg=EPS_OIL, n_tets=int(mesh.ne), n_dofs=int(fes.ndof),
               solve_s=t_solve, eigen_residual_max=float(max(resid)) if resid else 0.0,
               inverse=inverse or "default")
    if with_curl:
        out["H"] = H
    if extra_pts_mm is not None and len(extra_pts_mm):
        xp = np.asarray(extra_pts_mm, float)
        okx, mpx = sample(xp)
        Ex = np.full((len(w), len(xp), 3), np.nan, np.float32)
        for j in range(len(w)):
            gf.vec.FV().NumPy()[:] = 0.0
            gf.vec.FV().NumPy()[free] = V[:, j]
            if okx.any():
                Ex[j, okx] = np.asarray(gf(mpx[okx]), float) / nrm[j]
        out["E_extra"] = Ex
        out["extra_pts_mm"] = xp
    return out


def solve_profile(profile, maxh_mm=5.0, order=2, pitch=2.0, clearance=0.5, **kw):
    """Tier-1 wrapper: eigenmodes of the revolved (r, y) polygon, sampled on the
    mirror-symmetric design grid from geometry.sample_grid."""
    pts, dV = geometry.sample_grid(profile, pitch=pitch, clearance=clearance)
    return solve_solid(build_revolved_solid(profile), pts, dV, maxh_mm=maxh_mm, order=order, **kw)
