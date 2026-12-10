"""Preferred entry point for Modular Arithmetic Music; legacy imports still work."""
from finite_field_music import (prime, units, power_is_permutation, validate, mapping,
                               transform_rows, transform_midi, demo, analyze, main)
from gffm import (Weights, metrics, cost, candidates, rank_global, optimize_phrases,
                  random_mapping, QuadraticField)

if __name__ == '__main__':
    main()
