document.getElementById("processBtn").addEventListener("click", async () => {

    const url = document.getElementById("youtubeUrl").value;

    const status = document.getElementById("status");

    status.innerText = "Processing...";

    try {

        const res = await fetch("http://127.0.0.1:5000/process", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                youtube_url: url
            })
        });

        const data = await res.json();

        if (data.status !== "success") {

            status.innerText = "Server error";

            return;
        }

        status.innerText = "PSL Loaded";

        chrome.tabs.query({active: true, currentWindow: true}, function(tabs) {

            const tabId = tabs[0].id;

            chrome.scripting.executeScript({
                target: {tabId: tabId},
                files: ["content.js"]
            }, () => {

                chrome.tabs.sendMessage(tabId, {
                    action: "show_psl",
                    sequence: data.sequence
                });

            });

        });

    } catch (err) {

        console.error(err);

        status.innerText = "Connection error";

    }

});