"""SageMath-dependent group-ring functions for the SDS database.

Import this module only in an environment with SageMath installed.
The ordinary database queries are in sds_code.py.
"""
from sage.all import AdditiveAbelianGroup, GroupAlgebra, ZZ, vector, legendre_symbol
from sds_code import get_sds
import ast

def toGroup(G, g):
    """Convert a database coordinate (integer or list) to an additive group element."""
    if G.is_cyclic() and not isinstance(g, (list, tuple)):
        return G(vector([g]))
    return G(g)


def sds_as_gp_ring_elt(D):
    """Convert [v,k,lam,G,P,N] to an element of ZZ[G]."""
    if type(D[3]) is list:
        G = AdditiveAbelianGroup(D[3])
    else:
        G = AdditiveAbelianGroup(ast.literal_eval(D[3]))
    R = GroupAlgebra(G, ZZ)
    A = R.zero()
    for g in D[4]:
        A += R(toGroup(G, g))
    for g in D[5]:
        A -= R(toGroup(G, g))
    return A


def get_sds_in_groupring(v, k, lam, G, i):
    """Return the ith known SDS as a group-ring element."""
    D = get_sds(v, k, lam,G, i)
    return None if D is None else sds_as_gp_ring_elt(D)


def gp_ring_elt_map(A, t):
    """Apply g -> t*g to group elements of a group-ring element."""
    R = A.parent()
    B = R.zero()
    for g, coeff in A:
        B += coeff * R(t*g)
    return B


def is_sds(D):
    """Check A*A^(-1) = (k-lam)*1_G + lam*sum(G), with 0,+/-1 coefficients."""
    v, k, lam = D[:3]
    A = sds_as_gp_ring_elt(D)
    G = A.parent().group()
    B = gp_ring_elt_map(A, -1)
    C = A * B
    if G.order() != v:
        return False
    for g in G:
        a = A.coefficient(g)
        if abs(a) > 1:
            return False
        if C.coefficient(g) != (k if g == G.zero() else lam):
            return False
    return True
