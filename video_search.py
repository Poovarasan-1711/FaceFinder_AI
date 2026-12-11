import os
import time
import cv2
import json

from detector import detect_faces_from_frame, compare_faces
from report import ReportGenerator
from analytics import SearchStatistics
from history import SearchHistory


def update_gui(gui, func):
    try:
        gui.after(0, func)
    except Exception:
        pass


def search_video(
    video_path,
    reference_face,
    gui,
    settings=None,
):
    if settings is None:
        settings = {
            "threshold": 0.70,
            "frame_skip":8,
            "det_size": "512",
        }

    threshold = float(settings.get("threshold", 0.70))
    frame_skip = max(1, int(settings.get("frame_skip", 5)))

    print("\nSearching...")
    print("Video :", video_path)
    print("Threshold :", threshold)
    print("Frame Skip :", frame_skip)

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        raise RuntimeError(f"Unable to open video:\n{video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 30.0

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    os.makedirs("results/captures", exist_ok=True)
    os.makedirs("results/session", exist_ok=True)
    os.makedirs("results/reports", exist_ok=True)

    report = ReportGenerator()
    stats = SearchStatistics()

    stats.set_total_frames(total_frames)

    matches = []

    session_file = os.path.join(
        "results",
        "session",
        "last_search.json"
    )

    # ------------------------------------------
    # Always start a fresh search
    # ------------------------------------------

    if os.path.exists(session_file):
        try:
            os.remove(session_file)
        except Exception:
            pass

    start_time = time.time()

    frame_number = 0
    last_saved_frame = 0
    last_gui_update = 0

    duplicate_time_gap = 2.0

    current_window_start = None
    current_best_match = None

    cancelled = False

    # ------------------------------------------
    # Helper: save match
    # ------------------------------------------

    def save_current_match():
        nonlocal current_best_match
        nonlocal current_window_start

        if current_best_match is None:
            return

        match_id = len(matches) + 1

        filename = (
            f"match_{current_best_match['frame_number']}.jpg"
        )

        save_path = os.path.join(
            "results",
            "captures",
            filename
        )

        cv2.imwrite(
            save_path,
            current_best_match["frame"]
        )

        current_time = current_best_match["time"]

        minutes = int(current_time // 60)
        seconds = int(current_time % 60)

        timestamp = (
            f"{minutes:02d}:"
            f"{seconds:02d}"
        )

        similarity = float(
            current_best_match["similarity"]
        )

        match = {
            "id": match_id,
            "time": timestamp,
            "seconds": float(current_time),
            "video": video_path,
            "similarity": similarity,
            "image": filename,
        }

        matches.append(match)

        report.add_match(
            timestamp,
            similarity,
            filename
        )

        stats.add_match(similarity)

        print(
            f"[MATCH] {timestamp} | "
            f"Similarity : {similarity:.3f}"
        )

        current_best_match = None
        current_window_start = None

    # ------------------------------------------
    # Search
    # ------------------------------------------

    try:

        while True:

            ret, frame = cap.read()

            if not ret:
                break

            if getattr(gui, "stop_requested", False):
                cancelled = True
                break

            frame_number += 1

            # ----------------------------------
            # Save progress periodically
            # ----------------------------------

            if frame_number - last_saved_frame >= 100:

                try:
                    with open(session_file, "w") as f:
                        json.dump(
                            {
                                "video": video_path,
                                "frame": frame_number
                            },
                            f,
                            indent=4
                        )

                    last_saved_frame = frame_number

                except Exception:
                    pass

            # ----------------------------------
            # Frame skip
            # ----------------------------------

            if frame_number % frame_skip != 0:
                continue

            stats.add_scanned_frame()

            progress = (
                frame_number / total_frames
                if total_frames > 0
                else 0
            )

            # ----------------------------------
            # GUI update
            # ----------------------------------

            now = time.time()

            if now - last_gui_update >= 0.5:

                update_gui(
                    gui,
                    lambda p=progress:
                    gui.progress.set(p)
                )

                update_gui(
                    gui,
                    lambda f=frame_number:
                    gui.status_label.configure(
                        text=(
                            f"Scanning Frame "
                            f"{f}/{total_frames}"
                        )
                    )
                )

                update_gui(
                    gui,
                    lambda s=stats:
                    gui.update_analytics(s)
                )

                last_gui_update = now

            # ----------------------------------
            # Detection
            # ----------------------------------

            try:
                _, faces = detect_faces_from_frame(frame)

            except Exception as e:
                print("Detection error:", e)
                continue

            if not faces:
                continue

            stats.add_detected_faces(len(faces))

            # ----------------------------------
            # Compare every detected face
            # ----------------------------------

            frame_match = False
            frame_best_similarity = -1.0

            for face in faces:

                matched, similarity = compare_faces(
                    reference_face,
                    face,
                    threshold=threshold
                )

                if matched:

                    frame_match = True

                    if similarity > frame_best_similarity:
                        frame_best_similarity = similarity

            # ----------------------------------
            # No match
            # ----------------------------------

            if not frame_match:
                continue

            current_time = frame_number / fps

            # ----------------------------------
            # First match
            # ----------------------------------

            if current_window_start is None:

                current_window_start = current_time

                current_best_match = {
                    "frame": frame.copy(),
                    "frame_number": frame_number,
                    "time": current_time,
                    "similarity": frame_best_similarity,
                }

                continue

            # ----------------------------------
            # Same duplicate window
            # ----------------------------------

            if (
                current_time - current_window_start
                <= duplicate_time_gap
            ):

                if (
                    frame_best_similarity
                    > current_best_match["similarity"]
                ):

                    current_best_match = {
                        "frame": frame.copy(),
                        "frame_number": frame_number,
                        "time": current_time,
                        "similarity": frame_best_similarity,
                    }

            # ----------------------------------
            # New match window
            # ----------------------------------

            else:

                save_current_match()

                current_window_start = current_time

                current_best_match = {
                    "frame": frame.copy(),
                    "frame_number": frame_number,
                    "time": current_time,
                    "similarity": frame_best_similarity,
                }

    finally:
        cap.release()

    # ------------------------------------------
    # If cancelled, DO NOT save pending match
    # ------------------------------------------

    if cancelled:

        print("\nSearch cancelled.")

        if os.path.exists(session_file):
            try:
                os.remove(session_file)
            except Exception:
                pass

        update_gui(
            gui,
            lambda: gui.progress.set(0)
        )

        update_gui(
            gui,
            lambda: gui.status_label.configure(
                text="Status : Search Cancelled"
            )
        )

        return [], stats, True

    # ------------------------------------------
    # Save final pending match
    # ------------------------------------------

    save_current_match()

    elapsed_time = time.time() - start_time

    stats.finish(elapsed_time)

    # ------------------------------------------
    # Save report
    # ------------------------------------------

    report.save()

    if os.path.exists(session_file):
        try:
            os.remove(session_file)
        except Exception:
            pass

    matches.sort(
        key=lambda x: x["similarity"],
        reverse=True
    )

    update_gui(
        gui,
        lambda: gui.progress.set(1)
    )

    update_gui(
        gui,
        lambda: gui.status_label.configure(
            text="Status : Search Completed ✅"
        )
    )

    stats.summary()

    print("\nTop Match:")

    if matches:

        print(
            f"Similarity : "
            f"{matches[0]['similarity']:.3f}"
        )

        print(
            f"Timestamp : "
            f"{matches[0]['time']}"
        )

    else:
        print("No matches found.")

    print("\nSearch Finished Successfully.\n")

    # ------------------------------------------
    # Save history
    # ------------------------------------------

    history = SearchHistory()

    history.add_search(
        video_name=os.path.basename(video_path),
        total_matches=len(matches),
        best_similarity=float(stats.best_similarity),
        processing_time=float(stats.processing_time),
        report_path=os.path.join(
            "results",
            "reports",
            "report.html"
        ),
        capture_folder=os.path.join(
            "results",
            "captures"
        )
    )

    return matches, stats, False


# ==========================================================
# FOLDER SEARCH
# ==========================================================

def search_folder(
    video_files,
    reference_face,
    gui,
    settings
):

    all_matches = []
    final_stats = None

    total_videos = len(video_files)

    for index, video in enumerate(
        video_files,
        start=1
    ):

        if getattr(gui, "stop_requested", False):
            break

        update_gui(
            gui,
            lambda i=index, v=video:
            gui.status_label.configure(
                text=(
                    f"Searching Video "
                    f"{i}/{total_videos}\n"
                    f"{os.path.basename(v)}"
                )
            )
        )

        update_gui(
            gui,
            lambda i=index:
            gui.progress.set(
                (i - 1) / total_videos
            )
        )

        matches, stats, cancelled = search_video(
            video,
            reference_face,
            gui,
            settings
        )

        all_matches.extend(matches)

        if stats is not None:
            final_stats = stats

        if cancelled:
            return all_matches, final_stats, True

        # Folder progress
        update_gui(
            gui,
            lambda i=index:
            gui.progress.set(
                i / total_videos
            )
        )

    all_matches.sort(
        key=lambda x: x["similarity"],
        reverse=True
    )

    update_gui(
        gui,
        lambda: gui.progress.set(1)
    )

    update_gui(
        gui,
        lambda: gui.status_label.configure(
            text="Status : Folder Search Completed ✅"
        )
    )

    return all_matches, final_stats, False