def ask(question, default=None):
    hint = f" [{default}]" if default else ""
    return input(f"{question}{hint}: ").strip() or default


def matching(answer, options):
    return [option for option in options if option.startswith(answer.lower())]


# The start of an option is enough, in any case: "T" picks "team".
def choose(question, options):
    while True:
        found = matching(ask(f"{question} ({'/'.join(options)})", ""), options)
        if len(found) == 1:
            return found[0]
        print(f"Please type {' or '.join(options)}.")
