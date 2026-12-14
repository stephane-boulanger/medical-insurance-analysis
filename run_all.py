"""
RUN ALL - COMPLETE ANALYSIS PIPELINE
======================================

This script runs all the analysis steps in order.

Steps:
1. Exploratory Data Analysis (EDA)
2. Data Preprocessing
3. Feature Exploration
4. Visualizations
5. Regional Analysis (Bonus)

Usage:
    python run_all.py

Author: Data Analysis Team
Date: October 2025
"""

import subprocess
import sys
import time
import os

def run_script(script_path, script_name):
    """
    Runs a Python script and displays the result.
    
    Args:
        script_path (str): Path to the script
        script_name (str): Script name for display
    """
    print("\n" + "="*80)
    print(f"RUNNING: {script_name}")
    print("="*80)
    
    start_time = time.time()
    
    try:
        # Change the working directory to scripts/
        original_dir = os.getcwd()
        os.chdir('scripts')
        
        # Run the script
        result = subprocess.run([sys.executable, os.path.basename(script_path)], 
                              capture_output=False, 
                              text=True,
                              check=True)
        
        # Return to the original directory
        os.chdir(original_dir)
        
        elapsed_time = time.time() - start_time
        
        print("\n" + "-"*80)
        print(f"✓ {script_name} completed successfully!")
        print(f"  Execution time: {elapsed_time:.2f} seconds")
        print("-"*80)
        
        return True
        
    except subprocess.CalledProcessError as e:
        # Return to the original directory on error
        os.chdir(original_dir)
        
        elapsed_time = time.time() - start_time
        
        print("\n" + "-"*80)
        print(f"✗ Error while running {script_name}")
        print(f"  Error code: {e.returncode}")
        print(f"  Elapsed time: {elapsed_time:.2f} seconds")
        print("-"*80)
        
        return False

def main():
    """
    Main function that runs all the scripts in order.
    """
    print("\n" + "="*80)
    print("COMPLETE ANALYSIS PIPELINE FOR MEDICAL INSURANCE COSTS")
    print("="*80)
    print("\nThis script will run all the analysis steps:")
    print("  1. Exploratory Data Analysis (EDA)")
    print("  2. Data Preprocessing")
    print("  3. Feature Exploration")
    print("  4. Visualizations (Matplotlib & Seaborn)")
    print("  5. Regional Analysis (Bonus)")
    print("\nThis may take several minutes...")
    print("="*80)
    
    # Define the scripts to run
    scripts = [
        ("scripts/1_eda.py", "1. Exploratory Data Analysis (EDA)"),
        ("scripts/2_preprocessing.py", "2. Data Preprocessing"),
        ("scripts/3_feature_exploration.py", "3. Feature Exploration"),
        ("scripts/4_visualizations.py", "4. Visualizations"),
        ("scripts/5_regional_analysis.py", "5. Regional Analysis (Bonus)")
    ]
    
    # Counters
    total_scripts = len(scripts)
    successful = 0
    failed = 0
    
    # Global start time
    global_start_time = time.time()
    
    # Run each script
    for script_path, script_name in scripts:
        if run_script(script_path, script_name):
            successful += 1
        else:
            failed += 1
            print(f"\nError detected. Stopping the pipeline.")
            break
    
    # Total time
    total_time = time.time() - global_start_time
    
    # Final summary
    print("\n" + "="*80)
    print("EXECUTION SUMMARY")
    print("="*80)
    print(f"\nScripts run: {successful + failed}/{total_scripts}")
    print(f"  ✓ Succeeded: {successful}")
    print(f"  ✗ Failed: {failed}")
    print(f"\nTotal execution time: {total_time:.2f} seconds ({total_time/60:.2f} minutes)")
    
    # Check the generated files
    print("\n" + "-"*80)
    print("GENERATED FILES")
    print("-"*80)
    
    # Cleaned dataset
    if os.path.exists('data/insurance_clean.csv'):
        size = os.path.getsize('data/insurance_clean.csv') / 1024
        print(f"✓ Cleaned dataset: data/insurance_clean.csv ({size:.2f} KB)")
    else:
        print("✗ Cleaned dataset not found")
    
    if os.path.exists('data/insurance_clean_essential.csv'):
        size = os.path.getsize('data/insurance_clean_essential.csv') / 1024
        print(f"✓ Essential dataset: data/insurance_clean_essential.csv ({size:.2f} KB)")
    
    # Visualizations
    viz_dirs = ['visualizations/eda', 'visualizations/features', 'visualizations/regional']
    total_viz = 0
    
    for viz_dir in viz_dirs:
        if os.path.exists(viz_dir):
            files = [f for f in os.listdir(viz_dir) if f.endswith('.png')]
            total_viz += len(files)
            print(f"✓ {viz_dir}: {len(files)} visualizations")
    
    print(f"\nTotal visualizations created: {total_viz}")
    
    # Final message
    print("\n" + "="*80)
    if failed == 0:
        print("PIPELINE COMPLETED SUCCESSFULLY!")
    else:
        print("PIPELINE COMPLETED WITH ERRORS")
    print("="*80)
    
    if failed == 0:
        print("\nNext steps:")
        print("  1. Review the visualizations in the visualizations/ folder")
        print("  2. Examine the cleaned dataset: data/insurance_clean.csv")
        print("  3. Create your PowerPoint presentation with the insights")
        print("  4. Prepare your final report")
    
    print("\n" + "="*80)
    
    return failed == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

