import subprocess

print("Step 1: Running DBSCAN Clustering...")
subprocess.run(["python", "revenue_based_dbscan.py"])

print("Step 2: Creating Demand Zones...")
subprocess.run(["python", "zonation.py"])

print("Step 3: Generating Map...")
subprocess.run(["python", "map_visualization.py"])

print("Step 4: Generating Recommendations...")
subprocess.run(["python", "taluk_wedding_dbscan.py"])

print("✅ Project Execution Completed!")