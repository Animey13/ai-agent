import os


def get_files_info(directory="."):
    """
    Returns a list of files and folders in the given directory.
    """

    try:
        files = os.listdir(directory)
        return files
    except Exception as e:
        return str(e)
