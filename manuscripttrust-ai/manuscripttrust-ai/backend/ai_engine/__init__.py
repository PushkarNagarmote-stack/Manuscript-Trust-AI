"""AI engine package — Member B's stand-in.

Member D builds against the *contracts* of Member B's AI pipeline. Since the
real implementation is owned by Member B, this package provides functional
stubs that produce realistic outputs matching the agreed JSON shapes:

- comparison.py        -> semantic comparison results (ChangeRecord list)
- correction_matching.py -> correction match results (CorrectionMatch list)
- recommendation.py    -> recommendation result
- data_generator.py    -> deterministic mock data generators for the contracts

These are thin orchestrations that call into the existing `confidence.py`
similarity helpers. Swap calls to these stubs for Member B's real module on
integration — the schemas in `app.schemas` remain the fixed contract.
"""
