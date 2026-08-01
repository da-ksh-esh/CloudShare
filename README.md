# ☁️ CloudShare: Modern File Sharing Application

> A privacy-focused, cross-device file sharing application built with Python/Flask, SQLite, Docker, and Apple-inspired Liquid Glassmorphism UI.

🔗 **Live Demo:** [Deploy your app on Render to insert live link here]

---

## ✨ Key Features

### 1. Zero-Signup Device Sync (The PIN System)
* **Unique Device Identity:** Every browser session is automatically assigned a unique 6-character alphanumeric **Device PIN**.
* **Bidirectional Sync:** Link multiple devices (e.g. Laptop and Mobile) by entering a PIN. Once linked, devices share a unified dashboard where uploaded files are instantly visible across all linked devices.
* **Privacy by Default:** Users on the same network cannot see each other's files unless explicitly synced via PIN.

### 2. Liquid Glass UI & Design System
* **Apple-Style Glassmorphism:** High-saturation backdrop blur (40px) with inner rim lighting for a sleek liquid glass effect.
* **Dual Theme Mode:** Seamless Dark Mode and Light Mode with persistent preference saved in `localStorage`.
* **Responsive Layout:** Optimized flexbox layout ensures clean action button alignment and table navigation on mobile and desktop.

### 3. File Management & Asynchronous Uploads
* **Drag-and-Drop Dropzone:** Intuitive upload zone with real-time UI selection feedback.
* **AJAX (XHR) Progress Tracking:** Non-blocking file upload with a shimmering progress bar.
* **Auto-Expiration (24 Hours):** Automatic background cleanup purges files 24 hours after upload.
* **Unicode & Special Character Handling:** Safe handling for international/unicode filenames while preserving original file extensions.

### 4. Security & Compatibility
* **Obfuscated Share Links:** Direct share URLs use unique 12-character UUID share IDs (`/download/<share_id>`) to hide internal filenames.
* **Path Traversal Protection:** Integrated with `werkzeug.utils.secure_filename` and conflict-free filename collision handling.
* **Cross-Context Clipboard Support:** Automatic fallback mechanism for Clipboard API on HTTP non-secure local network IP connections.

---

## 🛠️ Tech Stack & Architecture

- **Backend:** Python 3, Flask, Gunicorn
- **Database:** SQLite (Relational database with schema auto-migrations)
- **Frontend:** HTML5, Vanilla CSS3 (Custom Design System), JavaScript (ES6+ AJAX)
- **Containerization & Deployment:** Docker, Docker Compose, Render, Procfile

---

## 🚀 Getting Started

### Local Setup (Standard Python)
1. Clone the repository:
   ```bash
   git clone https://github.com/YOUR_USERNAME/CloudShare.git
   cd CloudShare
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Open your browser at `http://localhost:5000`.

### Local Setup (With Docker & Docker Compose)
Run the application in a container with a single command:
```bash
docker-compose up --build
```
Access the application at `http://localhost:5000`.

---

## 📂 Project Structure

```text
FileSharingApp/
├── app.py              # Flask application routes, DB init, and cleanup logic
├── database.db         # SQLite database (Auto-generated)
├── requirements.txt    # Python dependencies
├── Procfile            # Deployment process file for Gunicorn
├── Dockerfile          # Container build specification
├── docker-compose.yml  # Docker service configuration
├── README.md           # Project documentation
├── static/
│   ├── script.js       # UI interactions, AJAX upload, and clipboard fallback
│   └── style.css       # Design tokens, theme variables, and responsive layout
├── templates/
│   ├── index.html      # Main Dashboard template
│   └── upload.html     # Drag-and-drop upload page template
└── uploads/            # File storage directory
```

---

## 📝 Resume Summary Points
- Built a full-stack file-sharing platform in Python/Flask with SQLite relational database indexing.
- Implemented real-time asynchronous file uploads using Vanilla JS (XHR) with progress tracking.
- Created a responsive Glassmorphism design system supporting dynamic dark/light themes and HTTP/HTTPS clipboard fallback APIs.
- Containerized the application using Docker and Docker Compose for seamless cloud deployment.
