import os
import yaml

def load_settings(config_path="config/settings.yaml"):
    """
    Loads configuration settings from settings.yaml.
    
    Args:
        config_path (str): Path to the settings.yaml file.
        
    Returns:
        dict: The loaded configuration dictionary.
    """
    # If config_path is relative, try to resolve it from the workspace root (parent of src)
    if not os.path.isabs(config_path):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        potential_path = os.path.join(base_dir, config_path)
        if os.path.exists(potential_path):
            config_path = potential_path

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
            print(f"[Config] Successfully loaded configuration from {config_path}")
            return config
    except FileNotFoundError:
        print(f"[Config] Error: configuration file not found at {config_path}")
        raise
    except yaml.YAMLError as e:
        print(f"[Config] Error parsing YAML file: {e}")
        raise
