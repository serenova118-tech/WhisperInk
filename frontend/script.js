const API = "http://127.0.0.1:5000";

const $ = (id) => document.getElementById(id);

function toast(message) {
  const t = $("toast");
  t.textContent = message;
  t.classList.add("show");
  setTimeout(() => t.classList.remove("show"), 2200);
}

function updateCount(input, output) {
  const n = input.value.length;
  output.textContent = `${n.toLocaleString()} char${n === 1 ? "" : "s"}`;
}

$("publicText").addEventListener("input", () => updateCount($("publicText"), $("publicCount")));
$("secretText").addEventListener("input", () => updateCount($("secretText"), $("secretCount")));
$("encodedInput").addEventListener("input", () => updateCount($("encodedInput"), $("encodedCount")));

document.querySelectorAll(".tab").forEach(tab => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
    tab.classList.add("active");
    $("hidePanel").classList.toggle("hidden", tab.dataset.tab !== "hide");
    $("revealPanel").classList.toggle("hidden", tab.dataset.tab !== "reveal");
  });
});

$("themeBtn").addEventListener("click", () => {
  document.body.classList.toggle("dark");
  $("themeBtn").textContent = document.body.classList.contains("dark") ? "☀" : "☾";
});

$("sampleBtn").addEventListener("click", () => {
  $("publicText").value = "Hey! The weather is lovely today. Want to grab some coffee later?";
  $("secretText").value = "Meet me at 7 PM near the library.";
  $("publicText").dispatchEvent(new Event("input"));
  $("secretText").dispatchEvent(new Event("input"));
  toast("Sample message added ✨");
});

$("clearBtn").addEventListener("click", () => {
  $("publicText").value = "";
  $("secretText").value = "";
  $("encodedOutput").value = "";
  $("encodeResult").classList.add("hidden");
  $("publicText").dispatchEvent(new Event("input"));
  $("secretText").dispatchEvent(new Event("input"));
  $("hidePassword").value = "";
});

$("clearRevealBtn").addEventListener("click", () => {
  $("encodedInput").value = "";
  $("decodedOutput").textContent = "";
  $("revealResult").classList.add("hidden");
  $("encodedInput").dispatchEvent(new Event("input"));
  $("revealPassword").value = "";
});

$("encodeBtn").addEventListener("click", async () => {
    const public_message = $("publicText").value;
    const secret_message = $("secretText").value;
    const password = $("hidePassword").value;
    console.log("Password length being sent:", password.length);

    if (!public_message.trim() || !secret_message || !password) {
        toast("Please enter both messages and a password.");
        return;
    }

    if (password.length < 8) {
        toast("Password must contain at least 8 characters.");
        return;
    }

    try {
        const res = await fetch(`${API}/encode`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                public_message,
                secret_message,
                password
            })
        });

        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.error || "Encryption failed");
        }

        $("encodedOutput").value = data.encoded_message;
        $("encodeResult").classList.remove("hidden");

        toast("Secret encrypted and hidden successfully 🔐");

    } catch (err) {
        toast(`Backend error: ${err.message}`);
    }
});
$("revealBtn").addEventListener("click", async () => {
    const encoded_message = $("encodedInput").value;
    const password = $("revealPassword").value;

    if (!encoded_message || !password) {
        toast("Please paste encoded text and enter your password.");
        return;
    }

    try {
        const res = await fetch(`${API}/decode`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                encoded_message,
                password
            })
        });

        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.error || "Decryption failed");
        }

        $("decodedOutput").textContent = data.secret_message;
        $("revealResult").classList.remove("hidden");

        toast("Secret decrypted successfully 🔓");

    } catch (err) {
        toast(err.message);
    }
});

$("copyBtn").addEventListener("click", async () => {
  await navigator.clipboard.writeText($("encodedOutput").value);
  $("copyStatus").textContent = "Copied to clipboard ✓";
  toast("Encoded text copied.");
});

$("copyDecodedBtn").addEventListener("click", async () => {
  await navigator.clipboard.writeText($("decodedOutput").textContent);
  toast("Secret copied.");
});

$("downloadBtn").addEventListener("click", () => {
  const blob = new Blob([$("encodedOutput").value], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "whisperink-message.txt";
  a.click();
  URL.revokeObjectURL(url);
});
async function loadTextFile(file, textarea) {
    if (!file) return;

    if (!file.name.toLowerCase().endsWith(".txt")) {
        toast("Please upload a valid .txt file.");
        return;
    }

    try {
        const text = await file.text();

        if (!text.trim()) {
            toast("The uploaded file is empty.");
            return;
        }

        textarea.value = text;
        textarea.dispatchEvent(new Event("input"));

        toast("Text file uploaded successfully!");

    } catch (error) {
        toast("Unable to read the uploaded file.");
        console.error(error);
    }
}

$("publicFile").addEventListener("change", function () {
    loadTextFile(this.files[0], $("publicText"));
});

$("encodedFile").addEventListener("change", function () {
    loadTextFile(this.files[0], $("encodedInput"));
});