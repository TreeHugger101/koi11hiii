const mainPhoto = document.getElementById("mainPhoto");
const thumbButtons = document.querySelectorAll(".thumb-btn");
const lightbox = document.getElementById("photoLightbox");
const lightboxImg = document.getElementById("lightboxImg");

thumbButtons.forEach((btn) => {
  btn.addEventListener("click", () => {
    const src = btn.getAttribute("data-photo");
    if (!src || !mainPhoto) return;
    mainPhoto.src = src;
    if (lightboxImg) lightboxImg.src = src;
    thumbButtons.forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
  });
});

if (mainPhoto && lightbox && lightboxImg) {
  mainPhoto.addEventListener("click", () => {
    lightboxImg.src = mainPhoto.src;
    lightbox.classList.add("open");
  });

  lightbox.addEventListener("click", () => {
    lightbox.classList.remove("open");
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") lightbox.classList.remove("open");
  });
}
