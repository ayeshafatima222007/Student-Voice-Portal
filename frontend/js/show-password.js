// adds an eye button to every password box on the page, to show or hide what is typed
const EYE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/><path class="eye-line" d="M4 4l16 16"/></svg>';

function addEyeButton(input) {
  // the box and its button sit together in one line
  const field = document.createElement("span");
  field.className = "password-field";
  input.before(field);

  const button = document.createElement("button");
  button.type = "button"; // so that it does not send the form
  button.innerHTML = EYE;
  field.append(input, button);

  function show(isVisible) {
    input.type = isVisible ? "text" : "password";
    button.setAttribute("aria-label", isVisible ? "Hide password" : "Show password");
    button.title = isVisible ? "Hide password" : "Show password";
    button.classList.toggle("showing", isVisible);
  }

  show(false);
  button.addEventListener("click", () => show(input.type === "password"));
  // hide it again when the form is sent or cleared
  input.form.addEventListener("submit", () => show(false));
  input.form.addEventListener("reset", () => show(false));
}

document.querySelectorAll('input[type="password"]').forEach(addEyeButton);
