import os


def load_document(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()


def create_chunks(text):
    """Return one chunk per topic, so facts stay with their heading.

    Topics are separated by two blank lines, and the first line is the name.
    """
    chunks = []

    for section in text.split("\n\n\n"):
        section = section.strip()

        if section:
            chunks.append(section)

    return chunks


def get_topic(chunk):
    return chunk.split("\n", 1)[0].strip()


if __name__ == "__main__":

    file_path = os.path.join(
        os.path.dirname(__file__),
        "documents",
        "career_skills.txt"
    )

    text = load_document(file_path)

    chunks = create_chunks(text)

    print("Number of chunks:", len(chunks))

    for i, chunk in enumerate(chunks):
        print("\n--- Chunk", i + 1, "---")
        print(chunk)
