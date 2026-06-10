# ☁️ CloudShare: The File Sharing App

CloudShare is a premium, privacy-focused file sharing application designed for seamless cross-device synchronization without the need for traditional user accounts. It features a modern UI with Apple-inspired liquid glassmorphism, bidirectional sync, and secure obfuscated sharing.

---

## ✨ Key Features

### 1. Zero-Signup Device Sync (The PIN System)
*   **Unique Device Identity:** Every browser session is assigned a unique 6-character alphanumeric **Device PIN**.
*   **Bidirectional Sync:** Link multiple devices (e.g., Laptop and Phone) by entering a PIN. Once linked, devices share a "Web of Trust" where uploads and deletions are instantly reflected on all synced dashboards.
*   **Privacy by Default:** Users on the same network cannot see each other's files unless they have explicitly synced via PIN.

### 2.Liquid Glass UI
*   **Apple-Style Glassmorphism:** High-saturation backdrop blur (40px) with inner rim lighting for a "wet" liquid glass effect.
*   **Dual Mode:** Sophisticated Dark Mode (Slate-Black Gradient) and a clean, professional Light Mode.
*   **Persistent Theme:** User theme preference is saved in `localStorage`.
*   **Responsive Design:** Fully optimized for mobile, tablet, and desktop viewing.

### 3. Advanced File Management
*   **Drag-and-Drop:** A professional upload drop-zone with instant triggers and visual feedback.
*   **Real-time Progress:** AJAX-based (XHR) upload tracking with a shimmering progress bar.
*   **Auto-Expiration:** To maintain storage efficiency, files are automatically deleted 24 hours after upload.
*   **Smart Icons:** Dynamic file-type detection (🖼️ for images, 📕 for PDFs, 🎥 for videos, etc.).

### 4. Security & Privacy
*   **Obfuscated Links:** Files are shared via a unique 12-character `share_id` (UUID), hiding the original filename from the URL.
*   **Safe Filenames:** Integration with `werkzeug.utils.secure_filename` to prevent path traversal attacks.
*   **Collision Handling:** Automatically renames duplicate filenames (e.g., `doc_1.pdf`) to prevent overwriting.

---

## 🛠️ System Architecture

### Backend (Python/Flask)
-   **Flask:** Lightweight WSGI web application framework.
-   **SQLite:** Serverless database for managing file records and sync links.
-   **Session Management:** Uses Flask sessions with a secret key for Device PIN persistence.
-   **Cleanup Routine:** A background check runs on every home page visit to purge files past their `expires_at` timestamp.

### Database Schema
1.  **`files` Table:**
    -   `id`: Primary Key
    -   `filename`: Securely stored name
    -   `size`: File size in bytes
    -   `upload_time`: Readable timestamp
    -   `share_id`: Unique obfuscated link ID
    -   `device_id`: Owner's Device PIN
    -   `expires_at`: Auto-deletion timestamp
2.  **`sync_links` Table:**
    -   `device_a` / `device_b`: Pairwise trust relationship between devices.

### Frontend (HTML/CSS/JS)
-   **Jinja2:** Server-side templating for dynamic file lists and device badges.
-   **CSS Variables:** Centralized theme management for instant Dark/Light mode switching.
-   **AJAX (Vanilla JS):** Handles non-blocking file uploads and progress bar updates.
-   **Clipboard API:** One-click copying for Share Links and Device PINs.

---

## 🚀 Getting Started

### Prerequisites
-   Python 3.x
-   Flask (`pip install flask`)

### Installation
1.  Clone the repository or download the files.
2.  Navigate to the project directory:
    ```bash
    cd FileSharingApp
    ```
3.  Run the application:
    ```bash
    python app.py
    ```
4.  Access the app locally at `http://localhost:5000`.

### Cross-Device Access (Same WiFi)
To access CloudShare on your phone:
1.  Find your laptop's local IP (Run `ipconfig` and look for IPv4 Address).
2.  Open your phone's browser and go to `http://YOUR_IP:5000`.
3.  Enter your laptop's **Device PIN** into the phone's Sync Center to merge dashboards.

---

## 📂 Project Structure
```text
FileSharingApp/
├── app.py              # Backend logic, DB init, and routes
├── database.db         # SQLite Database (Auto-generated)
├── static/
│   ├── script.js       # UI logic, Sync, and AJAX Uploads
│   └── style.css       # Liquid Glassmorphism and Theme vars
├── templates/
│   ├── index.html      # Main Dashboard
│   └── upload.html     # Drag-and-Drop Upload Page
└── uploads/            # Directory for physical file storage
```

---

## 📝 Skills Demonstrated
-   Database migrations and relational linking.
-   Asynchronous file handling and progress tracking.
-   Advanced CSS (Glassmorphism, Flexbox Grid, Transitions).
-   Privacy-focused session management.
-   Security best practices for file systems.
