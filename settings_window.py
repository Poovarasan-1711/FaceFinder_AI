import customtkinter as ctk
import onnxruntime as ort


def detect_hardware():

    try:

        providers = ort.get_available_providers()

        if "CUDAExecutionProvider" in providers:

            return "GPU Found ✅\nUsing CUDA"

        return "GPU Not Available\nUsing CPU"

    except Exception:

        return "Hardware Detection Failed"


class SettingsWindow(ctk.CTkToplevel):

    def __init__(self, parent, settings):

        super().__init__(parent)

        self.title("FaceFinder Settings")
        self.geometry("760x400")
        self.resizable(False, False)

        self.settings = settings

        self.build_ui()


    # ==========================================
    # UI
    # ==========================================

    def build_ui(self):

        ctk.CTkLabel(
            self,
            text="⚙ FaceFinder Settings",
            font=("Arial", 24, "bold")
        ).pack(pady=(20, 15))


        row = ctk.CTkFrame(self)

        row.pack(
            fill="x",
            padx=20,
            pady=10
        )


        # ======================================
        # Preset
        # ======================================

        preset_frame = ctk.CTkFrame(row)

        preset_frame.pack(
            side="left",
            padx=15,
            pady=15
        )

        ctk.CTkLabel(
            preset_frame,
            text="Search Preset",
            font=("Arial", 15, "bold")
        ).pack(pady=(10, 5))


        self.preset_value = ctk.StringVar(
            value=self.settings.get(
                "preset",
                "Balanced"
            )
        )


        self.preset_menu = ctk.CTkOptionMenu(
            preset_frame,
            values=[
                "Fast",
                "Balanced",
                "Accurate"
            ],
            variable=self.preset_value,
            command=self.apply_preset
        )

        self.preset_menu.pack(
            padx=15,
            pady=(0, 10)
        )


        # ======================================
        # Similarity
        # ======================================

        similarity_frame = ctk.CTkFrame(row)

        similarity_frame.pack(
            side="left",
            padx=15,
            pady=15
        )

        ctk.CTkLabel(
            similarity_frame,
            text="Minimum Similarity",
            font=("Arial", 15, "bold")
        ).pack(pady=(10, 5))


        controls = ctk.CTkFrame(
            similarity_frame,
            fg_color="transparent"
        )

        controls.pack(pady=(0, 10))


        self.threshold_value = ctk.DoubleVar(
            value=float(
                self.settings.get(
                    "threshold",
                    0.70
                )
            )
        )


        ctk.CTkButton(
            controls,
            text="-",
            width=35,
            command=self.decrease_threshold
        ).pack(
            side="left",
            padx=5
        )


        self.threshold_label = ctk.CTkLabel(
            controls,
            text=f"{self.threshold_value.get():.2f}",
            width=60,
            font=("Arial", 16, "bold")
        )

        self.threshold_label.pack(
            side="left",
            padx=5
        )


        ctk.CTkButton(
            controls,
            text="+",
            width=35,
            command=self.increase_threshold
        ).pack(
            side="left",
            padx=5
        )


        # ======================================
        # Frame Skip
        # ======================================

        skip_frame = ctk.CTkFrame(row)

        skip_frame.pack(
            side="left",
            padx=15,
            pady=15
        )


        ctk.CTkLabel(
            skip_frame,
            text="Frame Skip",
            font=("Arial", 15, "bold")
        ).pack(pady=(10, 5))


        skip_controls = ctk.CTkFrame(
            skip_frame,
            fg_color="transparent"
        )

        skip_controls.pack(pady=(0, 10))


        self.skip_value = ctk.IntVar(
            value=int(
                self.settings.get(
                    "frame_skip",
                    5
                )
            )
        )


        ctk.CTkButton(
            skip_controls,
            text="-",
            width=35,
            command=self.decrease_skip
        ).pack(
            side="left",
            padx=5
        )


        self.skip_label = ctk.CTkLabel(
            skip_controls,
            text=str(self.skip_value.get()),
            width=50,
            font=("Arial", 16, "bold")
        )

        self.skip_label.pack(
            side="left",
            padx=5
        )


        ctk.CTkButton(
            skip_controls,
            text="+",
            width=35,
            command=self.increase_skip
        ).pack(
            side="left",
            padx=5
        )


        # ======================================
        # Detection Size
        # ======================================

        options = ctk.CTkFrame(self)

        options.pack(
            fill="x",
            padx=20,
            pady=(10, 5)
        )


        size_frame = ctk.CTkFrame(
            options,
            fg_color="transparent"
        )

        size_frame.pack(
            side="left",
            padx=20,
            pady=15,
            expand=True
        )


        ctk.CTkLabel(
            size_frame,
            text="Detection Size",
            font=("Arial", 16, "bold")
        ).pack(pady=(0, 8))


        self.size_value = ctk.StringVar(
            value=str(
                self.settings.get(
                    "det_size",
                    "640"
                )
            )
        )


        ctk.CTkOptionMenu(
            size_frame,
            values=[
                "320",
                "640",
                "1024"
            ],
            variable=self.size_value,
            width=160
        ).pack()


        # ======================================
        # Hardware
        # ======================================

        hardware_frame = ctk.CTkFrame(
            options,
            fg_color="transparent"
        )

        hardware_frame.pack(
            side="right",
            padx=20,
            pady=15,
            expand=True
        )


        ctk.CTkLabel(
            hardware_frame,
            text="Hardware",
            font=("Arial", 16, "bold")
        ).pack(pady=(0, 8))


        ctk.CTkLabel(
            hardware_frame,
            text=detect_hardware(),
            font=("Arial", 14)
        ).pack()


        # ======================================
        # Info
        # ======================================

        info_frame = ctk.CTkFrame(self)

        info_frame.pack(
            fill="x",
            padx=20,
            pady=(5, 15)
        )


        info_text = (
            "Fast      : Similarity 0.55 | Frame Skip 10\n"
            "Balanced : Similarity 0.70 | Frame Skip 5\n"
            "Accurate  : Similarity 0.80 | Frame Skip 2"
        )


        ctk.CTkLabel(
            info_frame,
            text=info_text,
            justify="left",
            font=("Arial", 13)
        ).pack(
            padx=15,
            pady=12,
            anchor="w"
        )


        # ======================================
        # Save
        # ======================================

        ctk.CTkButton(
            self,
            text="💾 Save Settings",
            width=220,
            height=42,
            font=("Arial", 16, "bold"),
            command=self.save_settings
        ).pack(pady=(5, 20))


    # ==========================================
    # Presets
    # ==========================================

    def apply_preset(self, preset):

        if preset == "Fast":

            self.threshold_value.set(0.55)
            self.skip_value.set(10)

        elif preset == "Balanced":

            self.threshold_value.set(0.70)
            self.skip_value.set(5)

        elif preset == "Accurate":

            self.threshold_value.set(0.80)
            self.skip_value.set(2)

        self.refresh_labels()


    # ==========================================
    # Threshold
    # ==========================================

    def increase_threshold(self):

        value = round(
            self.threshold_value.get() + 0.01,
            2
        )

        self.threshold_value.set(
            min(0.90, value)
        )

        self.refresh_labels()


    def decrease_threshold(self):

        value = round(
            self.threshold_value.get() - 0.01,
            2
        )

        self.threshold_value.set(
            max(0.40, value)
        )

        self.refresh_labels()


    # ==========================================
    # Frame Skip
    # ==========================================

    def increase_skip(self):

        value = self.skip_value.get() + 1

        self.skip_value.set(
            min(30, value)
        )

        self.refresh_labels()


    def decrease_skip(self):

        value = self.skip_value.get() - 1

        self.skip_value.set(
            max(1, value)
        )

        self.refresh_labels()


    # ==========================================
    # Refresh
    # ==========================================

    def refresh_labels(self):

        self.threshold_label.configure(
            text=f"{self.threshold_value.get():.2f}"
        )

        self.skip_label.configure(
            text=str(
                self.skip_value.get()
            )
        )


    # ==========================================
    # Save
    # ==========================================

    def save_settings(self):

        self.settings["preset"] = (
            self.preset_value.get()
        )

        self.settings["threshold"] = float(
            self.threshold_value.get()
        )

        self.settings["frame_skip"] = int(
            self.skip_value.get()
        )

        self.settings["det_size"] = (
            self.size_value.get()
        )

        self.destroy()