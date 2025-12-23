
const dialog = document.getElementById("dialog")

const showPhoto = (src) => {
    document.getElementById("dialogImage").src = src
    dialog.style.display = "flex"

}

dialog.addEventListener("click", () => {
    dialog.style.display = "none"
})
