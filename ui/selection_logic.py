import pandas as pd
from calculator import calculate_required_C, calculate_life_in_revolutions, calculate_equivalent_load

def filter_and_rank_parts(df_catalogs: pd.DataFrame, user_inputs: dict):
    """
    Filters the COTS DataFrame based on technical, geometric, and logistics constraints, 
    then ranks the compliant parts.
    
    Returns: df_ranked, C_required (DataFrame, float)
    """
    # 1. EXTRACT INPUTS
    Fr = user_inputs['Fr_kN']
    Fa = user_inputs['Fa_kN']
    L10h = user_inputs['required_life_h']
    n_rpm = user_inputs['speed_rpm']
    bore_d_req = user_inputs['shaft_diameter_mm']
    OD_max = user_inputs['max_OD_mm']
    min_cost = user_inputs['min_cost_usd']
    max_cost = user_inputs['max_cost_usd'] 
    
    # Logistics Inputs (Defaults handle 'no constraint')
    max_lead_time = user_inputs.get('max_lead_time_days', float('inf'))
    material_pref = user_inputs.get('material_preference', None)
    
    # 2. CALCULATE C_req
    L_mil = calculate_life_in_revolutions(L10h, n_rpm)
    
    # Use mean C0 for P calculation (as a placeholder for individual C0)
    mean_C0 = df_catalogs['Catalog_C0_kN'].mean()
    if pd.isna(mean_C0):
        mean_C0 = 10.0 # Default if CSV is corrupted
        
    P_eq = calculate_equivalent_load(Fr, Fa, mean_C0) 
    C_required = calculate_required_C(P_eq, L_mil)

    # 3. FILTERING
    df_filtered = df_catalogs.copy()
    
    # A. Performance and Geometric Checks
    # Filter 1: Dynamic Load Rating (C_catalog >= C_required)
    df_filtered = df_filtered[df_filtered['Catalog_C_kN'] >= C_required].copy()
    # Filter 2: Bore/Shaft Match
    df_filtered = df_filtered[df_filtered['bore_mm'] == bore_d_req].copy()
    
    # Filter 3: Outer Diameter Constraint (Only filter if Dmax is not the infinite placeholder)
    if OD_max != float('inf'):
        df_filtered = df_filtered[df_filtered['outer_mm'] <= OD_max].copy()
    
    # B. Cost Constraints
    # Filter 4 & 5: Cost Range
    df_filtered = df_filtered[
        (df_filtered['Cost_USD'] >= min_cost) & 
        (df_filtered['Cost_USD'] <= max_cost)
    ].copy()
    
    # C. Logistics and Material Constraints
    # Filter 6: Lead Time
    if max_lead_time != float('inf'):
        df_filtered = df_filtered[df_filtered['Lead_Time_Days'] <= max_lead_time].copy()

    # Filter 7: Material Preference
    if material_pref:
        # Use str.lower() for case-insensitive matching
        df_filtered = df_filtered[df_filtered['material'].str.lower() == material_pref.lower()].copy()

    df_compliant = df_filtered
    
    if df_compliant.empty:
        return pd.DataFrame(), C_required 

    # 4. SCORING AND RANKING
    
    # 4a. Technical Margin (Maximize)
    df_compliant['Life_Margin'] = df_compliant['Catalog_C_kN'] / C_required
    
    # 4b. Normalized Cost (Minimize)
    max_cost_compliant = df_compliant['Cost_USD'].max()
    df_compliant['Norm_Cost'] = df_compliant['Cost_USD'] / max_cost_compliant if max_cost_compliant > 0 else 0
    
    # 4c. Normalized Lead Time (Minimize)
    max_lead_time_compliant = df_compliant['Lead_Time_Days'].max()
    df_compliant['Norm_LeadTime'] = df_compliant['Lead_Time_Days'] / max_lead_time_compliant if max_lead_time_compliant > 0 else 0
    
    # Weighting factors (Adjust based on project priority, sum to 1.0)
    W_MARGIN = 0.5  
    W_COST = 0.3    
    W_LEAD = 0.2    
    
    # Composite Score: Maximize Margin, Minimize Cost/Time
    df_compliant['Score'] = (W_MARGIN * df_compliant['Life_Margin']) - \
                           (W_COST * df_compliant['Norm_Cost']) - \
                           (W_LEAD * df_compliant['Norm_LeadTime'])
                           
    df_ranked = df_compliant.sort_values(by='Score', ascending=False)
    
    # Calculate Estimated Life in Hours (L10h_new = L10h_required * Margin^3)
    df_ranked['Calculated_Life_h'] = (df_ranked['Life_Margin'] ** 3) * L10h 
    
    # 5. FINAL RETURN (Selecting only necessary columns for the Flask app)
    return df_ranked[['Part_Number', 'Catalog_C_kN', 'Cost_USD', 
                      'Lead_Time_Days', 'Calculated_Life_h', 'Score']], C_required