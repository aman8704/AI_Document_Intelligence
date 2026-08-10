const byId = (id) => document.getElementById(id);
const uploadForm = byId("upload-form"), chatForm = byId("chat-form");

function setStatus(id, message = "", type = "") { const el = byId(id); el.textContent = message; el.className = `status ${type}`; }
function apiError(data) { return data.detail || data.message || "Something went wrong. Please try again."; }
function setBusy(button, busy, busyText, normalText) { button.disabled = busy; button.textContent = busy ? busyText : normalText; }

async function loadDocuments() {
  try {
    const response = await fetch("/api/documents"); const data = await response.json();
    const list = byId("document-list"); list.replaceChildren();
    const documents = data.documents || [];
    byId("document-count").textContent = documents.length ? `${documents.length} document${documents.length === 1 ? "" : "s"} indexed` : "No documents indexed";
    if (!documents.length) { list.innerHTML = '<li class="empty">Your uploaded PDFs will appear here.</li>'; return; }
    documents.forEach((name) => { const item = document.createElement("li"); item.textContent = `📄 ${name}`; list.append(item); });
  } catch { setStatus("upload-status", "Could not load indexed documents.", "error"); }
}

byId("pdf-file").addEventListener("change", (event) => { const file = event.target.files[0]; byId("selected-file").textContent = file ? `Selected: ${file.name}` : "No file selected"; });
uploadForm.addEventListener("submit", async (event) => {
  event.preventDefault(); const file = byId("pdf-file").files[0]; if (!file) return;
  const button = byId("upload-button"); setBusy(button, true, "Indexing…", "Upload & Index"); setStatus("upload-status", "Uploading and indexing…");
  try { const response = await fetch("/api/documents/upload", { method:"POST", body:new FormData(uploadForm) }); const data = await response.json(); if (!response.ok) throw new Error(apiError(data)); setStatus("upload-status", `✓ ${data.filename} indexed successfully — ${data.chunks_created} chunks created`, "success"); uploadForm.reset(); byId("selected-file").textContent = "No file selected"; await loadDocuments(); } catch (error) { setStatus("upload-status", `✕ ${error.message || "Could not process this document."}`, "error"); } finally { setBusy(button, false, "Indexing…", "Upload & Index"); }
});

function addMessage(role, text) { const messages = byId("chat-messages"); messages.querySelector(".welcome-state")?.remove(); const item = document.createElement("article"); item.className = `message ${role}`; item.innerHTML = `<span class="label">${role === "user" ? "YOU" : "ASKWISE"}</span>`; const body = document.createElement("span"); body.textContent = text; item.append(body); messages.append(item); messages.scrollTop = messages.scrollHeight; }
chatForm.addEventListener("submit", async (event) => {
  event.preventDefault(); const input = byId("question"), question = input.value.trim(); if (!question) return;
  addMessage("user", question); input.value = ""; const button = byId("send-button"); setBusy(button, true, "Thinking…", "Send"); setStatus("chat-status", "Searching your documents…");
  try { const response = await fetch("/api/chat", { method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({question}) }); const data = await response.json(); if (!response.ok) throw new Error(apiError(data)); addMessage("assistant", data.answer); setStatus("chat-status"); } catch (error) { addMessage("assistant", error.message || "Unable to answer right now."); setStatus("chat-status", "Request failed.", "error"); } finally { setBusy(button, false, "Thinking…", "Send"); input.focus(); }
});
byId("clear-button").addEventListener("click", async () => { if (!confirm("Clear all indexed document vectors? Your uploaded PDF files will not be deleted.")) return; const button = byId("clear-button"); setBusy(button, true, "Clearing…", "Clear documents"); try { const response = await fetch("/api/documents", {method:"DELETE"}); const data = await response.json(); if (!response.ok) throw new Error(apiError(data)); setStatus("upload-status", data.message, "success"); await loadDocuments(); } catch (error) { setStatus("upload-status", error.message, "error"); } finally { setBusy(button, false, "Clearing…", "Clear documents"); } });
document.querySelectorAll(".suggestion").forEach((button) => button.addEventListener("click", () => { byId("question").value = button.textContent; byId("question").focus(); }));
loadDocuments();
