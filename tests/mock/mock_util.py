import json
import os
from typing import Any, Dict

script_dir = os.path.dirname(__file__) + "/files/"

cache = {}


def read_file(path: list) -> str:
    try:
        path_key = "/".join(path)

        if path_key not in cache:
            with open(
                    os.path.join(
                        script_dir,
                        *path
                    )
            ) as f:
                cache[path_key] = f.read()

        return cache[path_key]
    except FileNotFoundError as e:
        print(f"Error: The file {path_key} was not found.")
    except json.JSONDecodeError:
        print(f"Error: The file {path_key} is not a valid JSON file.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")


def read_json_file(path: list) -> Dict[str, Any]:
    try:
        return json.loads(read_file(path))
    except json.JSONDecodeError:
        print(f"Error: The file {path_key} is not a valid JSON file.")
