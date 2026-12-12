r"""solve.py -- meshing and the eigen solve for free bodies, with the mesher's settings exposed.

cavity/fem.py:solve_solid meshes with maxh only; a lofted body needs the curvature setting and a
smallest element too (freeform/README.md, stage 1).  Rather than change the D6 solver, the same
algorithm lives here: order-2 edge elements on curved tetrahedra, shift-and-invert Lanczos about
the middle of the band, the `sparsecholesky` factorisation with the iterations inside the thread
pool, and the same field sampling and normalisation.  `solve` returns the same "basis" dictionary
as cavity.fem.solve_solid, so the D6 scoring code can be used on it unchanged;
`freeform/tests/test_solve.py` checks that the two agree on the same solid.
"""
from __future__ import annotations

import os
import time

import numpy as np
from scipy.sparse.linalg import LinearOperator, eigsh

from cavity import fem

RESID_MAX = 1e-6
FAST = "sparsecholesky"


def mesh_solid(solid, maxh_mm=5.0, curvaturesafety=None, curve=3, minh_mm=None):
    """ngsolve Mesh of an OCC solid (metres).  curvaturesafety=None: netgen's default (2).
    minh_mm: smallest element the mesher may make; without it a sharp crease can cost hundreds of
    thousands of unknowns (measured on random tubes: 323k -> 95k unknowns with 1.5 mm)."""
    from netgen.occ import OCCGeometry
    from ngsolve import Mesh
    kw = {} if curvaturesafety is None else {"curvaturesafety": float(curvaturesafety)}
    if minh_mm:
        kw["minh"] = float(minh_mm) * 1e-3
    mesh = Mesh(OCCGeometry(solid).GenerateMesh(maxh=maxh_mm * 1e-3, **kw))
    mesh.Curve(curve)
    return mesh


def boundary_points(mesh):
    """Coordinates (metres) of the mesh vertices on the boundary."""
    import ngsolve
    idx = sorted({v.nr for el in mesh.Elements(ngsolve.BND) for v in el.vertices})
    return np.array([mesh[ngsolve.NodeId(ngsolve.VERTEX, i)].point for i in idx])


def _eigen(mesh, order, fmin_oil, fmax_oil, threads, max_dofs, on_meshed=None):
    import ngsolve
    from ngsolve import BilinearForm, HCurl, curl, dx
    fes = HCurl(mesh, order=order, dirichlet=".*")
    if max_dofs and fes.ndof > max_dofs:
        raise ValueError("mesh too large: %d unknowns > %d" % (fes.ndof, max_dofs))
    if on_meshed is not None:
        on_meshed(int(fes.ndof))
    u, v = fes.TnT()
    lam_lo = (2 * np.pi * fmin_oil * np.sqrt(fem.EPS_OIL) * 1e9 / fem.C0) ** 2
    lam_hi = (2 * np.pi * fmax_oil * np.sqrt(fem.EPS_OIL) * 1e9 / fem.C0) ** 2
    sigma, radius = 0.5 * (lam_lo + lam_hi), 0.5 * (lam_hi - lam_lo)
    a = BilinearForm(fes); a += curl(u) * curl(v) * dx
    m = BilinearForm(fes); m += u * v * dx
    n = int(threads or os.environ.get("ME295_THREADS", "0") or 0)
    if n > 0:
        ngsolve.SetNumThreads(n)
    with ngsolve.TaskManager():
        a.Assemble(); m.Assemble()
    free = np.fromiter((bool(b) for b in fes.FreeDofs()), bool, count=fes.ndof)
    A = fem._csr(a.mat)[free][:, free]
    M = fem._csr(m.mat)[free][:, free]
    nfree = int(free.sum())

    def spectrum(inverse, sig):
        """Eigenpairs in the window by shift-and-invert about `sig` with one factorisation
        ("" = NGSolve's default, which pivots)."""
        ks = BilinearForm(fes); ks += curl(u) * curl(v) * dx - sig * u * v * dx
        with ngsolve.TaskManager():
            ks.Assemble()
            inv = ks.mat.Inverse(fes.FreeDofs(), inverse=inverse) if inverse else ks.mat.Inverse(fes.FreeDofs())
        rad = max(lam_hi - sig, sig - lam_lo)
        rhs, sol = ks.mat.CreateColVector(), ks.mat.CreateColVector()

        def opinv(xv):
            rhs.FV().NumPy()[:] = 0.0
            rhs.FV().NumPy()[free] = xv
            sol.data = inv * rhs
            return sol.FV().NumPy()[free].copy()

        OP = LinearOperator((nfree, nfree), matvec=opinv, dtype=float)
        k = 36
        while True:
            if inverse:                                        # the fast factorisation only solves in parallel in here
                with ngsolve.TaskManager():
                    w, V = eigsh(A, k=k, M=M, sigma=sig, which="LM", OPinv=OP, tol=1e-9)
            else:
                w, V = eigsh(A, k=k, M=M, sigma=sig, which="LM", OPinv=OP, tol=1e-9)
            phys = w > 0.02 * lam_hi
            if (np.abs(w - sig).max() >= rad) or (not phys.all()) or k >= fem.K_MAX:
                break
            k = min(fem.K_MAX, int(k * 1.6))
        keep = phys & (w >= lam_lo * 0.98) & (w <= lam_hi * 1.0)
        w, V = w[keep], V[:, keep]
        o = np.argsort(w)
        w, V = w[o], V[:, o]
        resid = [float(np.linalg.norm(A @ V[:, j] - w[j] * (M @ V[:, j])) / max(np.linalg.norm(A @ V[:, j]), 1e-300))
                 for j in range(len(w))]
        return w, V, resid

    def bad(resid):
        return bool(resid) and max(resid) > RESID_MAX

    # Two things can spoil the eigenpairs, and both show as a residual far above the tolerance:
    #   * the shift sits almost on an eigenvalue of this particular body: that mode then dominates
    #     the inverted spectrum and the others converge poorly (first seen 2026-12-04 on a lobed
    #     tube: residual 6e-05 with either factorisation).  Cure: move the shift into the widest gap
    #     between the eigenvalues near the middle of the band, and solve again;
    #   * sparsecholesky does not pivot and the shifted matrix is indefinite.  Cure: the default
    #     factorisation, as cavity.fem does.
    used, sig = FAST, sigma
    try:
        w, V, resid = spectrum(FAST, sig)
        redo = bad(resid)
    except Exception:                                          # noqa: BLE001
        w, redo = np.zeros(0), True
    if redo:
        mid = [x for x in np.sort(w) if lam_lo + 0.25 * (lam_hi - lam_lo) <= x <= lam_hi - 0.25 * (lam_hi - lam_lo)]
        if len(mid) >= 2:
            g = int(np.argmax(np.diff(mid)))
            sig = 0.5 * (mid[g] + mid[g + 1])
            used = "%s, shift moved to a gap" % FAST
        try:
            w, V, resid = spectrum(FAST, sig)
            redo = bad(resid)
        except Exception:                                      # noqa: BLE001
            redo = True
        if redo:
            used = "default (fallback from %s)%s" % (FAST, ", shift moved to a gap" if sig != sigma else "")
            w, V, resid = spectrum("", sig)
            if bad(resid):
                raise RuntimeError("eigen residual %.1e after moving the shift and with both factorisations" % max(resid))
    return fes, free, w, V, resid, used


