
// Yay let's go

const container = document.getElementById("filters");
let currentFilter = ""
const options = document.getElementById("mainOptions").querySelectorAll("li")
const optionsElement = document.getElementById("mainOptions")
let currentOption = optionsElement
let LastOption = optionsElement
let currentSticker = null
let StickerActive = false
let activeSticker = null
const h = 1000
const w = 1920

const video = document.getElementById("video_feed")

document.addEventListener("click", (e) => {
    if (e.target === video) {
        if (activeSticker && StickerActive) {
            let img = document.createElement("img")
            img.src = activeSticker.src
            let div = document.createElement("div")
            div.appendChild(img)
            div.classList.add("sticker")
            div.style.visibility = "hidden"
            document.getElementById("CameraStickers").appendChild(div)
            let height = div.clientHeight / 2
            let width = div.clientWidth / 2
            div.style.left = `${e.clientX - width}px`
            div.style.top = `${e.clientY - height}px`
            div.style.visibility = "visible"
            div.addEventListener("click", selectSticker(div))
        }
    } else if (!(document.getElementById("stickers").contains(e.target))) {
        activeSticker = null
    }
})

document.addEventListener("click", (e) => {
    if (e.target === video) {
        if (StickerActive && currentSticker) {
            let height = currentSticker.clientHeight / 2
            let width = currentSticker.clientWidth / 2
            currentSticker.style.left = `${e.clientX - width}px`
            currentSticker.style.top = `${e.clientY - height}px`
        }
    } else if (e.target.parentNode.classList.contains("sticker")) {
        currentSticker = e.target.parentNode
        switchOption(document.getElementById("StickerEditor"))
        StickerActive = true
        if (currentSticker.style.transform) {
            document.getElementById("StickerRotation").value = Number(currentSticker.style.transform.slice(7, -4))
        } else {
            document.getElementById("StickerRotation").value = "0"
        }
    }
})

document.getElementById("DeleteSticker").addEventListener("click", () => {
    document.getElementById("CameraStickers").removeChild(currentSticker)
    currentOption.style.display = "none"
    LastOption = currentOption
    currentOption = document.getElementById("stickers")
    currentOption.style.display = "flex"
    currentSticker = null
})

document.getElementById("increase").addEventListener("click", () => {
    if (currentSticker) {
        currentSticker.style.width = `${currentSticker.offsetWidth + 10}px`
    }
})

document.getElementById("decrease").addEventListener("click", () => {
    if (currentSticker) {
        currentSticker.style.width = `${currentSticker.offsetWidth - 10}px`
    }
})

document.getElementById("StickerRotation").addEventListener("input", (e) => {
    if (currentSticker) {
        currentSticker.style.transform = `rotate(${Number(e.target.value)}deg)`
    }
})

const selectSticker = (sticker) => {
    currentSticker = sticker
}

document.getElementById("backStickerEditor").addEventListener("click", () => {
    switchOption(document.getElementById("stickers"))
})

/** const moveSticker = (x, y, name) => {
    fetch("/set_sticker", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            name: name,
            x: Math.round(x),
            y: Math.round(y)
        })
    });
}; **/


document.getElementById("backFilters").addEventListener("click", () => {
    switchOption(optionsElement)
})

document.getElementById("backColors").addEventListener("click", () => {
    switchOption(container)
})

document.getElementById("backStickers").addEventListener("click", () => {
    switchOption(optionsElement)
    StickerActive = false
})



fetch("/filters")
    .then(res => res.json())
    .then(filters => {
        filters.forEach(name => {
        
            const btn = document.createElement("li");
            btn.textContent = name;
            btn.className = "filter-btn";

            if (name === "clear") {
                btn.onclick = () => {
                    fetch("/set_filter", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({
                            filter: "clear",
                            r: 0, g: 0, b: 0,
                            alpha: 0
                        })
                    });
                }
            } else {
                btn.onclick = () => {
                currentFilter = btn.textContent
                 if (currentOption) {
                    currentOption.style.display = "none"
                }

                LastOption = currentOption

                currentOption = document.getElementById("colorSelector")
                currentOption.style.display = "flex"
            }
            }
            container.appendChild(btn);
        });
    });


fetch("/stickers")
  .then(res => res.json())
  .then(list => {
    const box = document.getElementById("stickers")
    list.forEach(name => {
        const img = document.createElement("img");
        img.src = `/static/stickers/${name}`;
        img.className = "sticker-btn";
       // img.onclick = () => setSticker(name);
        img.addEventListener("click", () => {
            activeSticker = img
        })
        img.id = name
        box.appendChild(img);
    });
  });


document.getElementById("SaveFilter").addEventListener("click", () => {
    const hex = colorPicker.value;

    const r = parseInt(hex.slice(1, 3), 16);
    const g = parseInt(hex.slice(3, 5), 16);
    const b = parseInt(hex.slice(5, 7), 16);

    fetch("/set_filter", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            filter: currentFilter,
            r, g, b,
            alpha: alphaSlider.value
        })
    });
})



const shootButton = document.getElementById("shoot")

shootButton.addEventListener("click", () => {

    const PW = video.clientWidth
    const PH = video.clientHeight

    const Docstickers = document.getElementById("CameraStickers").querySelectorAll("div")
    const stickers = []

    const camRect = video.getBoundingClientRect();


    for (const div of Docstickers) {
        const imgRect = div.getBoundingClientRect();
        let stickerObject = {
            src: div.querySelector("img").src,              
            x: (imgRect.left - camRect.left) * (w / camRect.width),
            y: (imgRect.top - camRect.top) * (h / camRect.height),
            width: div.offsetWidth * (w/PW),       
            height: div.offsetHeight * (h/PH) 
        }

        stickers.push(stickerObject)
    }



    fetch("/sync_stickers", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
        stickers: stickers
    })
});


    fetch("/capture", { method: "POST" })
    .then(res => res.json())
    .then(data => {
      console.log("Saved:", data.filename);
    })
    .catch(err => {
      console.error("Capture failed", err);
    });
});



options[0].addEventListener("click", () => {
    switchOption(document.getElementById("filters"))

})

options[1].addEventListener("click", () => {
    switchOption(document.getElementById("stickers"))
    StickerActive = true
})

const switchOption = (newOption) => {
    if (currentOption) {
        currentOption.style.display = "none"
    }
    LastOption = currentOption
    currentOption = newOption
    currentOption.style.display = "flex"
}

// stickers

/** const setSticker = (name) => {
    currentSticker = name
    fetch("/set_sticker", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            name: name,
            x: 100,
            y: 100,
            scale: 0.5
        })
    });
} **/

