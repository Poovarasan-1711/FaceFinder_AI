import os
import subprocess
from tkinter import messagebox

import customtkinter as ctk

from history import SearchHistory


class HistoryWindow(ctk.CTkToplevel):

    def __init__(self, parent):

        super().__init__(parent)

        self.title("Search History")
        self.geometry("1100x700")
        self.resizable(True, True)

        self.history = SearchHistory()

        self.build_ui()


    # ==========================================
    # UI
    # ==========================================

    def build_ui(self):

        title = ctk.CTkLabel(
            self,
            text="📜 Search History",
            font=("Arial", 28, "bold")
        )

        title.pack(pady=20)


        self.control_frame = ctk.CTkFrame(self)

        self.control_frame.pack(
            fill="x",
            padx=20,
            pady=10
        )


        self.count_label = ctk.CTkLabel(
            self.control_frame,
            text="",
            font=("Arial", 16, "bold")
        )

        self.count_label.pack(
            side="left",
            padx=20
        )


        


        self.refresh_button = ctk.CTkButton(
            self.control_frame,
            text="🔄 Refresh",
            command=self.refresh
        )

        self.refresh_button.pack(
            side="right",
            padx=10
        )


        self.clear_button = ctk.CTkButton(
            self.control_frame,
            text="🗑 Clear History",
            command=self.clear_history
        )

        self.clear_button.pack(
            side="right",
            padx=10
        )

        self.export_button = ctk.CTkButton(
            self.control_frame,
            text="📄 Export CSV",
            command=self.export_history
        )

        self.export_button.pack(
            side="right",
            padx=10
        )


        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            width=1000,
            height=550
        )

        self.scroll_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        self.refresh()


    # ==========================================
    # Display
    # ==========================================

    def display_history(self):

        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        history = self.history.get_history()

        if not history:

            ctk.CTkLabel(
                self.scroll_frame,
                text="No Search History",
                font=("Arial", 18)
            ).pack(pady=40)

            return

        for item in reversed(history):

            self.create_history_card(item)


    # ==========================================
    # Card
    # ==========================================

    def create_history_card(self, item):

        card = ctk.CTkFrame(
            self.scroll_frame
        )

        card.pack(
            fill="x",
            padx=10,
            pady=10
        )


        info = (
            f"Search #{item.get('id', '-')}\n\n"
            f"Date : {item.get('date', '-')}\n"
            f"Video : {item.get('video', '-')}\n"
            f"Matches : {item.get('matches', 0)}\n"
            f"Best Similarity : "
            f"{float(item.get('best_similarity', 0)):.3f}\n"
            f"Processing Time : "
            f"{item.get('processing_time', 0)} sec"
        )


        ctk.CTkLabel(
            card,
            text=info,
            justify="left",
            font=("Arial", 15)
        ).pack(
            side="left",
            padx=20,
            pady=20
        )


        button_frame = ctk.CTkFrame(card)

        button_frame.pack(
            side="right",
            padx=20,
            pady=15
        )


        ctk.CTkButton(
            button_frame,
            text="📄 Open Report",
            width=140,
            command=lambda p=item.get("report"):
            self.open_path(p)
        ).pack(pady=5)


        ctk.CTkButton(
            button_frame,
            text="📂 Open Captures",
            width=140,
            command=lambda p=item.get("captures"):
            self.open_path(p)
        ).pack(pady=5)


        ctk.CTkButton(
            button_frame,
            text="🗑 Delete",
            width=140,
            fg_color="firebrick",
            hover_color="darkred",
            command=lambda i=item.get("id"):
            self.delete_history(i)
        ).pack(pady=5)


    # ==========================================
    # Open Path
    # ==========================================

    def open_path(self, path):

        if not path:
            return

        path = os.path.abspath(path)

        if not os.path.exists(path):

            messagebox.showerror(
                "Not Found",
                f"Path does not exist:\n{path}"
            )

            return

        try:

            if os.name == "nt":
                os.startfile(path)

            else:
                subprocess.Popen(
                    ["xdg-open", path]
                )

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )


    # ==========================================
    # Delete
    # ==========================================

    def delete_history(self, search_id):

        confirm = messagebox.askyesno(
            "Delete Search",
            "Delete this search from history?"
        )

        if not confirm:
            return

        self.history.delete_search(
            search_id
        )

        self.refresh()


    # ==========================================
    # Clear
    # ==========================================

    def clear_history(self):

        confirm = messagebox.askyesno(
            "Clear History",
            "Are you sure you want to delete ALL search history?"
        )

        if not confirm:
            return

        self.history.clear_history()

        self.refresh()


    # ==========================================
    # Refresh
    # ==========================================

    def refresh(self):

        self.history.load_history()

        self.count_label.configure(
            text=(
                f"Total Searches : "
                f"{self.history.total_searches()}"
            )
        )

        self.display_history()


    # ==========================================
    # Export
    # ==========================================

    def export_history(self):

        try:

            path = self.history.export_csv()

            messagebox.showinfo(
                "Export Complete",
                f"CSV exported successfully:\n\n{path}"
            )

        except Exception as e:

            messagebox.showerror(
                "Export Error",
                str(e)
            )


if __name__ == "__main__":

    app = ctk.CTk()
    app.geometry("300x200")

    HistoryWindow(app)

    app.mainloop()