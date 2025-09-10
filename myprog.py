
import sys
import math
import random
import simpy


# Service time generators
def hyper_exponential_service_time(mu1, mu2, mu3, p1, p2, p3):
    """Generate a service time from a 3-phase hyper-exponential distribution."""
    r = random.random()
    if r < p1:
        return random.expovariate(mu1)
    elif r < p1 + p2:
        return random.expovariate(mu2)
    else:
        return random.expovariate(mu3)

def general_service_time(pmf):
    """
    Generate a service time based on a provided pmf.
    pmf is a list of tuples: (service_time, probability).
    """
    r = random.random()
    cumulative = 0.0
    for s, prob in pmf:
        cumulative += prob
        if r < cumulative:
            return s
    return pmf[-1][0]  # fallback



class QueueSimulation:
    def __init__(self, env, arrival_rate, m, service_mode, service_params, B, sim_time):
        """
        env: SimPy environment
        arrival_rate: lambda (arrival rate)
        m: number of servers
        service_mode: 'H' for hyper-exponential, 'G' for general
        service_params: tuple for H (mu1, mu2, mu3, p1, p2, p3) or list for G: [(s1, p1), (s2, p2), ...]
        B: waiting buffer capacity (if B == -1, then infinite buffer)
        sim_time: simulation time
        """
        self.env = env
        self.arrival_rate = arrival_rate
        self.m = m
        self.service_mode = service_mode
        self.service_params = service_params
        self.B = math.inf if B == -1 else B  # waiting room capacity (not counting those in service)
        self.sim_time = sim_time

        # Create a SimPy Resource for the servers
        self.servers = simpy.Resource(env, capacity=m)

        # Metrics
        self.total_delay = 0.0
        self.total_delay_sq = 0.0
        self.num_served = 0
        self.num_dropped = 0

        # For time-average number in system
        self.area_num_in_system = 0.0
        self.last_event_time = 0.0

        # Busy period metrics
        self.busy_periods = []
        self.in_busy_period = False
        self.busy_start_time = None

        # Total number in system (in service + waiting)
        self.system_occupancy = 0

    def get_service_time(self):
        if self.service_mode == 'H':
            mu1, mu2, mu3, p1, p2, p3 = self.service_params
            return hyper_exponential_service_time(mu1, mu2, mu3, p1, p2, p3)
        elif self.service_mode == 'G':
            pmf = self.service_params
            return general_service_time(pmf)
        else:
            raise ValueError("Unknown service mode. Use 'H' or 'G'.")

    def update_time_avg(self):
        # Update area under occupancy curve
        dt = self.env.now - self.last_event_time
        self.area_num_in_system += self.system_occupancy * dt
        self.last_event_time = self.env.now

    def start_busy_period(self):
        if not self.in_busy_period:
            self.in_busy_period = True
            self.busy_start_time = self.env.now

    def end_busy_period(self):
        if self.in_busy_period:
            self.busy_periods.append(self.env.now - self.busy_start_time)
            self.in_busy_period = False
            self.busy_start_time = None

    def arrival(self):
        """Process that generates arrivals."""
        customer_id = 0
        while self.env.now < self.sim_time:
            # Wait for next arrival
            inter_arrival = random.expovariate(self.arrival_rate)
            yield self.env.timeout(inter_arrival)
            self.update_time_avg()

            # Check current occupancy (servers busy + queue length)
            occupancy = self.system_occupancy
            if occupancy >= self.m + self.B:
                # Buffer full, drop the customer
                self.num_dropped += 1
            else:
                # Accepted customer
                if occupancy == 0:
                    self.start_busy_period()
                self.system_occupancy += 1
                # Start a new process for the customer
                self.env.process(self.customer_process(customer_id, self.env.now))
            customer_id += 1

    def customer_process(self, customer_id, arrival_time):
        """Process representing a customer's service."""
        with self.servers.request() as req:
            yield req
            # Service starts once the request is granted
            service_time = self.get_service_time()
            yield self.env.timeout(service_time)
            # Customer departs
            self.update_time_avg()
            delay = self.env.now - arrival_time
            self.total_delay += delay
            self.total_delay_sq += delay**2
            self.num_served += 1
            self.system_occupancy -= 1
            if self.system_occupancy == 0:
                self.end_busy_period()

    def run(self):
        # Start the arrival process
        self.env.process(self.arrival())
        # Run simulation until sim_time
        self.env.run(until=self.sim_time)
        # Final update for area under curve
        self.update_time_avg()

        avg_delay = self.total_delay / self.num_served if self.num_served > 0 else 0.0
        variance_delay = (self.total_delay_sq / self.num_served - avg_delay**2) if self.num_served > 0 else 0.0
        avg_num_in_system = self.area_num_in_system / self.env.now if self.env.now > 0 else 0.0
        blocking_probability = self.num_dropped / (self.num_dropped + self.num_served) if (self.num_dropped + self.num_served) > 0 else 0.0
        avg_busy_period = sum(self.busy_periods) / len(self.busy_periods) if self.busy_periods else 0.0

        return {
            'avg_delay': avg_delay,
            'variance_delay': variance_delay,
            'avg_num_in_system': avg_num_in_system,
            'blocking_probability': blocking_probability,
            'avg_busy_period': avg_busy_period,
            'num_served': self.num_served,
            'num_dropped': self.num_dropped
        }


