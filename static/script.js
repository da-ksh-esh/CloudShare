document.addEventListener("DOMContentLoaded", () => {
  const themeToggle = document.getElementById("theme-toggle");
  const currentTheme = localStorage.getItem("theme") || "dark";
  document.documentElement.setAttribute("data-theme", currentTheme);
  if (themeToggle) {
    themeToggle.addEventListener("click", () => {
      let theme = document.documentElement.getAttribute("data-theme");
      let newTheme = theme === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", newTheme);
      localStorage.setItem("theme", newTheme);
    });
  }
  const deleteLinks = document.querySelectorAll(".delete");
  deleteLinks.forEach((link) => {
    link.addEventListener("click", function (event) {
      const confirmDelete = confirm("Are you sure you want to delete this file?");
      if (!confirmDelete) {
        event.preventDefault();
      }
    });
  });
  const dropZone = document.getElementById("drop-zone");
  const fileInput = document.getElementById("file-input");
  if (dropZone && fileInput) {
    ["dragenter", "dragover", "dragleave", "drop"].forEach(eventName => {
      dropZone.addEventListener(eventName, e => {
        e.preventDefault();
        e.stopPropagation();
      }, false);
    });
    ["dragenter", "dragover"].forEach(eventName => {
      dropZone.addEventListener(eventName, () => dropZone.classList.add("dragover"), false);
    });
    ["dragleave", "drop"].forEach(eventName => {
      dropZone.addEventListener(eventName, () => dropZone.classList.remove("dragover"), false);
    });
    dropZone.addEventListener("drop", e => {
      const dt = e.dataTransfer;
      const files = dt.files;
      if (files.length > 0) {
        fileInput.files = files;
        uploadForm.dispatchEvent(new Event("submit"));
      }
    }, false);
  }
  const uploadForm = document.getElementById("upload-form");
  if (uploadForm) {
    uploadForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const fileInput = document.getElementById("file-input");
      if (!fileInput.files[0]) return;
      const formData = new FormData();
      formData.append("file", fileInput.files[0]);
      const xhr = new XMLHttpRequest();
      const progressContainer = document.getElementById("progress-container");
      const progressBar = document.getElementById("progress-bar");
      const progressText = document.getElementById("progress-text");
      const uploadBtn = document.getElementById("upload-btn");
      progressContainer.style.display = "block";
      uploadBtn.disabled = true;
      uploadBtn.style.opacity = "0.5";
      xhr.upload.addEventListener("progress", (e) => {
        if (e.lengthComputable) {
          const percent = Math.round((e.loaded / e.total) * 100);
          progressBar.style.width = percent + "%";
          progressText.innerText = percent + "%";
        }
      });
      xhr.onreadystatechange = () => {
        if (xhr.readyState === XMLHttpRequest.DONE) {
          if (xhr.status === 200) {
            window.location.href = "/";
          } else {
            alert("Upload failed. Please try again.");
            uploadBtn.disabled = false;
            uploadBtn.style.opacity = "1";
            progressContainer.style.display = "none";
          }
        }
      };
      xhr.open("POST", "/upload", true);
      xhr.send(formData);
    });
  }
});
function copyShareLink(btn, shareId) {
  const fullLink = window.location.origin + "/download/" + shareId;
  copyToClipboard(fullLink, btn);
}
function copyToClipboard(text, btn) {
  navigator.clipboard.writeText(text).then(() => {
    const originalText = btn.innerText;
    btn.innerText = "Copied!";
    btn.style.color = "#10b981";
    setTimeout(() => {
      btn.innerText = originalText;
      btn.style.color = "";
    }, 2000);
  }).catch(err => {
    console.error('Failed to copy: ', err);
    alert("Failed to copy. Please try again.");
  });
}
