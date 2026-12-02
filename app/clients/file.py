ACKNOWLEDGEMENT_FILEPATH = "app/data/acknowledgement.txt"

def get_acknowledgement():
    """Read acknowledgement file"""
    text = None
    with open(ACKNOWLEDGEMENT_FILEPATH, "r") as f:
        text = f.read()
    return text        