def main():
    if len(sys.argv) < 6:
        print("Usage:")
        print("For hyper-exponential: python myprog.py ArrivalRate Servers H Rate1 Rate2 Rate3 p1 p2 p3 B")
        print("For general:         python myprog.py ArrivalRate Servers G ServiceTimeFile B")
        sys.exit(1)

    arrival_rate = float(sys.argv[1])
    m = int(sys.argv[2])
    mode = sys.argv[3]  # "H" or "G"

    if mode == "H":
        if len(sys.argv) != 11:
            print("For hyper-exponential mode, provide 9 arguments: ArrivalRate Servers H Rate1 Rate2 Rate3 p1 p2 p3 B")
            sys.exit(1)
        mu1 = float(sys.argv[4])
        mu2 = float(sys.argv[5])
        mu3 = float(sys.argv[6])
        p1 = float(sys.argv[7])
        p2 = float(sys.argv[8])
        p3 = float(sys.argv[9])
        # Next argument is B
        B = int(sys.argv[10]) if len(sys.argv) > 10 else 0
        if abs(p1 + p2 + p3 - 1.0) > 1e-6:
            print("Error: Probabilities do not sum to 1.")
            sys.exit(1)
        service_params = (mu1, mu2, mu3, p1, p2, p3)
    elif mode == "G":
        if len(sys.argv) != 6:
            print("For general mode, provide 5 arguments: ArrivalRate Servers G ServiceTimeFile B")
            sys.exit(1)
        service_time_file = sys.argv[4]
        B = int(sys.argv[5])
        pmf = []
        with open(service_time_file, 'r') as f:
            lines = f.readlines()
        try:
            num_entries = int(lines[0].strip())
        except:
            print("Error reading the number of entries from the file.")
            sys.exit(1)
        if len(lines) < num_entries + 1:
            print("Error: Not enough lines in the service time file.")
            sys.exit(1)
        total_prob = 0.0
        for line in lines[1:num_entries+1]:
            parts = line.strip().split()
            if len(parts) != 2:
                continue
            s_val = float(parts[0])
            prob = float(parts[1])
            total_prob += prob
            pmf.append((s_val, prob))
        if abs(total_prob - 1.0) > 1e-6:
            print("Error: Sum of probabilities in the service time file does not equal 1.")
            sys.exit(1)
        service_params = pmf
    else:
        print("Error: Service mode must be either H or G.")
        sys.exit(1)

    # Simulation time can be adjusted as needed (here we use 10000 time units)
    sim_time = 10000

    env = simpy.Environment()
    simulation = QueueSimulation(env, arrival_rate, m, mode, service_params, B, sim_time)
    results = simulation.run()

    # Output format: B: 10; L: 0.4; m: 4; R: 10.4; N: 0.4
    print(f"B: {B if B != math.inf else '∞'}; L: {arrival_rate}; m: {m}; R: {results['avg_delay']:.4f}; N: {results['avg_num_in_system']:.4f}")
    print(f"Variance delay: {results['variance_delay']:.4f}; Busy period avg: {results['avg_busy_period']:.4f}; Blocking probability: {results['blocking_probability']:.4f}")
    print(f"Total served: {results['num_served']}; Total dropped: {results['num_dropped']}")
    

if __name__ == '__main__':
    main()
