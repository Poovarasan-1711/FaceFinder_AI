import os
import csv
import subprocess

import customtkinter as ctk
from PIL import Image

from video_player import VideoPlayer


# ==========================================
# Result Window
# ==========================================

class ResultWindow(ctk.CTkToplevel):

    def __init__(self, parent, matches):

        super().__init__(parent)

        self.title("FaceFinder Results")
        self.geometry("1000x700")
        self.resizable(True, True)

        self.matches = matches
        self.result_folder = os.path.join(
            "results",
            "captures"
        )

        print("\nRESULT MATCHES:")
        for match in self.matches:
            print(match)

        self.build_ui()

    # ==========================================
    # Build UI
    # ==========================================

    def build_ui(self):

        # ---------------- Title ----------------

        title = ctk.CTkLabel(
            self,
            text="🔍 Search Results",
            font=("Arial", 28, "bold")
        )

        title.pack(pady=20)

        # ---------------- Controls ----------------

        control_frame = ctk.CTkFrame(self)

        control_frame.pack(
            fill="x",
            padx=20,
            pady=10
        )

        self.count_label = ctk.CTkLabel(
            control_frame,
            text=f"Matches Found : {len(self.matches)}",
            font=("Arial", 16, "bold")
        )

        self.count_label.pack(
            side="left",
            padx=20
        )

        self.sort_button = ctk.CTkButton(
            control_frame,
            text="Sort by Similarity ↓",
            command=self.sort_matches
        )

        self.sort_button.pack(
            side="right",
            padx=10
        )

        self.folder_button = ctk.CTkButton(
            control_frame,
            text="📂 Open Folder",
            command=self.open_folder
        )

        self.folder_button.pack(
            side="right",
            padx=10
        )

        self.export_button = ctk.CTkButton(
            control_frame,
            text="📄 Export CSV",
            command=self.export_csv
        )

        self.export_button.pack(
            side="right",
            padx=10
        )

        # ---------------- Scroll Area ----------------

        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            width=950,
            height=520
        )

        self.scroll_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        self.display_results()

    # ==========================================
    # Export CSV
    # ==========================================

    def export_csv(self):

        os.makedirs(
            "results/reports",
            exist_ok=True
        )

        csv_path = os.path.join(
            "results",
            "reports",
            "matches.csv"
        )

        with open(
            csv_path,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "ID",
                "Time",
                "Similarity",
                "Image",
                "Video"
            ])

            for match in self.matches:

                writer.writerow([
                    match["id"],
                    match["time"],
                    f"{match['similarity']:.3f}",
                    match["image"],
                    match["video"]
                ])

        print(f"CSV exported: {csv_path}")

        self.open_folder()

    # ==========================================
    # Display Result Cards
    # ==========================================

    def display_results(self):

        # Clear old cards
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        # No matches
        if len(self.matches) == 0:

            ctk.CTkLabel(
                self.scroll_frame,
                text="No matches found",
                font=("Arial", 20, "bold")
            ).pack(
                pady=50
            )

            return

        # Create cards
        for index, match in enumerate(self.matches):

            self.create_match_card(
                index,
                match
            )

    # ==========================================
    # Create Match Card
    # ==========================================

    def create_match_card(self, index, match):

        card = ctk.CTkFrame(
            self.scroll_frame
        )

        card.pack(
            fill="x",
            padx=10,
            pady=10
        )

        image_path = os.path.join(
            self.result_folder,
            match["image"]
        )

        print("IMAGE PATH:", image_path)
        print("EXISTS:", os.path.exists(image_path))

        # --------------------------------------
        # Thumbnail
        # --------------------------------------

        if os.path.exists(image_path):

            img = Image.open(image_path)

            img.thumbnail((160, 120))

            photo = ctk.CTkImage(
                light_image=img,
                dark_image=img,
                size=(160, 120)
            )

            image_label = ctk.CTkLabel(
                card,
                image=photo,
                text=""
            )

            image_label.pack(
                side="left",
                padx=20,
                pady=15
            )

        else:

            image_label = ctk.CTkLabel(
                card,
                text="No Preview",
                width=160,
                height=120,
                font=("Arial", 16, "bold")
            )

            image_label.pack(
                side="left",
                padx=20,
                pady=15
            )


        

        # --------------------------------------
        # Information
        # --------------------------------------

        info_frame = ctk.CTkFrame(card)

        info_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        info_text = (
            f"Match #{index + 1}\n\n"
            f"Time : {match['time']}\n"
            f"Similarity : {match['similarity']:.3f}\n"
            f"Video : {os.path.basename(match['video'])}"
        )

        ctk.CTkLabel(
            info_frame,
            text=info_text,
            justify="left",
            font=("Arial", 16)
        ).pack(
            anchor="w",
            padx=10,
            pady=10
        )

        # --------------------------------------
        # Buttons
        # --------------------------------------

        button_frame = ctk.CTkFrame(card)

        button_frame.pack(
            side="right",
            padx=20,
            pady=15
        )

        ctk.CTkButton(
            button_frame,
            text="🖼 Open Image",
            width=140,
            command=lambda p=image_path:
                self.open_image(p)
        ).pack(
            pady=5
        )

        ctk.CTkButton(
            button_frame,
            text="▶ Play Video",
            width=140,
            command=lambda m=match:
                self.play_video(m)
        ).pack(
            pady=5
        )

    # ==========================================
    # Play Video
    # ==========================================

    def play_video(self, match):

        try:

            VideoPlayer(
                self,
                match["video"],
                [match]
            )

        except Exception as e:

            print("Video Player Error:", e)

    # ==========================================
    # Sort Matches
    # ==========================================

    def sort_matches(self):

        self.matches.sort(
            key=lambda x: x["similarity"],
            reverse=True
        )

        self.display_results()

    # ==========================================
    # Open Image
    # ==========================================

    def open_image(self, image_path):

        image_path = os.path.abspath(image_path)

        if not os.path.exists(image_path):

            print("Image not found:", image_path)
            return

        try:

            if os.name == "nt":

                os.startfile(image_path)

            else:

                subprocess.Popen(
                    [
                        "xdg-open",
                        image_path
                    ]
                )

        except Exception as e:

            print("Open Image Error:", e)

    # ==========================================
    # Open Results Folder
    # ==========================================

    def open_folder(self):

        folder = os.path.abspath(self.result_folder)

        if not os.path.exists(folder):

            print("Folder not found:", folder)
            return

        try:

            if os.name == "nt":

                os.startfile(folder)

            else:

                subprocess.Popen(
                    [
                        "xdg-open",
                        folder
                    ]
                )

        except Exception as e:

            print("Open Folder Error:", e)


# ==========================================
# Test Mode
# ==========================================

if __name__ == "__main__":

    app = ctk.CTk()

    app.geometry("300x200")

    sample = [

        {
            "id": 1,
            "time": "00:04",
            "similarity": 0.91,
            "image": "match_120.jpg",
            "video": "sample.mp4"
        },

        {
            "id": 2,
            "time": "00:12",
            "similarity": 0.88,
            "image": "match_300.jpg",
            "video": "sample.mp4"
        }

    ]

    ResultWindow(
        app,
        sample
    )

    app.mainloop()