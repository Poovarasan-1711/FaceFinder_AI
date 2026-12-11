import os
import json
import csv
from datetime import datetime


BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

RESULTS_DIR = os.path.join(
    BASE_DIR,
    "results"
)

HISTORY_FILE = os.path.join(
    RESULTS_DIR,
    "history.json"
)


class SearchHistory:

    def __init__(self):

        os.makedirs(
            RESULTS_DIR,
            exist_ok=True
        )

        self.history = []

        self.load_history()


    # ==========================================
    # Load
    # ==========================================

    def load_history(self):

        if not os.path.exists(HISTORY_FILE):

            self.history = []

            self.save_history()

            return

        try:

            with open(
                HISTORY_FILE,
                "r",
                encoding="utf-8"
            ) as file:

                data = json.load(file)

            if isinstance(data, list):
                self.history = data
            else:
                self.history = []

        except Exception as e:

            print("History load error:", e)

            self.history = []


    # ==========================================
    # Save
    # ==========================================

    def save_history(self):

        os.makedirs(
            RESULTS_DIR,
            exist_ok=True
        )

        with open(
            HISTORY_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                self.history,
                file,
                indent=4
            )


    # ==========================================
    # Count
    # ==========================================

    def total_searches(self):

        return len(self.history)


    # ==========================================
    # Get
    # ==========================================

    def get_history(self):

        return self.history


    # ==========================================
    # Add Search
    # ==========================================

    def add_search(
        self,
        video_name,
        total_matches,
        best_similarity,
        processing_time,
        report_path,
        capture_folder
    ):

        entry = {

            "id": len(self.history) + 1,

            "date": datetime.now().strftime(
                "%d-%m-%Y %H:%M:%S"
            ),

            "video": video_name,

            "matches": int(total_matches),

            "best_similarity": round(
                float(best_similarity),
                3
            ),

            "processing_time": round(
                float(processing_time),
                2
            ),

            "report": os.path.abspath(
                report_path
            ),

            "captures": os.path.abspath(
                capture_folder
            )
        }

        self.history.append(entry)

        self.save_history()


    # ==========================================
    # Delete
    # ==========================================

    def delete_search(self, search_id):

        self.history = [
            item
            for item in self.history
            if item["id"] != search_id
        ]

        for index, item in enumerate(
            self.history,
            start=1
        ):

            item["id"] = index

        self.save_history()


    # ==========================================
    # Clear
    # ==========================================

    def clear_history(self):

        self.history = []

        self.save_history()


    # ==========================================
    # Get Search
    # ==========================================

    def get_search(self, search_id):

        for item in self.history:

            if item["id"] == search_id:
                return item

        return None


    # ==========================================
    # Sorting
    # ==========================================

    def sort_newest(self):

        self.history.sort(
            key=lambda x: x["id"],
            reverse=True
        )


    def sort_oldest(self):

        self.history.sort(
            key=lambda x: x["id"]
        )


    # ==========================================
    # Export CSV
    # ==========================================

    def export_csv(self):

        reports_dir = os.path.join(
            RESULTS_DIR,
            "reports"
        )

        os.makedirs(
            reports_dir,
            exist_ok=True
        )

        csv_path = os.path.join(
            reports_dir,
            "search_history.csv"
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
                "Date",
                "Video",
                "Matches",
                "Best Similarity",
                "Processing Time",
                "Report",
                "Captures"
            ])

            for item in self.history:

                writer.writerow([
                    item.get("id", ""),
                    item.get("date", ""),
                    item.get("video", ""),
                    item.get("matches", 0),
                    item.get("best_similarity", 0),
                    item.get("processing_time", 0),
                    item.get("report", ""),
                    item.get("captures", "")
                ])

        print(
            f"History CSV exported: {csv_path}"
        )

        return csv_path


if __name__ == "__main__":

    history = SearchHistory()

    print(
        "Total Searches:",
        history.total_searches()
    )