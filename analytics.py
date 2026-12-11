class SearchStatistics:

    def __init__(self):

        self.reset()

    # ==========================================
    # Reset Statistics
    # ==========================================

    def reset(self):

        self.total_frames = 0

        self.frames_scanned = 0

        self.faces_detected = 0

        self.matches_found = 0

        self.best_similarity = 0.0

        self.processing_time = 0.0

        self.processing_speed = 0.0

    # ==========================================
    # Set Video Information
    # ==========================================

    def set_total_frames(self, total_frames):

        self.total_frames = total_frames

    # ==========================================
    # Frame Processed
    # ==========================================

    def add_scanned_frame(self):

        self.frames_scanned += 1

    # ==========================================
    # Faces Detected
    # ==========================================

    def add_detected_faces(self, count):

        self.faces_detected += count

    # ==========================================
    # Match Found
    # ==========================================

    def add_match(self, similarity):

        self.matches_found += 1

        if similarity > self.best_similarity:

            self.best_similarity = similarity

    # ==========================================
    # Processing Statistics
    # ==========================================

    def finish(self, elapsed_time):

        self.processing_time = elapsed_time

        if elapsed_time > 0:

            self.processing_speed = (
                self.frames_scanned / elapsed_time
            )

        else:

            self.processing_speed = 0.0

    # ==========================================
    # Convert Statistics to Dictionary
    # ==========================================

    def to_dict(self):

        return {

            "total_frames": self.total_frames,

            "frames_scanned": self.frames_scanned,

            "faces_detected": self.faces_detected,

            "matches_found": self.matches_found,

            "best_similarity": round(
                self.best_similarity,
                3
            ),

            "processing_time": round(
                self.processing_time,
                2
            ),

            "processing_speed": round(
                self.processing_speed,
                2
            )

        }

    # ==========================================
    # Terminal Summary
    # ==========================================

    def summary(self):

        print("\n" + "=" * 60)
        print("            SEARCH ANALYTICS")
        print("=" * 60)
        print(f"Total Frames     : {self.total_frames}")
        print(f"Frames Scanned   : {self.frames_scanned}")
        print(f"Faces Detected   : {self.faces_detected}")
        print(f"Matches Found    : {self.matches_found}")
        print(f"Best Similarity  : {self.best_similarity:.3f}")
        print(f"Processing Time  : {self.processing_time:.2f} sec")
        print(f"Processing Speed : {self.processing_speed:.2f} FPS")
        print("=" * 60)

    # ==========================================
    # GUI Formatted Statistics
    # ==========================================

    def formatted(self):

        return (
            f"Total Frames      : {self.total_frames}\n"
            f"Frames Scanned    : {self.frames_scanned}\n"
            f"Faces Detected    : {self.faces_detected}\n"
            f"Matches Found     : {self.matches_found}\n"
            f"Best Similarity   : {self.best_similarity:.3f}\n"
            f"Processing Time   : {self.processing_time:.2f} sec\n"
            f"Processing Speed  : {self.processing_speed:.2f} FPS"
        )
    
