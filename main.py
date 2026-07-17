import time 

from config import PIPELINE_CONFIG
from pipeline import run_pipeline_once

def main(): 
    interval_seconds = PIPELINE_CONFIG["interval_seconds"]

    while True: 
        run_pipeline_once()
        time.sleep(interval_seconds)

if __name__ == "__main__": 
    main()