# calculator.py

# --- Constants for Deep Groove Ball Bearings (ISO 281 simplified) ---
BEARING_EXPONENT_P = 3.0
# Simplified e ratio: Axial load is significant if Fa/Fr > e
E_RATIO_SIMPLIFIED = 0.25 
# Simplified Y factor: Used when Fa/Fr > e (MUST be based on your research assumption)
Y_FACTOR_SIMPLIFIED = 1.5 

# --- 1. LIFE CONVERSION ---
def calculate_life_in_revolutions(L10h: float, n_rpm: float) -> float:
    # ... (No changes needed here) ...
    if L10h <= 0 or n_rpm <= 0:
        raise ValueError("Life and RPM must be positive values.")
    
    L10_millions = (60 * n_rpm * L10h) / 1_000_000
    return L10_millions

# --- 2. EQUIVALENT DYNAMIC LOAD (P) ---
def calculate_equivalent_load(Fr: float, Fa: float, C0: float) -> float:
    """
    Calculates the Equivalent Dynamic Load (P) using a simplified ISO 281 approach.
    
    NOTE: This implementation uses fixed simplified constants (E_RATIO, Y_FACTOR) 
    for prototype simplicity, instead of the complex C0-dependent lookup table.
    """
    if Fr <= 0:
        # Handle near-pure axial load scenarios (P is generally just Fa in this case)
        # This requires careful error handling or assuming a minimum Fr for the formula.
        return Fa 
    
    if Fa / Fr <= E_RATIO_SIMPLIFIED:
        # Low Axial Load: P ≈ Fr
        X = 1.0
        Y = 0.0
    else:
        # Significant Axial Load: P = 0.56*Fr + Y*Fa
        X = 0.56
        Y = Y_FACTOR_SIMPLIFIED
        
    P = (X * Fr) + (Y * Fa)
    return P

# --- 3. REQUIRED DYNAMIC LOAD RATING (C_req) ---
def calculate_required_C(P: float, L10_millions: float) -> float:
    """
    Calculates the minimum Required Basic Dynamic Load Rating (C_req).
    Uses the fixed BEARING_EXPONENT_P (3.0 for ball bearings).
    """
    if P <= 0 or L10_millions <= 0:
        raise ValueError("Equivalent Load and Life must be positive.")
        
    C_req = P * (L10_millions ** (1/BEARING_EXPONENT_P))
    return C_req

# --- REMOVE: if _name_ == '_main_': block ---
# This file is a library; remove the test execution block here.