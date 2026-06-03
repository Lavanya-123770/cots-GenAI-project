# test_calculator.py

import unittest
from calculator import (
    calculate_life_in_revolutions, 
    calculate_equivalent_load, 
    calculate_required_C, 
    BEARING_EXPONENT_P, 
    E_RATIO_SIMPLIFIED, 
    Y_FACTOR_SIMPLIFIED
)

class TestBearingCalculator(unittest.TestCase):
    
    # ... (Keep existing tests: test_life_conversion and test_required_c_calculation) ...

    def test_low_axial_load(self):
        # Case 1: Fa/Fr <= E_RATIO (0.25). Should use X=1.0, Y=0.0 (P ≈ Fr)
        Fr = 10.0 # kN
        Fa = 2.0  # kN (Fa/Fr = 0.20, which is <= 0.25)
        C0 = 100.0 # kN (C0 doesn't affect P here, but required for function signature)
        
        P_calculated = calculate_equivalent_load(Fr, Fa, C0)
        # Expected P = (1.0 * 10.0) + (0.0 * 2.0) = 10.0
        self.assertAlmostEqual(P_calculated, 10.0, places=2) 
        
    def test_high_axial_load(self):
        # Case 2: Fa/Fr > E_RATIO (0.25). Should use X=0.56, Y=1.5
        Fr = 5.0 # kN
        Fa = 2.0  # kN (Fa/Fr = 0.40, which is > 0.25)
        C0 = 10.0 # kN
        
        # Expected P = (0.56 * Fr) + (Y_FACTOR_SIMPLIFIED * Fa)
        expected_P = (0.56 * 5.0) + (Y_FACTOR_SIMPLIFIED * 2.0) # 2.8 + (1.5 * 2.0) = 5.8
        P_calculated = calculate_equivalent_load(Fr, Fa, C0)
        self.assertAlmostEqual(P_calculated, expected_P, places=2)

if __name__ == '__main__':
    unittest.main(argv=['first-arg-is-ignored'], exit=False)