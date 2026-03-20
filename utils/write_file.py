def write_file(filename, content):
    """
    Writes content to a file.
    """

    try:
        with open(filename, "w") as file:
            file.write(content)

        return f"{filename} written successfully."

    except Exception as e:
        return str(e)
