from fileinput import filename
import os
import cv2
import time

from detector import (
    detect_faces_from_frame,
    compare_faces
)


# =====================================================
# Live Camera Search
# =====================================================

def search_live(reference_face, threshold=0.70):

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():

        print("Unable to open camera.")

        return

    os.makedirs(
        "results/live_matches",
        exist_ok=True
    )

    print("\nStarting Live Search...")
    print("Press Q to Quit.\n")

    match_count = 0
    last_saved_time = 0
    save_delay = 2   # seconds between saved matches

    while True:

        ret, frame = camera.read()

        if not ret:
            break

        try:

            image, faces = detect_faces_from_frame(frame)

        except Exception:

            cv2.imshow(
                "FaceFinder Live",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

            continue

        for face in faces:

            matched, similarity = compare_faces(
                reference_face,
                face,
                threshold=threshold
            )

            x1, y1, x2, y2 = face.bbox.astype(int)

            # ==========================================
            # MATCH FOUND
            # ==========================================

            if matched:

                current_time = time.time()

                if current_time - last_saved_time < save_delay:
                    continue

                last_saved_time = current_time

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 0),
                    3
                )

                cv2.putText(
                    frame,
                    f"MATCH {similarity:.3f}",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2
                )

                filename = f"live_match_{match_count}.jpg"

                save_path = os.path.join(
                    "results",
                    "live_matches",
                    filename
                )

                # Crop only matched face
                face_crop = frame[
                    y1:y2,
                    x1:x2
                ]

                if face_crop.size > 0:

                    cv2.imwrite(
                        save_path,
                        face_crop
                )

                match_count += 1

            # ==========================================
            # NOT MATCHED
            # ==========================================

            else:

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 0, 255),
                    2
                )

                cv2.putText(
                    frame,
                    f"{similarity:.3f}",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2
                )

        # ==========================================
        # Display Match Counter
        # ==========================================

        cv2.putText(
            frame,
            f"Matches Saved : {match_count}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (255, 255, 0),
            2
        )

        cv2.imshow(
            "FaceFinder Live Search",
            frame
        )

        # ==========================================
        # Exit on Q
        # ==========================================

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):

            break

    # ==========================================
    # Cleanup
    # ==========================================

    camera.release()

    cv2.destroyAllWindows()

    print("\n" + "=" * 50)
    print("        LIVE SEARCH COMPLETED")
    print("=" * 50)
    print(f"Total Matches Saved : {match_count}")
    print(f"Saved Folder        : results/live_matches")
    print("=" * 50)

    return match_count

