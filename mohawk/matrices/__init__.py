"""
Prefix matrices for the Mohawk verb generator.

- RED:    someone → something (agent → patient). Source: p.4 top grid.
- BLUE:   something → someone (patient → agent). Source: p.4 bottom grid.
- PURPLE: someone → someone (transitive). Source: p.8.

Each is a dict keyed by:
  - RED/BLUE:   (person_canonical, stem_class) -> MatrixCell
  - PURPLE:     (subject_canonical, object_canonical, stem_class) -> MatrixCell

Stem classes: C, A, I, E, O.
"""

from mohawk.matrices.red import RED
from mohawk.matrices.blue import BLUE
from mohawk.matrices.purple import PURPLE

__all__ = ["RED", "BLUE", "PURPLE"]
