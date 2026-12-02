(() => {
  const words = [
    "belajar",
    "bersama",
    "kelompok",
    "kampus",
    "teman",
    "jadwal",
    "semangat",
    "kegiatan",
    "proyek",
    "kreatif",
    "komputer",
    "tantangan",
    "berhasil",
    "pengalaman",
    "membaca",
  ];

  const timeElement = document.getElementById("time-left");
  const correctElement = document.getElementById("correct-words");
  const accuracyElement = document.getElementById("accuracy");
  const targetElement = document.getElementById("target-word");
  const inputElement = document.getElementById("typing-input");
  const startButton = document.getElementById("start-button");
  const statusElement = document.getElementById("game-status");
  const resultElement = document.getElementById("typing-result");

  let secondsLeft = 60;
  let correctWords = 0;
  let typedCharacters = 0;
  let errors = 0;
  let currentWord = "";
  let timer = null;
  let isPlaying = false;

  function updateStats() {
    const accuracy = typedCharacters
      ? Math.round(((typedCharacters - errors) / typedCharacters) * 100)
      : 100;

    timeElement.textContent = secondsLeft;
    correctElement.textContent = correctWords;
    accuracyElement.textContent = `${accuracy}%`;
  }

  function chooseNextWord() {
    currentWord = words[Math.floor(Math.random() * words.length)];
    targetElement.textContent = currentWord;
    inputElement.value = "";
    inputElement.maxLength = currentWord.length;
  }

  function startGame() {
    window.clearInterval(timer);

    secondsLeft = 60;
    correctWords = 0;
    typedCharacters = 0;
    errors = 0;
    isPlaying = true;

    resultElement.hidden = true;
    inputElement.disabled = false;
    startButton.disabled = true;
    statusElement.textContent = "Ronde dimulai. Ayo mengetik!";
    chooseNextWord();
    updateStats();
    inputElement.focus();

    timer = window.setInterval(() => {
      secondsLeft -= 1;
      updateStats();

      if (secondsLeft <= 0) {
        finishGame();
      }
    }, 1000);
  }

  function finishGame() {
    isPlaying = false;
    window.clearInterval(timer);

    inputElement.disabled = true;
    startButton.disabled = false;
    startButton.textContent = "Main lagi";
    statusElement.textContent = "Waktu habis!";

    const accuracy = typedCharacters
      ? Math.round(((typedCharacters - errors) / typedCharacters) * 100)
      : 100;

    document.getElementById("final-words").textContent = correctWords;
    document.getElementById("final-accuracy").textContent = `${accuracy}%`;
    document.getElementById("final-errors").textContent = errors;
    resultElement.hidden = false;
  }

  inputElement.addEventListener("keydown", (event) => {
    if (!isPlaying) return;

    if (event.key === " " || event.key === "Enter") {
      event.preventDefault();
      return;
    }

    if (event.key.length === 1) {
      const expectedCharacter = currentWord[inputElement.value.length];

      typedCharacters += 1;
      if (event.key.toLowerCase() !== expectedCharacter) {
        errors += 1;
      }

      updateStats();
    }
  });

  inputElement.addEventListener("input", () => {
    if (!isPlaying) return;

    if (inputElement.value.toLowerCase() === currentWord) {
      correctWords += 1;
      chooseNextWord();
    }

    updateStats();
  });

  inputElement.addEventListener("paste", (event) => {
    event.preventDefault();
  });

  startButton.addEventListener("click", startGame);
  updateStats();
})();
