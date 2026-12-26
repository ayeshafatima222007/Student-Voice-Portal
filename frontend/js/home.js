// the pictures and their dots, in the same order
const pictures = document.querySelectorAll(".home-picture");
const dots = document.querySelectorAll(".home-dot");
const pauseButton = document.getElementById("pause-button");
const steps = document.querySelector(".home-steps");

let current = 0;
let timer = null;

// show one picture and colour its dot
function showPicture(number) {
  pictures[current].classList.remove("showing");
  dots[current].classList.remove("active");
  current = number;
  pictures[current].classList.add("showing");
  dots[current].classList.add("active");
}

// after the last picture, go back to the first
function nextPicture() {
  showPicture((current + 1) % pictures.length);
}

// change the picture every 5 seconds
function play() {
  timer = setInterval(nextPicture, 5000);
  pauseButton.classList.remove("paused");
  pauseButton.setAttribute("aria-label", "Pause pictures");
}

function pause() {
  clearInterval(timer);
  timer = null;
  pauseButton.classList.add("paused");
  pauseButton.setAttribute("aria-label", "Play pictures");
}

pauseButton.addEventListener("click", () => {
  if (timer) {
    pause();
  } else {
    play();
  }
});

// a click on a dot shows that picture and stops the slideshow
dots.forEach((dot, number) => {
  dot.addEventListener("click", () => {
    pause();
    showPicture(number);
  });
});

// the line from step 1 to step 3 waits, then fills when the person scrolls to it
function playStepsWhenSeen() {
  steps.classList.add("animated");
  const watcher = new IntersectionObserver((entries) => {
    if (entries[0].isIntersecting) {
      steps.classList.add("playing");
      watcher.disconnect();
    }
  }, { threshold: 0.4 });
  watcher.observe(steps);
}

// some people turn off moving things on their computer, so nothing moves by itself for them
if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
  pause();
} else {
  play();
  playStepsWhenSeen();
}
