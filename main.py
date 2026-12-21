# ==========================================
# Animal Feed Cost Optimization
# Main Application
# ==========================================

import customtkinter as ctk
from gui import App


def main():
    """Start the Cattle Feed Cost Optimizer application."""

    ctk.deactivate_automatic_dpi_awareness()

    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
