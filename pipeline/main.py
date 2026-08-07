import time 

from config import load_runtime_config
from pipeline import run_pipeline_once


def main():

    while True: 
        runtime_config = load_runtime_config()

        run_pipeline_once(runtime_config)
        
        time.sleep(runtime_config["interval_seconds"])

if __name__ == "__main__": 
    main()