from quackalog.core.settings import CONTEXT_LINE_LENGTH


def clip(text):
    return text[:CONTEXT_LINE_LENGTH]


def one_line(text):
    return " ".join(text.split())


def words_in(text):
    return {word.strip(".,:;!?()'\"").removesuffix("'s") for word in text.lower().split()}


def section(title, lines):
    return f"{title}:\n" + "\n".join(f"- {line}" for line in lines)


# "1 commit", "3 commits".
def count_text(count, thing):
    return f"{count} {thing}" if count == 1 else f"{count} {thing}s"


# Long lists are cut to the last few, and the rest are counted.
def last_few(lines, most):
    hidden = len(lines) - most
    return [*lines[-most:], f"and {hidden} more"] if hidden > 0 else lines
