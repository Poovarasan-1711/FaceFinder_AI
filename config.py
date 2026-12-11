import os
import json


CONFIG_FILE = "config.json"


DEFAULT_SETTINGS = {
    "preset": "Balanced",
    "threshold": 0.70,
    "frame_skip": 5,
    "det_size": "640",
    "theme": "Dark",
}


def load_settings():

    if not os.path.exists(CONFIG_FILE):
        settings = DEFAULT_SETTINGS.copy()
        save_settings(settings)
        return settings

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as file:
            settings = json.load(file)

        for key, value in DEFAULT_SETTINGS.items():
            if key not in settings:
                settings[key] = value

        # Safety validation
        try:
            settings["threshold"] = float(settings["threshold"])
        except Exception:
            settings["threshold"] = DEFAULT_SETTINGS["threshold"]

        settings["threshold"] = max(
            0.40,
            min(0.90, settings["threshold"])
        )

        try:
            settings["frame_skip"] = int(settings["frame_skip"])
        except Exception:
            settings["frame_skip"] = DEFAULT_SETTINGS["frame_skip"]

        settings["frame_skip"] = max(
            1,
            min(30, settings["frame_skip"])
        )

        if str(settings.get("det_size")) not in ["320", "640", "1024"]:
            settings["det_size"] = "640"

        if settings.get("preset") not in [
            "Fast",
            "Balanced",
            "Accurate"
        ]:
            settings["preset"] = "Balanced"

        return settings

    except Exception as e:

        print("Config load error:", e)

        return DEFAULT_SETTINGS.copy()


def save_settings(settings):

    try:

        with open(
            CONFIG_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                settings,
                file,
                indent=4
            )

        print("Settings saved successfully.")

    except Exception as e:

        print(f"Settings save error : {e}")