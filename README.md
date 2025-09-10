# Performance Evaluation of Computer System

This repository contains a simulation tool for analysing different distributions. The provided Python script allows you to run simulations with different input file with graph distribution visualiser.

## Getting Started

### Prerequisites

Ensure you have Python 3 installed. You can check this by running:

```sh
python3 --version
pip3 install simpy matplotlib numpy
```

### File Structure

- `plot[2].py`: This file helps us to plot and see how simulation works.
- `.py`: The main Python script for running the simulation.
- `.txt`: Service time Input file.
-`.pdf`: Report PDF with Inferences listed.
- Other files are output


### Default Usage

By default, to plot the output images:

- Slotted Aloha: ./plot.py
- Queue Analysis: ./plot2.py

To run the simulation with these files, simply use:

Slotted Aloha (for some specific value)
```sh
./<py_file_name> M L B
```
M/H3/m/B (for some specific value)
```sh
python3 myprog ArrivalRate Servers H Rate1 Rate2 Rate3 p1 p2 p3 B
```
M/G/m/B (for some specific value)
```sh
python3 myprog ArrivalRate Servers G ServiceTimeFile B
```

### Example Commands

To run Slotted Aloha:
```sh
./sadtmc.py 16 0.001 0.3
./sades.py 16 0.001 0.3

```

To run Queue Analysis of M/H3/m/B and M/G/m/B:
```
python3 myprog.py 0.8 1 H 0.5 1.5 2.0 0.333 0.333 0.334 10
python3 myprog.py 0.4 1 G service_time1.txt 10

```
To run all combination of the input for Queue Analysis:

```sh
run
./exp
```

This README provides a comprehensive guide for using the script, including customization options and detailed instructions for running the simulation with sample input and output (GUI).
