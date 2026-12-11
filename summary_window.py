import customtkinter as ctk


class SummaryWindow(ctk.CTkToplevel):

    def __init__(self, parent, stats):

        super().__init__(parent)

        self.title("Search Summary")
        self.geometry("500x420")
        self.resizable(False, False)

        self.grab_set()

        title = ctk.CTkLabel(
            self,
            text="✅ Search Completed",
            font=("Arial", 26, "bold")
        )
        title.pack(pady=20)

        data = stats.to_dict()

        info = f"""
Total Frames        : {data["total_frames"]}

Frames Scanned      : {data["frames_scanned"]}

Faces Detected      : {data["faces_detected"]}

Matches Found       : {data["matches_found"]}

Best Similarity     : {data["best_similarity"]:.3f}

Processing Time     : {data["processing_time"]:.2f} sec

Processing Speed    : {data["processing_speed"]:.2f} FPS
"""

        label = ctk.CTkLabel(
            self,
            text=info,
            justify="left",
            font=("Consolas", 15)
        )

        label.pack(padx=25, pady=10)

        ctk.CTkButton(
            self,
            text="OK",
            width=120,
            command=self.destroy
        ).pack(pady=25)