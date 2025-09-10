#!/usr/bin/env python3
import sys
import numpy as np
import simpy
import matplotlib.pyplot as plt
from collections import defaultdict

class SlottedAlohaSimulation:
    def __init__(self, M, L, B, C_ratio=1.0, sim_time=10000):
        """
        Initialize the slotted ALOHA simulation
        
        Args:
            M: Number of nodes
            L: Overall packet generation rate
            B: Backoff probability
            C_ratio: Ratio of channels to nodes (C/M)
            sim_time: Simulation time in slots
        """
        self.env = simpy.Environment()
        self.M = M                      # Number of nodes
        self.L = L                      # Overall arrival rate
        self.arrival_rate = L/M         # Per-node arrival rate
        self.B = B                      # Backoff probability
        self.C = max(1, int(M * C_ratio))  # Number of channels
        self.sim_time = sim_time        # Simulation time in slots
        
        # Create channel resource
        self.channels = simpy.Resource(self.env, capacity=self.C)
        
        # Statistics
        self.packets_generated = 0
        self.packets_transmitted = 0
        self.total_delay = 0
        self.slots_with_success = 0
        self.total_slots = 0
        
        # Node state tracking (for DTMC validation)
        self.state_counts = {
            'idle': 0,              # V0
            'transmitting_no_buffer': 0,  # V1
            'transmitting_with_buffer': 0,  # V2
            'backoff_no_buffer': 0,      # V3
            'backoff_with_buffer': 0     # V4
        }
        
        # Nodes
        self.nodes = []
        
        # Initialize metrics
        self.per_node_throughput = 0
        self.system_throughput = 0
        self.delay = 0
    
    def run(self):
        """Run the simulation"""
        # Create nodes
        for i in range(self.M):
            node = self.Node(i, self)
            self.nodes.append(node)
            self.env.process(node.process())
        
        # Slot counter process for statistics
        self.env.process(self.count_slots())
        
        # Run the simulation
        self.env.run(until=self.sim_time)
        
        # Calculate performance metrics
        if self.packets_transmitted > 0:
            self.delay = self.total_delay / self.packets_transmitted
        
        self.per_node_throughput = self.packets_transmitted / (self.sim_time * self.M)
        self.system_throughput = self.packets_transmitted / self.sim_time
        
        # Print state distribution for debugging
        total_states = sum(self.state_counts.values())
        # if total_states > 0:
        #     print("State distribution:")
        #     for state, count in self.state_counts.items():
        #         print(f"  {state}: {count/total_states:.4f}")
    
    def count_slots(self):
        """Process to count slots and record statistics"""
        while True:
            self.total_slots += 1
            
            # Count current node states for DTMC validation
            state_counts = defaultdict(int)
            for node in self.nodes:
                state_counts[node.state] += 1
            
            # Update cumulative state counts
            for state, count in state_counts.items():
                if state in self.state_counts:
                    self.state_counts[state] += count
            
            # Wait for next slot
            yield self.env.timeout(1)
    
    class Node:
        def __init__(self, node_id, simulation):
            """Initialize a node"""
            self.node_id = node_id
            self.sim = simulation
            self.buffer = []  # Packet buffer (max size 1)
            self.state = "idle"  # idle, transmitting_no_buffer, transmitting_with_buffer, backoff_no_buffer, backoff_with_buffer
        
        def process(self):
            """Main node process"""
            # Start packet generation process
            self.sim.env.process(self.generate_packets())
            
            # Main node state machine
            while True:
                if self.state == "idle":
                    # Check if a packet has arrived
                    if self.buffer:
                        # Have a packet to send, try to transmit
                        self.state = "transmitting_no_buffer"
                        yield self.sim.env.process(self.transmit_packet())
                    else:
                        # No packet, just wait
                        yield self.sim.env.timeout(1)
                
                elif self.state.startswith("transmitting"):
                    # This is handled by transmit_packet
                    yield self.sim.env.timeout(1)
                
                elif self.state.startswith("backoff"):
                    # In backoff state, probabilistically leave
                    if np.random.random() < self.sim.B:
                        # Leave backoff
                        if self.buffer:
                            if self.state == "backoff_with_buffer":
                                self.state = "transmitting_with_buffer"
                            else:
                                self.state = "transmitting_no_buffer"
                                
                            yield self.sim.env.process(self.transmit_packet())
                        else:
                            self.state = "idle"
                    else:
                        # Stay in backoff
                        yield self.sim.env.timeout(1)
        
        def generate_packets(self):
            """Generate packets according to Poisson process"""
            while True:
                # Generate the next packet arrival time (exponential distribution)
                interarrival = np.random.exponential(1.0 / self.sim.arrival_rate)
                
                # Wait until the next packet arrival
                yield self.sim.env.timeout(interarrival)
                
                # Create a new packet
                packet = {
                    'id': self.sim.packets_generated,
                    'arrival_time': self.sim.env.now,
                    'node': self.node_id
                }
                self.sim.packets_generated += 1
                
                # Add to buffer if space available (max 1 packet)
                if len(self.buffer) < 1:
                    self.buffer.append(packet)
                    
                    # Update state if a packet arrives while in a specific state
                    if self.state == "transmitting_no_buffer":
                        self.state = "transmitting_with_buffer"
                    elif self.state == "backoff_no_buffer":
                        self.state = "backoff_with_buffer"
        
        def transmit_packet(self):
            """Attempt to transmit the next packet"""
            # Request a channel
            with self.sim.channels.request() as req:
                yield req
                
                # Transmit for one slot
                yield self.sim.env.timeout(1)
                
                # Determine if transmission was successful (no collision)
                # Count how many nodes are transmitting
                transmitting = sum(1 for node in self.sim.nodes 
                                   if node.state.startswith("transmitting"))
                
                if transmitting == 1 or (transmitting <= self.sim.C):
                    # Successful transmission - either only one node is transmitting
                    # or we have enough channels for all transmitting nodes
                    packet = self.buffer.pop(0)
                    
                    # Record statistics
                    self.sim.packets_transmitted += 1
                    self.sim.total_delay += self.sim.env.now - packet['arrival_time']
                    self.sim.slots_with_success += 1
                    
                    # Update state based on buffer
                    if self.buffer:
                        if self.state == "transmitting_with_buffer":
                            self.state = "transmitting_no_buffer"
                    else:
                        self.state = "idle"
                else:
                    # Collision detected - go to backoff
                    if self.buffer:
                        if self.state == "transmitting_with_buffer":
                            self.state = "backoff_with_buffer"
                        else:
                            self.state = "backoff_no_buffer"
                    else:
                        self.state = "backoff_no_buffer"

def run_experiment(M, L, B, C_ratio=1.0, sim_time=10000):
    """Run a single experiment and return results"""
    sim = SlottedAlohaSimulation(M, L, B, C_ratio, sim_time)
    sim.run()
    
    return {
        'M': M,
        'L': L,
        'B': B,
        'C_ratio': C_ratio,
        'per_node_throughput': sim.per_node_throughput,
        'system_throughput': sim.system_throughput,
        'delay': sim.delay
    }

def main():
    """Parse command line arguments and run simulation"""
    if len(sys.argv) != 4:
        print("Usage: ./sades.py M L B")
        sys.exit(1)
    
    M = int(sys.argv[1])     # Number of nodes
    L = float(sys.argv[2])   # Overall arrival rate
    B = float(sys.argv[3])   # Backoff probability
    
    # Run simulation
    sim = SlottedAlohaSimulation(M, L, B)
    sim.run()
    
    # Print results in required format
    print(f"M = {M}; L = {L:.2f}; PNT = {sim.per_node_throughput:.3f}; SYT = {sim.system_throughput:.3f}; D = {sim.delay:.3f}")

if __name__ == "__main__":
    main()
