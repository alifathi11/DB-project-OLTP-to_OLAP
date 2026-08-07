from config import CHECKPOINT_FILE

def read_checkpoint():
    try: 
        with open(CHECKPOINT_FILE, "r") as file: 
            return int(file.read().strip())
    except FileNotFoundError:
        return 0

def write_checkpoint(audit_id):
    with open(CHECKPOINT_FILE, "w") as file:
        file.write(str(audit_id))