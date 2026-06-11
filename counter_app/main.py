"""Entry point for the Counter App."""

from .app import CounterApp


def main() -> None:
    app = CounterApp()
    app.mainloop()


if __name__ == "__main__":
    main()
