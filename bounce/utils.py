import sys
import os
import shutil

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

def get_saved_path(relative_path):
    save_path = os.path.join(os.path.dirname(sys.executable), relative_path)
    if not os.path.exists(save_path):
        original = resource_path(relative_path)
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        shutil.copyfile(original, save_path)
    return save_path