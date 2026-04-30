chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action !== "show_psl") return;

    const sequence = request.sequence;
    const ytVideo = document.querySelector("video");

    if (!ytVideo) {
        alert("YouTube video not detected.");
        return;
    }

    let overlay = document.getElementById("psl-overlay");
    if (overlay) overlay.remove();

    overlay = document.createElement("div");
    overlay.id = "psl-overlay";
    overlay.style.position = "fixed";
    overlay.style.bottom = "20px";
    overlay.style.right = "20px";
    overlay.style.width = "280px";
    overlay.style.height = "200px";
    overlay.style.background = "#000";
    overlay.style.borderRadius = "14px";
    overlay.style.boxShadow = "0 6px 18px rgba(0,0,0,0.4)";
    overlay.style.zIndex = "999999";
    overlay.style.resize = "both";
    overlay.style.overflow = "hidden";
    document.body.appendChild(overlay);

    // Header
    const header = document.createElement("div");
    header.style.height = "30px";
    header.style.background = "#6a4cff";
    header.style.color = "white";
    header.style.fontSize = "12px";
    header.style.display = "flex";
    header.style.alignItems = "center";
    header.style.justifyContent = "space-between";
    header.style.padding = "0 8px";
    header.style.cursor = "move";
    header.innerText = "PSL Interpreter";
    overlay.appendChild(header);

    const closeBtn = document.createElement("button");
    closeBtn.innerText = "✕";
    closeBtn.style.border = "none";
    closeBtn.style.background = "transparent";
    closeBtn.style.color = "white";
    closeBtn.style.cursor = "pointer";
    header.appendChild(closeBtn);
    closeBtn.onclick = () => overlay.remove();

    const videoBox = document.createElement("div");
    videoBox.style.width = "100%";
    videoBox.style.height = "calc(100% - 30px)";
    videoBox.style.display = "flex";
    videoBox.style.alignItems = "center";
    videoBox.style.justifyContent = "center";
    videoBox.style.background = "black";
    overlay.appendChild(videoBox);

    const signVideo = document.createElement("video");
    signVideo.style.width = "100%";
    signVideo.style.height = "100%";
    signVideo.autoplay = true;
    signVideo.muted = true;
    videoBox.appendChild(signVideo);

    // Dragging support
    let dragging = false;
    let offsetX = 0, offsetY = 0;
    header.addEventListener("mousedown", (e) => {
        dragging = true;
        offsetX = e.clientX - overlay.getBoundingClientRect().left;
        offsetY = e.clientY - overlay.getBoundingClientRect().top;
    });
    document.addEventListener("mousemove", (e) => {
        if (!dragging) return;
        overlay.style.left = (e.clientX - offsetX) + "px";
        overlay.style.top = (e.clientY - offsetY) + "px";
        overlay.style.right = "auto";
        overlay.style.bottom = "auto";
    });
    document.addEventListener("mouseup", () => dragging = false);

    // Synchronization Engine
    let currentIndex = -1;
    function updateSign() {
        const time = ytVideo.currentTime;
        for (let i = 0; i < sequence.length; i++) {
            const item = sequence[i];
            if (time >= item.start && time <= item.end) {
                if (currentIndex !== i) {
                    currentIndex = i;
                    const src = "http://127.0.0.1:5000/psl/" + item.video;
                    if (signVideo.src !== src) {
                        signVideo.src = src;
                        // Dynamic speed with clamp for readability
                        const clipSpeed = item.speed || 1.5;
                        signVideo.playbackRate = Math.min(Math.max(clipSpeed, 0.5), 4.0);
                        signVideo.play().catch(() => {});
                    }
                }
                break;
            }
        }
    }

    ytVideo.addEventListener("timeupdate", updateSign);
    ytVideo.addEventListener("pause", () => signVideo.pause());
    ytVideo.addEventListener("play", () => signVideo.play().catch(() => {}));
});