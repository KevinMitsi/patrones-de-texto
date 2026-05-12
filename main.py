"""Punto de entrada de la aplicacion."""
from gui import AppPrincipal


def main() -> None:
    app = AppPrincipal()
    app.mainloop()


if __name__ == "__main__":
    main()

