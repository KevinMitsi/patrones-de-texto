"""Runner minimo para probar el motor de regex."""
from motor import findall, match, search


def main() -> None:
    casos = [
        ("a+b", "aaab", True),
        ("ab|cd", "cd", True),
        ("colou?r", "color", True),
        ("colou?r", "colour", True),
        ("h.*o", "hola mundo", True),
        ("^hola", "hola mundo", True),
        ("mundo$", "hola mundo", True),
        ("[a-c]{2,3}", "ab", True),
        ("[a-c]{2,3}", "abcd", False),
        ("\babc\b", "xx abc yy", True),
    ]

    for patron, texto, esperado in casos:
        obtenido = match(patron, texto) if patron.startswith("^") else search(patron, texto) is not None
        print(f"{patron!r} -> {texto!r} = {obtenido} (esperado {esperado})")

    print(findall(r"\d+", "a1 b22 c333"))


if __name__ == "__main__":
    main()

