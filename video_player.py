import customtkinter as ctk
import cv2
import os
from PIL import Image


class VideoPlayer(ctk.CTkToplevel):

    def __init__(self, parent, video_path, matches=None):

        super().__init__(parent)

        self.parent = parent
        self.video_path = video_path
        self.matches = matches if matches else []

        self.title("FaceFinder Video Player")
        self.geometry("1100x750")
        self.resizable(True, True)


        # Video variables

        self.cap = None
        self.running = False

        self.current_frame = 0
        self.total_frames = 0

        self.fps = 30

        self.current_image = None


        # Match variables

        self.current_match_index = 0


        self.load_video()

        self.create_widgets()


        if self.matches:
            self.jump_to_match(0)


        self.show_frame()


        self.bind(
            "<space>",
            self.toggle_play
        )

        self.bind(
            "<Escape>",
            lambda e:self.close_player()
        )


        self.protocol(
            "WM_DELETE_WINDOW",
            self.close_player
        )



    # ===============================
    # LOAD VIDEO
    # ===============================

    def load_video(self):

        if not os.path.exists(self.video_path):

            raise FileNotFoundError(
                self.video_path
            )


        self.cap = cv2.VideoCapture(
            self.video_path
        )


        if not self.cap.isOpened():

            raise Exception(
                "Cannot open video"
            )


        self.total_frames = int(
            self.cap.get(
                cv2.CAP_PROP_FRAME_COUNT
            )
        )


        self.fps = self.cap.get(
            cv2.CAP_PROP_FPS
        )


        if self.fps <= 0:

            self.fps = 30




    # ===============================
    # CREATE UI
    # ===============================

    def create_widgets(self):


        self.grid_columnconfigure(
            0,
            weight=1
        )


        self.video_frame = ctk.CTkFrame(
            self
        )


        self.video_frame.pack(
            expand=True,
            fill="both",
            padx=20,
            pady=20
        )


        self.video_label = ctk.CTkLabel(
            self.video_frame,
            text=""
        )


        self.video_label.pack(
            expand=True
        )



        self.controls = ctk.CTkFrame(
            self
        )


        self.controls.pack(
            fill="x",
            padx=20,
            pady=10
        )



        self.play_button = ctk.CTkButton(
            self.controls,
            text="▶ Play",
            command=self.toggle_play
        )


        self.play_button.grid(
            row=0,
            column=0,
            padx=10
        )



        self.seek_slider = ctk.CTkSlider(
            self.controls,
            from_=0,
            to=max(
                self.total_frames,
                1
            ),
            command=self.seek_video
        )


        self.seek_slider.grid(
            row=0,
            column=1,
            padx=10,
            sticky="ew"
        )



        self.time_label = ctk.CTkLabel(
            self.controls,
            text="00:00 / 00:00"
        )


        self.time_label.grid(
            row=0,
            column=2,
            padx=10
        )


        self.match_info = ctk.CTkLabel(
            self,
            text="No match",
            font=("Arial",16)
        )


        self.match_info.pack(
            pady=5
        )


        self.add_match_controls()

        self.keyboard_controls()

    # ===============================
    # DISPLAY CURRENT FRAME
    # ===============================

    def show_frame(self):

        if self.cap is None:
            return


        self.cap.set(
            cv2.CAP_PROP_POS_FRAMES,
            self.current_frame
        )


        ret, frame = self.cap.read()


        if not ret:
            return


        frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )


        image = Image.fromarray(
            frame
        )


        image.thumbnail(
            (
                900,
                600
            )
        )


        self.current_image = ctk.CTkImage(
            light_image=image,
            dark_image=image,
            size=image.size
        )


        self.video_label.configure(
            image=self.current_image
        )


        self.update_time_display()



    # ===============================
    # TIME DISPLAY
    # ===============================

    def update_time_display(self):

        current_seconds = (
            self.current_frame /
            self.fps
        )


        total_seconds = (
            self.total_frames /
            self.fps
        )


        self.time_label.configure(
            text=
            f"{self.format_time(current_seconds)} / "
            f"{self.format_time(total_seconds)}"
        )



    def format_time(self, seconds):

        minutes = int(
            seconds // 60
        )


        seconds = int(
            seconds % 60
        )


        return f"{minutes:02d}:{seconds:02d}"



    # ===============================
    # PLAY / PAUSE
    # ===============================

    def toggle_play(self, event=None):

        self.running = not self.running


        if self.running:

            self.play_button.configure(
                text="⏸ Pause"
            )

            self.play_video()


        else:

            self.play_button.configure(
                text="▶ Play"
            )



    def play_video(self):

        if not self.running:
            return


        if self.current_frame >= self.total_frames-1:

            self.running = False

            self.play_button.configure(
                text="▶ Play"
            )

            return



        self.current_frame += 1


        self.seek_slider.set(
            self.current_frame
        )


        self.show_frame()


        delay = int(
            1000/self.fps
        )


        self.after(
            delay,
            self.play_video
        )




    # ===============================
    # SEEK VIDEO
    # ===============================

    def seek_video(self,value):

        self.current_frame = int(
            float(value)
        )


        self.show_frame()



    # ===============================
    # FRAME STEP
    # ===============================

    def next_frame(self):

        if self.current_frame < self.total_frames-1:

            self.current_frame += 1

            self.seek_slider.set(
                self.current_frame
            )

            self.show_frame()



    def previous_frame(self):

        if self.current_frame > 0:

            self.current_frame -= 1

            self.seek_slider.set(
                self.current_frame
            )

            self.show_frame()



    # ===============================
    # MATCH JUMP
    # ===============================

    def jump_to_match(self,index):

        if not self.matches:
            return


        if index < 0 or index >= len(self.matches):
            return



        self.current_match_index = index


        match = self.matches[index]


        timestamp = match.get(
            "seconds",
            0
        )


        self.current_frame = int(
            timestamp*self.fps
        )


        self.seek_slider.set(
            self.current_frame
        )


        self.show_frame()


        self.update_match_display()




    def next_match(self):

        if not self.matches:
            return


        if self.current_match_index < len(self.matches)-1:

            self.current_match_index += 1


        self.jump_to_match(
            self.current_match_index
        )




    def previous_match(self):

        if not self.matches:
            return


        if self.current_match_index > 0:

            self.current_match_index -= 1


        self.jump_to_match(
            self.current_match_index
        )



    # ===============================
    # MATCH INFORMATION
    # ===============================

    def update_match_display(self):

        if not self.matches:

            self.match_info.configure(
                text="No matches"
            )

            return



        match = self.matches[
            self.current_match_index
        ]


        self.match_info.configure(
            text=
            f"Match {self.current_match_index+1}/{len(self.matches)}\n"
            f"Time : {match['time']}\n"
            f"Similarity : {match['similarity']:.3f}"
        )

    # ===============================
    # SAVE CURRENT FRAME
    # ===============================

    def save_frame(self):

        if self.cap is None:
            return


        self.cap.set(
            cv2.CAP_PROP_POS_FRAMES,
            self.current_frame
        )


        ret, frame = self.cap.read()


        if not ret:
            return


        filename = (
            f"saved_frame_{self.current_frame}.jpg"
        )


        cv2.imwrite(
            filename,
            frame
        )


        print(
            "Saved:",
            filename
        )



    # ===============================
    # PLAY CURRENT MATCH
    # ===============================

    def play_current_match(self):

        if not self.matches:
            return


        self.jump_to_match(
            self.current_match_index
        )


        if not self.running:

            self.toggle_play()



    # ===============================
    # BUTTONS
    # ===============================

    def add_match_controls(self):


        self.previous_match_button = ctk.CTkButton(
            self.controls,
            text="⏪ Previous Match",
            command=self.previous_match
        )


        self.previous_match_button.grid(
            row=1,
            column=0,
            padx=10,
            pady=10
        )



        self.next_match_button = ctk.CTkButton(
            self.controls,
            text="Next Match ⏩",
            command=self.next_match
        )


        self.next_match_button.grid(
            row=1,
            column=1,
            padx=10,
            pady=10
        )



        self.save_button = ctk.CTkButton(
            self.controls,
            text="💾 Save Frame",
            command=self.save_frame
        )


        self.save_button.grid(
            row=1,
            column=2,
            padx=10,
            pady=10
        )



        self.play_match_button = ctk.CTkButton(
            self.controls,
            text="▶ Play Match",
            command=self.play_current_match
        )


        self.play_match_button.grid(
            row=2,
            column=1,
            padx=10,
            pady=10
        )



        self.stop_button = ctk.CTkButton(
            self.controls,
            text="⏹ Stop",
            command=self.stop_video
        )


        self.stop_button.grid(
            row=2,
            column=0,
            padx=10,
            pady=10
        )



        self.next_frame_button = ctk.CTkButton(
            self.controls,
            text="Next Frame ⏭",
            command=self.next_frame
        )


        self.next_frame_button.grid(
            row=2,
            column=2,
            padx=10,
            pady=10
        )



    # ===============================
    # STOP VIDEO
    # ===============================

    def stop_video(self):

        self.running = False


        self.play_button.configure(
            text="▶ Play"
        )


        self.current_frame = 0


        self.seek_slider.set(
            0
        )


        self.show_frame()




    # ===============================
    # KEYBOARD SHORTCUTS
    # ===============================

    def keyboard_controls(self):

        self.bind(
            "<Right>",
            lambda e:self.next_frame()
        )


        self.bind(
            "<Left>",
            lambda e:self.previous_frame()
        )


        self.bind(
            "s",
            lambda e:self.save_frame()
        )



    # ===============================
    # CLOSE PLAYER
    # ===============================

    def close_player(self):

        self.running = False


        if self.cap:

            self.cap.release()


        self.destroy()
