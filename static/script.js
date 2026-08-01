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
  const uploadForm = document.getElementById("upload-form");

  const updateFileLabel = (file) => {
    if (!dropZone || !file) return;
    const dragText = dropZone.querySelector(".drag-text p");
    if (dragText) {
      dragText.innerHTML = `<strong>Selected:</strong> ${file.name}`;
    }
  };

  if (fileInput) {
    fileInput.addEventListener("change", () => {
      if (fileInput.files && fileInput.files.length > 0) {
        updateFileLabel(fileInput.files[0]);
      }
    });
  }

  if (dropZone && fileInput && uploadForm) {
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
      if (files && files.length > 0) {
        fileInput.files = files;
        updateFileLabel(files[0]);
        uploadForm.dispatchEvent(new Event("submit", { cancelable: true }));
      }
    }, false);
  }

  if (uploadForm) {
    uploadForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const input = document.getElementById("file-input");
      if (!input || !input.files || !input.files[0]) return;

      const formData = new FormData();
      formData.append("file", input.files[0]);

      const xhr = new XMLHttpRequest();
      const progressContainer = document.getElementById("progress-container");
      const progressBar = document.getElementById("progress-bar");
      const progressText = document.getElementById("progress-text");
      const uploadBtn = document.getElementById("upload-btn");

      if (progressContainer) progressContainer.style.display = "block";
      if (uploadBtn) {
        uploadBtn.disabled = true;
        uploadBtn.style.opacity = "0.5";
      }

      xhr.upload.addEventListener("progress", (e) => {
        if (e.lengthComputable && progressBar && progressText) {
          const percent = Math.round((e.loaded / e.total) * 100);
          progressBar.style.width = percent + "%";
          progressText.innerText = percent + "%";
        }
      });

      xhr.onreadystatechange = () => {
        if (xhr.readyState === XMLHttpRequest.DONE) {
          if (xhr.status === 200 || xhr.status === 302) {
            window.location.href = "/";
          } else {
            alert("Upload failed. Please try again.");
            if (uploadBtn) {
              uploadBtn.disabled = false;
              uploadBtn.style.opacity = "1";
            }
            if (progressContainer) progressContainer.style.display = "none";
          }
        }
      };

      xhr.onerror = () => {
        alert("Network error during upload. Please check your connection.");
        if (uploadBtn) {
          uploadBtn.disabled = false;
          uploadBtn.style.opacity = "1";
        }
        if (progressContainer) progressContainer.style.display = "none";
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
  const showSuccess = () => {
    const originalText = btn.innerText;
    btn.innerText = "Copied!";
    btn.style.color = "#10b981";
    setTimeout(() => {
      btn.innerText = originalText;
      btn.style.color = "";
    }, 2000);
  };

  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(showSuccess).catch(() => {
      fallbackCopy(text, btn, showSuccess);
    });
  } else {
    fallbackCopy(text, btn, showSuccess);
  }
}

function fallbackCopy(text, btn, showSuccess) {
  try {
    const textArea = document.createElement("textarea");
    textArea.value = text;
    textArea.style.position = "fixed";
    textArea.style.left = "-999999px";
    textArea.style.top = "-999999px";
    document.body.appendChild(textArea);
    textArea.focus();
    textArea.select();
    const successful = document.execCommand("copy");
    document.body.removeChild(textArea);
    if (successful) {
      showSuccess();
    } else {
      alert("Copy text: " + text);
    }
  } catch (err) {
    console.error("Fallback copy failed:", err);
    alert("Copy text: " + text);
  }
}
