def ask(question, default=None):
    hint = f" [{default}]" if default else ""
    return input(f"{question}{hint}: ").strip() or default


def choose(question, options):
    while True:
        answer = ask(f"{question} ({'/'.join(options)})")
        if answer in options:
            return answer
