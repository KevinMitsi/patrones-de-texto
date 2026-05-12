"""Punto de entrada de la aplicacion."""
from gui.app import AppPrincipal


def main() -> None:
    app = AppPrincipal()
    app.mainloop()


if __name__ == "__main__":
    main()