def eigenfrequencies(mesh, order=2, fmin_oil=fem.FMIN_OIL, fmax_oil=fem.FMAX_OIL, threads=None, max_dofs=None):
    """Mode frequencies (GHz, oil-filled) of the void in [fmin_oil, fmax_oil].
    Returns dict(freq_GHz, n_dofs, n_tets, eigen_residual_max, seconds)."""
    t0 = time.time()
    fes, free, w, V, resid, used = _eigen(mesh, order, fmin_oil, fmax_oil, threads, max_dofs)
    f = fem.C0 * np.sqrt(w) / (2 * np.pi) / 1e9 / np.sqrt(fem.EPS_OIL)
    return dict(freq_GHz=f, n_dofs=int(fes.ndof), n_tets=int(mesh.ne), eigen_residual_max=float(max(resid)) if resid else 0.0,
                seconds=round(time.time() - t0, 1), inverse=used)


def solve(mesh, pts_mm, dV_mm3, extra_pts_mm=None, with_curl=False, order=2, fmin_oil=fem.FMIN_OIL,
          fmax_oil=fem.FMAX_OIL, threads=None, max_dofs=None, on_meshed=None):
    """Eigenmodes with their fields at the sample points: the "basis" of cavity.fem.solve_solid
    (pts_mm, dV_mm3, E (M, N, 3) float32 with sum |E|^2 dV = 1 per mode, freq_GHz in oil,
    freq_vac_GHz, eps_bg, n_tets, n_dofs, solve_s, eigen_residual_max, inverse; H if with_curl;
    E_extra / extra_pts_mm if extra points, e.g. probe tips, are given)."""
    from ngsolve import GridFunction, curl
    t0 = time.time()
    fes, free, w, V, resid, used = _eigen(mesh, order, fmin_oil, fmax_oil, threads, max_dofs, on_meshed)
    t_solve = time.time() - t0
    f_vac = fem.C0 * np.sqrt(w) / (2 * np.pi) / 1e9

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
    out = dict(pts_mm=pts, dV_mm3=float(dV_mm3), E=E, freq_GHz=f_vac / np.sqrt(fem.EPS_OIL), freq_vac_GHz=f_vac,
               eps_bg=fem.EPS_OIL, n_tets=int(mesh.ne), n_dofs=int(fes.ndof), solve_s=t_solve,
               eigen_residual_max=float(max(resid)) if resid else 0.0, inverse=used)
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
