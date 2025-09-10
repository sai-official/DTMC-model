#!/usr/bin/env python3
import subprocess
import matplotlib.pyplot as plt
import os
from collections import defaultdict

# Configuration
SIMULATION_COMMAND = 'python3 myprog.py'
NUM_REPLICATIONS = 5  # Number of runs to average results
OUTPUT_DIR = 'plots'

def run_simulation(params):
    """Run simulation with given parameters and return parsed metrics"""
    command = [
        'python3', 'myprog.py',
        str(params['lambda']),
        str(params['m']),
        params['service_mode']
    ]
    
    if params['service_mode'] == 'H':
        command += [
            str(params['mu1']),
            str(params['mu2']),
            str(params['mu3']),
            str(params['p1']),
            str(params['p2']),
            str(params['p3']),
            str(params['B'])
        ]
    else:  # G mode
        command += [
            params['service_file'],
            str(params['B'])
        ]

    metrics = defaultdict(list)
    
    for _ in range(NUM_REPLICATIONS):
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode != 0:
            continue

        # Parse output
        output = result.stdout.split('\n')
        if len(output) < 3:
            continue

        # Parse first line
        line1 = {k.strip(): v.strip() for k, v in 
                [part.split(':', 1) for part in output[0].split(';')]}
        # Parse second line
        line2 = {k.strip(): v.strip() for k, v in 
                [part.split(':', 1) for part in output[1].split(';')]}

        metrics['avg_delay'].append(float(line1.get('R', 0)))
        metrics['avg_num_in_system'].append(float(line1.get('N', 0)))
        metrics['variance_delay'].append(float(line2.get('Variance delay', 0)))
        metrics['avg_busy_period'].append(float(line2.get('Busy period avg', 0)))
        metrics['blocking_probability'].append(float(line2.get('Blocking probability', 0)))

    # Average results across replications
    return {k: sum(v)/len(v) for k, v in metrics.items()} if metrics else None

def plot_results(data, experiment_set, service_file=None):
    """Generate plots from collected data"""
    metrics = ['avg_delay', 'avg_num_in_system', 'variance_delay', 
              'avg_busy_period', 'blocking_probability']
    lambda_values = sorted({d['lambda'] for d in data})
    
    for metric in metrics:
        for m in {d['m'] for d in data}:
            plt.figure(figsize=(10, 6))
            
            # Group by B values
            for B in {d['B'] for d in data}:
                x = []
                y = []
                for d in data:
                    if d['m'] == m and d['B'] == B:
                        x.append(d['lambda'])
                        y.append(d['metrics'][metric])
                
                # Sort by lambda
                x, y = zip(*sorted(zip(x, y)))
                plt.plot(x, y, marker='o', label=f'B={B if B != -1 else "∞"}')

            plt.xlabel('λ (Arrival Rate)')
            plt.ylabel(metric.replace('_', ' ').title())
            plt.title(f'{experiment_set} - m={m} - {metric}')
            plt.legend()
            plt.grid(True)
            
            # Save plot
            filename = f"{experiment_set}_m{m}_{metric}"
            if service_file:
                filename += f"_{os.path.basename(service_file).split('.')[0]}"
            plt.savefig(f'{OUTPUT_DIR}/{filename}.png')
            plt.close()

def run_experiment_set1():
    """Run experiments for M/H3/m/B system"""
    data = []
    m_values = [1, 4]
    lambda_values = [0.4, 0.6, 0.8]
    B_values = [10, -1]
    
    for m in m_values:
        for lam in lambda_values:
            for B in B_values:
                params = {
                    'lambda': lam,
                    'm': m,
                    'service_mode': 'H',
                    'mu1': 0.5,
                    'mu2': 1.5,
                    'mu3': 2.0,
                    'p1': 1/3,
                    'p2': 1/3,
                    'p3': 1/3,
                    'B': B
                }
                
                metrics = run_simulation(params)
                if metrics:
                    data.append({
                        'm': m,
                        'lambda': lam,
                        'B': B,
                        'metrics': metrics
                    })
    
    plot_results(data, 'Set1')

def run_experiment_set2(service_files):
    """Run experiments for M/G/m/B system"""
    for service_file in service_files:
        data = []
        m_values = [1, 4]
        lambda_values = [0.4, 0.6, 0.8]
        B_values = [10, -1]
        
        for m in m_values:
            for lam in lambda_values:
                for B in B_values:
                    params = {
                        'lambda': lam,
                        'm': m,
                        'service_mode': 'G',
                        'service_file': service_file,
                        'B': B
                    }
                    
                    metrics = run_simulation(params)
                    if metrics:
                        data.append({
                            'm': m,
                            'lambda': lam,
                            'B': B,
                            'metrics': metrics
                        })
        
        plot_results(data, 'Set2', service_file)

if __name__ == '__main__':
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
    
    print("Running Experiment Set 1 (M/H3/m/B)...")
    run_experiment_set1()
    
    print("\nRunning Experiment Set 2 (M/G/m/B)...")
    service_files = ['service_time1.txt', 'service_time2.txt']  # Update with actual filenames
    run_experiment_set2(service_files)
    
    print(f"\nPlots saved to {OUTPUT_DIR}/ directory")
