import os # import the os built in python module to interact with the operating system 
import sys # import the sys built in python module to access command line arguments and exit the program 

if len(sys.argv) < 2: # if the length of the command has fewer than 2 arguments then exit and print message
    print("Usage: python3 main.py <command>")
    sys.exit(1)

cmd = " ".join(sys.argv[1:])

print("Launching in new PID namespace")
os.system(f"sudo unshare -p -f --mount-proc {cmd}")
# currently only doing process isolation 