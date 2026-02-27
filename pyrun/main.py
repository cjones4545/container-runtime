import os # import the os built in python module to interact with the operating system 
import sys # import the sys built in python module to access command line arguments and exit the program 

def usage() -> None: # define the function usage
    print("Usage:python3 main.py <command> [args...]")
    print("Example: python2 main.py bash")
    sys.exit(1)

if len(sys.argv) < 2: # if the length of the command has fewer than 2 arguments then exit and print message
    usage()

cmd = " ".join(sys.argv[1:]) # append last argument to be what is executed as a command in the os call 

# new layer to add the mount namespace (-m)
full_cmd = f"sudo unshare -p -f -m --mount-proc {cmd}"

print("f[pyrun] {full_cmd}")
rc = os.system(full_cmd)

# os.system() returns a wait status, this code extracts the program's exit code 
sys.exit(rc >> 8)
