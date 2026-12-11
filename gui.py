from tkinter import filedialog
import os
import cv2
import threading

from scipy import stats

from summary_window import SummaryWindow

import customtkinter as ctk
from PIL import Image

from config import load_settings, save_settings
from detector import detect_faces, crop_faces
from video_search import search_video, search_folder
from live_search import search_live
from result_window import ResultWindow
from settings_window import SettingsWindow
from history_window import HistoryWindow

# ==========================================
# Appearance
# ==========================================

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class FaceFinderGUI(ctk.CTk):

    def open_history(self):
        HistoryWindow(self)

    # ==========================================
    # Initialization
    # ==========================================

    def __init__(self):

        super().__init__()

        self.title("FaceFinder AI")
        self.geometry("1300x900")
        self.resizable(True, True)

        self.settings = load_settings()

        self.search_running = False
        self.stop_requested = False
        self.selected_image = None
        self.original_image = None

        self.detected_faces = []
        self.face_objects = []
        self.face_photos = []

        self.selected_face_index = None
        self.selected_face_data = None

        self.analytics_cards = {}

        self.build_ui()

    # ==========================================
    # Settings Window
    # ==========================================

    def open_settings(self):

        window = SettingsWindow(
            self,
            self.settings
        )

        window.grab_set()
        window.wait_window()

        save_settings(self.settings)
    
    # ==========================================
    # Main UI
    # ==========================================

    def build_ui(self):

        self.main_frame = ctk.CTkScrollableFrame(
            self,
            width=1250,
            height=850
        )

        self.main_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        # ---------------- Header ----------------

        header = ctk.CTkFrame(self.main_frame)
        header.pack(fill="x", padx=20, pady=20)

        title = ctk.CTkLabel(
            header,
            text="FaceFinder AI",
            font=("Arial", 32, "bold")
        )

        title.pack(side="left", padx=20)

        self.settings_button = ctk.CTkButton(
            header,
            text="⚙ Settings",
            width=120,
            command=self.open_settings
        )

        self.settings_button.pack(
            side="right",
            padx=20
        )

        self.history_button = ctk.CTkButton(
            header,
            text="📜 History",
            width=120,
            command=self.open_history
        )

        self.history_button.pack(
            side="right",
            padx=10
        )

        # ---------------- Upload ----------------

        upload_frame = ctk.CTkFrame(self.main_frame)
        upload_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            upload_frame,
            text="Reference Image",
            font=("Arial",18,"bold")
        ).pack(pady=10)

        self.upload_button = ctk.CTkButton(
            upload_frame,
            text="📂 Upload Image",
            command=self.upload_image
        )

        self.upload_button.pack(pady=10)

        self.image_label = ctk.CTkLabel(
            upload_frame,
            text="No image selected"
        )

        self.image_label.pack(pady=10)

        # ---------------- Face Gallery ----------------

        gallery_frame = ctk.CTkFrame(self.main_frame)
        gallery_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            gallery_frame,
            text="Detected Faces",
            font=("Arial",18,"bold")
        ).pack(pady=10)

        self.faces_frame = ctk.CTkFrame(gallery_frame)
        self.faces_frame.pack(fill="x", padx=20, pady=10)

        self.selected_label = ctk.CTkLabel(
            gallery_frame,
            text="Selected Face : None"
        )

        self.selected_label.pack(pady=10)

        # Build remaining sections

        self.build_search_section()
        self.build_status_section()
        self.build_analytics_section()

    # ==========================================
    # Search Controls
    # ==========================================

    def build_search_section(self):

        self.search_frame = ctk.CTkFrame(self.main_frame)
        self.search_frame.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            self.search_frame,
            text="Search",
            font=("Arial", 18, "bold")
        ).pack(pady=10)

        self.video_button = ctk.CTkButton(
            self.search_frame,
            text="🎥 Select Video",
            command=self.start_video_search
        )

        self.video_button.pack(pady=5)
        self.folder_button = ctk.CTkButton(
            self.search_frame,
            text="📁 Search Folder",
            command=self.start_folder_search
        )
        self.folder_button.pack(pady=5)

        self.live_button = ctk.CTkButton(
            self.search_frame,
            text="📷 Live Camera Search",
            command=self.start_live_search
        )
        self.live_button.pack(pady=5)
        self.stop_button = ctk.CTkButton(
            self.search_frame,
            text="⏹ Stop Search",
            fg_color="firebrick",
            hover_color="darkred",
            command=self.stop_search,
            state="disabled"
        )
        self.stop_button.pack(
        pady=5

        )
        self.new_search_button = ctk.CTkButton(
            self.search_frame,
            text="🆕 New Search",
            command=self.new_search
        )

        self.new_search_button.pack(
            pady=5
        )

        # ======================================
                # Horizontal Search Settings
                # ======================================
        
        self.settings_frame = ctk.CTkFrame(self.search_frame)
        self.settings_frame.pack(
                    anchor="center",
                    pady=15
                )
        
        
                # -------- Preset Buttons --------
        
        preset_frame = ctk.CTkFrame(self.settings_frame)
        preset_frame.pack(
            side="left",
            padx=20
        )
        
        ctk.CTkLabel(
            preset_frame,
            text="Preset"
        ).pack()
        
        preset_buttons = ctk.CTkFrame(preset_frame)
        preset_buttons.pack()
        
        for name in ["⚡ Fast", "⚖ Balanced", "🎯 Accurate"]:
            btn = ctk.CTkButton(
                preset_buttons,
                text=name,
                width=100,
                command=lambda x=name: self.preset_changed(x)
            )
        
            btn.pack(
                side="left",
                padx=5
            )
        
        # -------- Similarity --------
        
        similarity_frame = ctk.CTkFrame(self.settings_frame)
        similarity_frame.pack(
            side="left",
            padx=20
        )
    
        ctk.CTkLabel(
            similarity_frame,
            text="Similarity"
        ).pack()
    
        similarity_control = ctk.CTkFrame(similarity_frame)
        similarity_control.pack()
    
        def change_similarity(value):
            current = float(self.similarity_entry.get())
            current += value

            current = max(0.30, min(0.95, current))

            self.similarity_entry.delete(0, "end")
            self.similarity_entry.insert(0, f"{current:.2f}")

        ctk.CTkButton(
            similarity_control,
            text="-",
            width=35,
            command=lambda: change_similarity(-0.05)
        ).pack(side="left")
    
        self.similarity_entry = ctk.CTkEntry(
            similarity_control,
            width=70,
            justify="center"
        )
    
        self.similarity_entry.insert(
            0,
            str(self.settings["threshold"])
        )

        self.similarity_entry.pack(
            side="left",
            padx=5
        )
    
    
        ctk.CTkButton(
            similarity_control,
            text="+",
            width=35,
            command=lambda: change_similarity(0.05)
        ).pack(side="left")
    
    
        # -------- Frame Skip --------
        
        frameskip_frame = ctk.CTkFrame(self.settings_frame)
        frameskip_frame.pack(
            side="left",
            padx=20
        )
        
        ctk.CTkLabel(
            frameskip_frame,
            text="Frame Skip"
        ).pack()
        
        
        frameskip_control = ctk.CTkFrame(frameskip_frame)
        frameskip_control.pack()
    
        def change_frameskip(value):
            current = int(self.frameskip_entry.get())
            current += value
            current = max(1, min(10, current))
            self.frameskip_entry.delete(0, "end")
            self.frameskip_entry.insert(0, str(current))
    
    
        ctk.CTkButton(
            frameskip_control,
            text="-",
            width=35,
            command=lambda: change_frameskip(-1)
        ).pack(side="left")

    
        self.frameskip_entry = ctk.CTkEntry(
            frameskip_control,
            width=70,
            justify="center"
        )
    
        self.frameskip_entry.insert(
            0,
            str(self.settings["frame_skip"])
        )
    
        self.frameskip_entry.pack(
            side="left",
            padx=5
        )
    
    
        ctk.CTkButton(
            frameskip_control,
            text="+",
            width=35,
            command=lambda: change_frameskip(1)
        ).pack(side="left")
        
    def preset_changed(self, choice):

        if "Fast" in choice:
            self.similarity_entry.delete(0, "end")
            self.similarity_entry.insert(0, "0.60")

            self.frameskip_entry.delete(0, "end")
            self.frameskip_entry.insert(0, "8")

        elif "Balanced" in choice:
            self.similarity_entry.delete(0, "end")
            self.similarity_entry.insert(0, "0.70")

            self.frameskip_entry.delete(0, "end")
            self.frameskip_entry.insert(0, "5")

        elif "Accurate" in choice:
            self.similarity_entry.delete(0, "end")
            self.similarity_entry.insert(0, "0.80")

            self.frameskip_entry.delete(0, "end")
            self.frameskip_entry.insert(0, "2")

    def new_search(self):

        if self.search_running:

            self.status_label.configure(
                text=(
                    "Status : Stop the current "
                    "search first"
                )
            )

            return

        self.selected_image = None
        self.original_image = None

        self.detected_faces = []
        self.face_objects = []

        self.selected_face_index = None
        self.selected_face_data = None

        self.image_label.configure(
            text="No image selected"
        )

        self.selected_label.configure(
            text="Selected Face : None"
        )

        for widget in (
            self.faces_frame.winfo_children()
        ):
            widget.destroy()

        self.progress.set(0)

        for key, card in (
            self.analytics_cards.items()
        ):
            card.configure(
                text="-"
            )

        self.status_label.configure(
            text="Status : New Search Ready"
        )

    # ==========================================
    # Stop Search
    # ==========================================

    def stop_search(self):

        if not self.search_running:
            return

        self.stop_requested = True

        self.stop_button.configure(
            state="disabled"
        )

        self.status_label.configure(
            text="Status : Stopping..."
        )
    # ==========================================
    # Status Section
    # ==========================================

    def build_status_section(self):

        self.progress = ctk.CTkProgressBar(
            self.main_frame,
            width=700
        )

        self.progress.pack(pady=15)
        self.progress.set(0)

        self.status_label = ctk.CTkLabel(
            self.main_frame,
            text="Status : Ready",
            font=("Arial", 16)
        )

        self.status_label.pack(pady=5)



    # ==========================================
    # Analytics Dashboard
    # ==========================================

    def build_analytics_section(self):

        analytics_frame = ctk.CTkFrame(self.main_frame)
        analytics_frame.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(
            analytics_frame,
            text="📊 Search Analytics",
            font=("Arial", 24, "bold")
        ).pack(pady=15)

        cards_frame = ctk.CTkFrame(analytics_frame)
        cards_frame.pack(pady=10)

        cards = [
            ("Frames", "total_frames"),
            ("Faces", "faces_detected"),
            ("Matches", "matches_found"),
            ("Best Score", "best_similarity"),
            ("Speed", "processing_speed")
        ]

        self.analytics_cards = {}

        for title, key in cards:

            card = ctk.CTkFrame(
                cards_frame,
                width=165,
                height=100
            )

            card.pack(
                side="left",
                padx=5,
                pady=10
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 14, "bold")
            ).pack(pady=8)

            value = ctk.CTkLabel(
                card,
                text="-",
                font=("Arial", 22, "bold")
            )

            value.pack()

            self.analytics_cards[key] = value

    # ==========================================
    # Upload Image
    # ==========================================

    def upload_image(self):

        path = filedialog.askopenfilename(
            filetypes=[
                ("Images", "*.jpg *.jpeg *.png")
            ]
        )

        if not path:
            return

        self.selected_image = path

        self.image_label.configure(
            text=os.path.basename(path)
        )

        image, faces = detect_faces(path)

        print("Faces returned to GUI:", len(faces))

        self.original_image = image
        self.face_objects = faces

        print("Starting crop...")
        self.detected_faces = crop_faces(image, faces)

        print("Cropped faces:", len(self.detected_faces))

        print("Starting gallery...")
        self.show_faces()

        print("Gallery finished")

        self.status_label.configure(
            text=f"Status : {len(faces)} faces detected"
        )

    # ==========================================
    # Show Face Gallery
    # ==========================================
    def show_faces(self):

        for widget in self.faces_frame.winfo_children():
            widget.destroy()

        self.face_photos = []

        for index, face in enumerate(self.detected_faces):

            if face is None or face.size == 0:
                print(f"Skipping empty face {index}")
                continue

            rgb = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)

            img = Image.fromarray(rgb)
            img.thumbnail((120, 120))

            photo = ctk.CTkImage(
                light_image=img,
                dark_image=img,
                size=(120, 120)
            )

            self.face_photos.append(photo)

            button = ctk.CTkButton(
                self.faces_frame,
                image=photo,
                text=f"Face {index + 1}",
                compound="top",
                width=140,
                height=160,
                command=lambda i=index: self.select_face(i)
            )

            button.pack(
                side="left",
                padx=10,
                pady=10
            )


    # ==========================================
    # Select Face
    # ==========================================

    def select_face(self, index):

        self.selected_face_index = index

        self.selected_face_data = self.face_objects[index]

        self.selected_label.configure(
            text=f"Selected Face : {index+1}"
        )

    # ==========================================
    # Update Analytics
    # ==========================================

    def update_analytics(self, stats):

        data = stats.to_dict()

        self.analytics_cards["total_frames"].configure(
            text=str(data["total_frames"])
        )

        self.analytics_cards["faces_detected"].configure(
            text=str(data["faces_detected"])
        )

        self.analytics_cards["matches_found"].configure(
            text=str(data["matches_found"])
        )

        self.analytics_cards["best_similarity"].configure(
            text=f"{data['best_similarity']:.1%}"
        )

        self.analytics_cards["processing_speed"].configure(
            text=f"{data['processing_speed']:.1f} FPS"
        )

        self.update()

    # ==========================================
    # Start Video Search
    # ==========================================

    def start_video_search(self):
        if self.search_running:
            return

        try:
            threshold = float(self.similarity_entry.get())
            frame_skip = int(self.frameskip_entry.get())
        except ValueError:
            self.status_label.configure(text="Status : Invalid settings")
            return

        if not 0.40 <= threshold <= 0.90:
            self.status_label.configure(
                text="Status : Similarity must be between 0.40 and 0.90"
            )
            return

        if not 1 <= frame_skip <= 30:
            self.status_label.configure(
                text="Status : Frame Skip must be between 1 and 30"
            )
            return

        if self.selected_face_data is None:
            self.status_label.configure(text="Status : Select a face first")
            return

        self.settings["threshold"] = threshold
        self.settings["frame_skip"] = frame_skip
        save_settings(self.settings)

        video_path = filedialog.askopenfilename(
            title="Select Video",
            filetypes=[("Video Files", "*.mp4 *.avi *.mkv *.mov")]
        )

        if not video_path:
            return

        self.search_running = True
        self.stop_requested = False
        self.stop_button.configure(state="normal")
        self.video_button.configure(state="disabled")
        self.folder_button.configure(state="disabled")
        self.live_button.configure(state="disabled")
        self.progress.set(0)
        self.status_label.configure(text="Status : Searching...")

        worker = threading.Thread(
            target=self.video_search_worker,
            args=(video_path,),
            daemon=True
        )
        worker.start()

    def start_folder_search(self):

        if self.search_running:
            return

        try:
            threshold = float(self.similarity_entry.get())
            frame_skip = int(self.frameskip_entry.get())
        except ValueError:
            self.status_label.configure(text="Status : Invalid settings")
            return

        if not 0.40 <= threshold <= 0.90:
            self.status_label.configure(
                text="Status : Similarity must be between 0.40 and 0.90"
            )
            return

        if not 1 <= frame_skip <= 30:
            self.status_label.configure(
                text="Status : Frame Skip must be between 1 and 30"
            )
            return

        if self.selected_face_data is None:
            self.status_label.configure(text="Status : Select a face first")
            return

        self.settings["threshold"] = threshold
        self.settings["frame_skip"] = frame_skip
        save_settings(self.settings)

        folder = filedialog.askdirectory(
            title="Select Folder Containing Videos"
        )
        if not folder:
            return

        video_extensions = (".mp4", ".avi", ".mkv", ".mov")
        video_files = sorted(
            os.path.join(folder, file)
            for file in os.listdir(folder)
            if file.lower().endswith(video_extensions)
        )

        if not video_files:
            self.status_label.configure(text="Status : No videos found")
            return

        print("\nVideos Found:")
        for video in video_files:
            print(video)

        self.search_running = True
        self.stop_requested = False
        self.stop_button.configure(state="normal")
        self.video_button.configure(state="disabled")
        self.folder_button.configure(state="disabled")
        self.live_button.configure(state="disabled")
        self.progress.set(0)
        self.status_label.configure(text=f"Found {len(video_files)} video(s)")

        thread = threading.Thread(
            target=self.folder_search_worker,
            args=(video_files,),
            daemon=True
        )
        thread.start()

    # ==========================================
    # Background Search Worker
    # ==========================================

    def video_search_worker(self, video_path):
        try:
            matches, stats, cancelled = search_video(
                video_path,
                self.selected_face_data,
                self,
                self.settings
            )

            self.after(
                0,
                lambda m=matches, s=stats, c=cancelled: self.search_worker_finished(
                    m,
                    s,
                    c
                )
            )

        except Exception as e:
            import traceback
            traceback.print_exc()

            self.after(
                0,
                lambda msg=str(e): self.search_error(msg)
            )

    def folder_search_worker(self, video_files):
        try:
            matches, stats, cancelled = search_folder(
                video_files,
                self.selected_face_data,
                self,
                self.settings
            )

            self.after(
                0,
                lambda m=matches, s=stats, c=cancelled: self.search_worker_finished(
                    m,
                    s,
                    c
                )
            )

        except Exception as e:
            import traceback
            traceback.print_exc()

            self.after(
                0,
                lambda msg=str(e): self.search_error(msg)
            )

    def search_error(self, message):
        self.search_running = False

        self.stop_button.configure(state="disabled")
        self.video_button.configure(state="normal")
        self.folder_button.configure(state="normal")
        self.live_button.configure(state="normal")
        self.status_label.configure(text=f"Error : {message}")

    def search_worker_finished(self, matches, stats, cancelled):
        self.search_running = False

        self.stop_button.configure(state="disabled")
        self.video_button.configure(state="normal")
        self.folder_button.configure(state="normal")
        self.live_button.configure(state="normal")
        self.stop_requested = False

        if cancelled:
            self.progress.set(0)
            self.status_label.configure(text="Status : Search Cancelled")
            return

        if stats is not None:
            self.update_analytics(stats)

        self.progress.set(1)

        if matches:
            self.status_label.configure(text="Status : Search Completed ✅")
        else:
            self.status_label.configure(text="Status : No matches found")

        if stats is not None:
            SummaryWindow(self, stats)

        if matches:
            ResultWindow(self, matches)

    # ==========================================
    # Search Finished
    # ==========================================

    def search_finished(self, matches, stats):
        self.search_running = False

        self.stop_button.configure(state="disabled")

        if stats is not None:
            self.update_analytics(stats)

        self.progress.set(1)

        self.status_label.configure(text="Status : Search Completed ✅")

        if stats is not None:
            SummaryWindow(self, stats)

        if matches:
            ResultWindow(self, matches)
        else:
            self.status_label.configure(text="No matches found.")

    # ==========================================
    # Start Live Search
    # ==========================================

    def start_live_search(self):

        if self.search_running:
            return

        try:
            threshold = float(
                self.similarity_entry.get()
            )

            frame_skip = int(
                self.frameskip_entry.get()
            )

        except ValueError:
            self.status_label.configure(
                text="Status : Invalid settings"
            )
            return

        if not 0.40 <= threshold <= 0.90:
            self.status_label.configure(
                text=(
                    "Status : Similarity must be "
                    "between 0.40 and 0.90"
                )
            )
            return

        if not 1 <= frame_skip <= 30:
            self.status_label.configure(
                text=(
                    "Status : Frame Skip must be "
                    "between 1 and 30"
                )
            )
            return

        if self.selected_face_data is None:

            self.status_label.configure(
                text="Status : Select a face first"
            )

            return

        self.settings["threshold"] = threshold
        self.settings["frame_skip"] = frame_skip

        save_settings(self.settings)

        self.search_running = True
        self.stop_requested = False

        self.stop_button.configure(
            state="normal"
        )

        self.video_button.configure(
            state="disabled"
        )

        self.folder_button.configure(
            state="disabled"
        )

        self.live_button.configure(
            state="disabled"
        )

        self.status_label.configure(
            text="Status : Starting Live Search..."
        )

        thread = threading.Thread(
            target=self.live_search_worker,
            daemon=True
        )

        thread.start()


    def live_search_worker(self):

        try:

            search_live(
                self.selected_face_data,
                threshold=float(
                    self.settings["threshold"]
                )
            )

            self.after(
                0,
                self.live_search_finished
            )

        except Exception as e:

            import traceback
            traceback.print_exc()

            self.after(
                0,
                lambda msg=str(e):
                self.search_error(msg)
            )

    def live_search_finished(self):

        self.search_running = False
        self.stop_requested = False

        self.stop_button.configure(
            state="disabled"
        )

        self.video_button.configure(
            state="normal"
        )

        self.folder_button.configure(
            state="normal"
        )

        self.live_button.configure(
            state="normal"
        )

        self.status_label.configure(
        text="Status : Live Search Completed ✅"
    )


# ==========================================
# Application Start
# ==========================================

if __name__ == "__main__":

    print("upload_image exists:",
          hasattr(FaceFinderGUI, "upload_image"))

    app = FaceFinderGUI()

    app.mainloop()