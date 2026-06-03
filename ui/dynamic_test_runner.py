import pandas as pd
import selection_logic

def get_user_scenario_from_terminal():
    """Prompts the user for all necessary engineering and logistics parameters."""
    print("\n--- Enter Dynamic Design Parameters (All values in kN, mm, hours, or RPM) ---")
    
    try:
        # 1. Loads 
        Fr = float(input("Enter Radial Load (Fr in kN): "))
        Fa_str = input("Enter Axial Load (Fa in kN, leave blank for 0.0): ")
        
        # 2. Life & Speed
        L10h = float(input("Enter Required Life (hours): "))
        n_rpm = float(input("Enter Operating Speed (RPM): "))
        
        # 3. Geometry
        bore_d_req = float(input("Enter Shaft Diameter (Bore d in mm): "))
        OD_max_str = input("Enter Max Outer Diameter (Max OD in mm, leave blank for no limit): ")
        
        # 4. Logistics & Cost
        min_cost_str = input("Enter Minimum Cost (USD, leave blank for 0.0): ")
        max_cost_str = input("Enter Maximum Cost (USD, leave blank for no limit): ")
        
        # 5. NEW: Lead Time and Material
        max_lead_time_str = input("Enter Maximum Lead Time (Days, leave blank for no limit): ")
        material_pref = input("Enter Material Preference (e.g., 'bearing_steel', leave blank for none): ")
        
        # --- Type Handling and Defaults ---
        Fa = float(Fa_str) if Fa_str else 0.0
        OD_max = float(OD_max_str) if OD_max_str else float('inf')
        min_cost = float(min_cost_str) if min_cost_str else 0.0
        max_cost = float(max_cost_str) if max_cost_str else float('inf')
        max_lead_time = int(max_lead_time_str) if max_lead_time_str else float('inf')
        material_pref = material_pref.strip() if material_pref.strip() else None


        # Map inputs to the dictionary structure expected by selection_logic.py
        return {
            'Fr_kN': Fr,
            'Fa_kN': Fa,
            'required_life_h': L10h,
            'speed_rpm': n_rpm,
            'shaft_diameter_mm': bore_d_req,
            'max_OD_mm': OD_max,
            'min_cost_usd': min_cost, 
            'max_cost_usd': max_cost,
            'max_lead_time_days': max_lead_time,
            'material_preference': material_pref
        }
        
    except ValueError:
        print("\n❌ Error: Invalid input. Please enter only numbers for the numeric parameters.")
        return None

def run_dynamic_test():
    """Runs the COTS selection logic using live terminal input."""
    
    try:
        df_catalogs = pd.read_csv('Bearings.csv') 
        # Clean column names and standardize geometric column names
        df_catalogs.columns = df_catalogs.columns.str.strip()
        df_catalogs.rename(columns={'Bore_d_mm': 'bore_mm', 'Outer_D_mm': 'outer_mm'}, inplace=True)
    except FileNotFoundError:
        print("❌ FATAL ERROR: Bearings.csv not found. Cannot run test.")
        return

    # 1. Get dynamic input from the user
    user_inputs = get_user_scenario_from_terminal()
    
    if user_inputs is None:
        return

    print("\n--- Running COTS Selection Logic ---")
    
    # 2. Call the core logic function with dynamic input
    results_df, C_req_output = selection_logic.filter_and_rank_parts(df_catalogs, user_inputs)
    
    # 3. Display Output
    if results_df.empty:
        print("\n--- No Compliant Parts Found ---")
        print(f"Required C_req ({C_req_output:.2f} kN) was too high or constraints were too strict.")
    else:
        print("\n--- ✅ SUCCESS: COTS Selection Matrix (Ranked) ---")
        print(f"Target C_req: {C_req_output:.2f} kN")
        
        # Select and format columns for clean terminal output
        display_columns = ['Part_Number', 'Catalog_C_kN', 'Cost_USD', 'Lead_Time_Days', 'Calculated_Life_h', 'Score']
        final_df = results_df.filter(items=display_columns)

        # Print the results
        print(final_df.to_string(index=False, float_format="%.2f"))

if __name__ == '__main__':
    run_dynamic_test()