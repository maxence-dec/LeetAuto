EXTENSIONS = {
    "c": "c",
    "cpp": "cpp",
    "rust": "rs",
    "mysql": "sql",
    "mssql": "sql",
    "oraclesql": "sql",
    "python": "py",
    "python3": "py",
    "csharp": "cs",
    "java": "java",
}


def extension(lang):
    return EXTENSIONS.get(lang, "txt")
