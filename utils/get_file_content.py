def get_file_content(filename):
    """
    Reads and returns the content of a file.
    """

    try:
        with open(filename, "r") as file:
            content = file.read()

        return content

    except Exception as e:
        return str(e)
