# m = 1, B = 10
python3 myprog.py 0.4 1 H 0.5 1.5 2.0 0.333 0.333 0.334 10
python3 myprog.py 0.6 1 H 0.5 1.5 2.0 0.333 0.333 0.334 10
python3 myprog.py 0.8 1 H 0.5 1.5 2.0 0.333 0.333 0.334 10

# m = 1, B = -1 (infinite)
python3 myprog.py 0.4 1 H 0.5 1.5 2.0 0.333 0.333 0.334 -1
python3 myprog.py 0.6 1 H 0.5 1.5 2.0 0.333 0.333 0.334 -1
python3 myprog.py 0.8 1 H 0.5 1.5 2.0 0.333 0.333 0.334 -1

# m = 4, B = 10
python3 myprog.py 0.4 4 H 0.5 1.5 2.0 0.333 0.333 0.334 10
python3 myprog.py 0.6 4 H 0.5 1.5 2.0 0.333 0.333 0.334 10
python3 myprog.py 0.8 4 H 0.5 1.5 2.0 0.333 0.333 0.334 10

# m = 4, B = -1 (infinite)
python3 myprog.py 0.4 4 H 0.5 1.5 2.0 0.333 0.333 0.334 -1
python3 myprog.py 0.6 4 H 0.5 1.5 2.0 0.333 0.333 0.334 -1
python3 myprog.py 0.8 4 H 0.5 1.5 2.0 0.333 0.333 0.334 -1

# Test cases for service_time1.txt
python3 myprog.py 0.4 1 G service_time1.txt 10
python3 myprog.py 0.4 1 G service_time1.txt -1
python3 myprog.py 0.4 4 G service_time1.txt 10
python3 myprog.py 0.4 4 G service_time1.txt -1
python3 myprog.py 0.6 1 G service_time1.txt 10
python3 myprog.py 0.6 1 G service_time1.txt -1
python3 myprog.py 0.6 4 G service_time1.txt 10
python3 myprog.py 0.6 4 G service_time1.txt -1
python3 myprog.py 0.8 1 G service_time1.txt 10
python3 myprog.py 0.8 1 G service_time1.txt -1
python3 myprog.py 0.8 4 G service_time1.txt 10
python3 myprog.py 0.8 4 G service_time1.txt -1

# Test cases for service_time2.txt
python3 myprog.py 0.4 1 G service_time2.txt 10
python3 myprog.py 0.4 1 G service_time2.txt -1
python3 myprog.py 0.4 4 G service_time2.txt 10
python3 myprog.py 0.4 4 G service_time2.txt -1
python3 myprog.py 0.6 1 G service_time2.txt 10
python3 myprog.py 0.6 1 G service_time2.txt -1
python3 myprog.py 0.6 4 G service_time2.txt 10
python3 myprog.py 0.6 4 G service_time2.txt -1
python3 myprog.py 0.8 1 G service_time2.txt 10
python3 myprog.py 0.8 1 G service_time2.txt -1
python3 myprog.py 0.8 4 G service_time2.txt 10
python3 myprog.py 0.8 4 G service_time2.txt -1
