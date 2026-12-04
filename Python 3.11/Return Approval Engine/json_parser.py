def parse(text: str) -> dict[str, int | bool | str]:
    if type(text) is not str:
        raise ValueError("invalid_json")
    position = 0

    def whitespace():
        nonlocal position
        while position < len(text) and text[position] in " \t\r\n":
            position += 1

    def take(character):
        nonlocal position
        whitespace()
        if position < len(text) and text[position] == character:
            position += 1
            return True
        return False

    def string_value():
        nonlocal position
        if not take('"'):
            raise ValueError("invalid_json")
        result = []
        escapes = {
            '"': '"',
            "\\": "\\",
            "/": "/",
            "b": "\b",
            "f": "\f",
            "n": "\n",
            "r": "\r",
            "t": "\t",
        }
        while position < len(text):
            character = text[position]
            position += 1
            if character == '"':
                return "".join(result)
            if not 32 <= ord(character) <= 126:
                raise ValueError("invalid_json")
            if character == "\\":
                if position == len(text) or text[position] not in escapes:
                    raise ValueError("invalid_json")
                character = escapes[text[position]]
                position += 1
            result.append(character)
        raise ValueError("invalid_json")

    def value():
        nonlocal position
        whitespace()
        if position == len(text):
            raise ValueError("invalid_json")
        if text[position] == '"':
            return string_value()
        for word, decoded in [("true", True), ("false", False)]:
            if text.startswith(word, position):
                position += len(word)
                return decoded
        start = position
        if text[position] == "-":
            position += 1
        if position == len(text) or not "0" <= text[position] <= "9":
            raise ValueError("invalid_json")
        if text[position] == "0":
            position += 1
        else:
            while position < len(text) and "0" <= text[position] <= "9":
                position += 1
        digits = text[start:position]
        if len(digits.lstrip("-")) > 19:
            raise ValueError("invalid_json")
        number = int(digits)
        if not -(2**63) <= number <= 2**63 - 1:
            raise ValueError("invalid_json")
        return number

    result = {}
    if not take("{"):
        raise ValueError("invalid_json")
    if not take("}"):
        while True:
            key = string_value()
            if not take(":"):
                raise ValueError("invalid_json")
            parsed = value()
            if key in result:
                raise ValueError("invalid_json")
            result[key] = parsed
            if not take(","):
                break
        if not take("}"):
            raise ValueError("invalid_json")
    whitespace()
    if position != len(text):
        raise ValueError("invalid_json")
    return result
