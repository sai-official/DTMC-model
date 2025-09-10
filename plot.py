#!/usr/bin/env python3
import numpy as np
import matplotlib.pyplot as plt
from sadtmc import solve_dtmc
from sades import SlottedAlohaSimulation,run_experiment

def run_experiments():
    """Run experiments with varying parameters and generate plots"""
    # Parameters
    L_values = [0.001, 0.005, 0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 0.6]
    M_values = [16, 32]
    B_values = [0.3, 0.5]
    
    # Results storage
    results = {}
    
    for M in M_values:
        for B in B_values:
            key = (M, B)
            results[key] = {
                'L': L_values,
                'dtmc_throughput': [],
                'des_throughput': [],
                'dtmc_delay': [],
                'des_delay': []
            }
            
            for L in L_values:
                print(f"Running experiments: M={M}, B={B}, L={L}")
                # DTMC mathematical model
                pnt_dtmc, syt_dtmc, delay_dtmc = solve_dtmc(M, L, B)
                results[key]['dtmc_throughput'].append(syt_dtmc)
                results[key]['dtmc_delay'].append(delay_dtmc)
                    
                # DES simulation using the provided implementation
                sim_result = run_experiment(M, L, B)
                results[key]['des_throughput'].append(sim_result['system_throughput'])
                results[key]['des_delay'].append(sim_result['delay'])
                    
                print(f"  DTMC: Throughput={syt_dtmc:.3f}, Delay={delay_dtmc:.3f}")
                print(f"  DES:  Throughput={sim_result['system_throughput']:.3f}, Delay={sim_result['delay']:.3f}")
                # # DTMC mathematical model
                # pnt_dtmc, syt_dtmc, delay_dtmc = solve_dtmc(M, L, B)
                # results[key]['dtmc_throughput'].append(syt_dtmc)
                # results[key]['dtmc_delay'].append(delay_dtmc)
                
                # # DES simulation
                # sim = run_experiment(M, L, B)
                # results[key]['des_throughput'].append(sim_result['system_throughput'])
                # results[key]['des_delay'].append(sim_result['delay'])
                    
                # sim = run_experiment(M, L, B)
                # sim.env.run(until=sim.sim_time)
                # results[key]['des_throughput'].append(sim.system_throughput)
                # results[key]['des_delay'].append(sim.delay)
                
                # print(f"  DTMC: Throughput={syt_dtmc:.3f}, Delay={delay_dtmc:.3f}")
                # print(f"  DES:  Throughput={sim.system_throughput:.3f}, Delay={sim.delay:.3f}")
    
    # Plot results
    plot_results(results, M_values, B_values)
    
    return results

def plot_results(results, M_values, B_values):
    """Generate throughput and delay plots"""
    # System Throughput Plot
    plt.figure(figsize=(10, 6))
    
    for M in M_values:
        for B in B_values:
            key = (M, B)
            L_values = results[key]['L']
            
            # Plot DTMC results as lines
            plt.plot(L_values, results[key]['dtmc_throughput'], 
                     label=f"DTMC: M={M}, B={B}", linewidth=2)
            
            # Plot DES results as points
            marker = 'o' if M == 16 else 's'
            plt.plot(L_values, results[key]['des_throughput'], 
                     marker=marker, linestyle='none', 
                     label=f"DES: M={M}, B={B}")
    
    plt.xlabel("Packet Generation Rate (L)")
    plt.ylabel("System Throughput")
    plt.title("System Throughput vs Packet Generation Rate")
    plt.grid(True)
    plt.legend()
    plt.savefig("system_throughput.png")
    
    # Per-packet Latency Plot
    plt.figure(figsize=(10, 6))
    
    for M in M_values:
        for B in B_values:
            key = (M, B)
            L_values = results[key]['L']
            
            # Plot DTMC results as lines
            plt.plot(L_values, results[key]['dtmc_delay'], 
                     label=f"DTMC: M={M}, B={B}", linewidth=2)
            
            # Plot DES results as points
            marker = 'o' if M == 16 else 's'
            plt.plot(L_values, results[key]['des_delay'], 
                     marker=marker, linestyle='none', 
                     label=f"DES: M={M}, B={B}")
    
    plt.xlabel("Packet Generation Rate (L)")
    plt.ylabel("Per-packet Latency")
    plt.title("Per-packet Latency vs Packet Generation Rate")
    plt.grid(True)
    plt.legend()
    plt.savefig("packet_latency.png")
    
    # Separate plots for M=16 and M=32
    for M in M_values:
        # Throughput
        plt.figure(figsize=(8, 5))
        for B in B_values:
            key = (M, B)
            L_values = results[key]['L']
            plt.plot(L_values, results[key]['dtmc_throughput'], 
                     label=f"DTMC: B={B}", linewidth=2)
            plt.plot(L_values, results[key]['des_throughput'], 
                     marker='o', linestyle='none', label=f"DES: B={B}")
        
        plt.xlabel("Packet Generation Rate (L)")
        plt.ylabel("System Throughput")
        plt.title(f"System Throughput (M={M})")
        plt.grid(True)
        plt.legend()
        plt.savefig(f"system_throughput_M{M}.png")
        
        # Latency
        plt.figure(figsize=(8, 5))
        for B in B_values:
            key = (M, B)
            L_values = results[key]['L']
            plt.plot(L_values, results[key]['dtmc_delay'], 
                     label=f"DTMC: B={B}", linewidth=2)
            plt.plot(L_values, results[key]['des_delay'], 
                     marker='o', linestyle='none', label=f"DES: B={B}")
        
        plt.xlabel("Packet Generation Rate (L)")
        plt.ylabel("Per-packet Latency")
        plt.title(f"Per-packet Latency (M={M})")
        plt.grid(True)
        plt.legend()
        plt.savefig(f"packet_latency_M{M}.png")

if __name__ == "__main__":
    run_experiments()
