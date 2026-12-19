const form = document.getElementById("downloadForm");
const button = document.getElementById("submitBtn");
const statusBox = document.getElementById("status");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  statusBox.className = "status";
  statusBox.textContent = "Checking the public link…";
  button.disabled = true;
  button.innerHTML = "Please wait…";

  try {
    const response = await fetch("/download", {
      method: "POST",
      body: new FormData(form)
    });

    const contentType = response.headers.get("content-type") || "";
    if (!response.ok || contentType.includes("application/json")) {
      const data = await response.json();
      throw new Error(data.error || "Download failed.");
    }

    const blob = await response.blob();
    const disposition = response.headers.get("content-disposition") || "";
    const match = disposition.match(/filename="?([^"]+)"?/);
    const filename = match ? match[1] : "instagram_video.mp4";
    const objectUrl = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = objectUrl;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(objectUrl);
    statusBox.className = "status success";
    statusBox.textContent = "Download started. Check your browser's downloads.";
  } catch (error) {
    statusBox.className = "status error";
    statusBox.textContent = error.message;
  } finally {
    button.disabled = false;
    button.innerHTML = 'Download video <span>→</span>';
  }
});
