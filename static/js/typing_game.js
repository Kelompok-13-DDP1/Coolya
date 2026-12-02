(() => {
  const duration = 60;

  const sentenceBank = [
    "belajar bersama membuat ide sederhana menjadi lebih berarti.",
    "setiap langkah kecil membantu kelompok mencapai tujuan.",
    "kita bekerja dengan tenang dan saling mendukung.",
    "waktu yang baik dimulai dari rencana sederhana.",
    "terus mencoba adalah cara terbaik untuk berkembang.",
    "kerja sama membuat tugas terasa lebih ringan.",
    "periksa kembali hasil sebelum membagikannya.",
    "istirahat sebentar lalu lanjutkan dengan semangat.",
    "ide yang baik tumbuh dari kebiasaan mendengarkan.",
    "mulai dari sekarang dan selesaikan satu hal dulu.",
  ];

  const viewport = document.getElementById("typing-viewport");
  const currentLineElement = document.getElementById("current-sentence");
  const nextLineElement = document.getElementById("next-sentence");
  const inputElement = document.getElementById("typing-input");
  const hintElement = document.getElementById("typing-hint");
  const statusElement = document.getElementById("typing-status");
  const resultElement = document.getElementById("typing-result");

  let currentLine = currentLineElement;
  let nextLine = nextLineElement;
  let currentSentence = "";
  let nextSentence = "";
  let currentCharacters = [];

  let sentenceDeck = [];
  let deckIndex = 0;

  let startedAt = null;
  let timer = null;
  let transitionTimer = null;
  let completedCorrectCharacters = 0;
  let keystrokes = 0;
  let errors = 0;
  let isTransitioning = false;
  let isFinished = false;

  function shuffleSentences() {
    sentenceDeck = [...sentenceBank];

    for (let i = sentenceDeck.length - 1; i > 0; i -= 1) {
      const j = Math.floor(Math.random() * (i + 1));
      [sentenceDeck[i], sentenceDeck[j]] = [sentenceDeck[j], sentenceDeck[i]];
    }

    deckIndex = 0;
  }

  function getNextSentence() {
    if (deckIndex >= sentenceDeck.length) {
      shuffleSentences();
    }

    return sentenceDeck[deckIndex++];
  }

  function renderSentence(element, sentence) {
    element.replaceChildren();

    const fragment = document.createDocumentFragment();
    const characters = [];

    for (const character of sentence) {
      const characterElement = document.createElement("span");
      characterElement.className = "typing-char";
      characterElement.textContent = character;
      fragment.appendChild(characterElement);
      characters.push(characterElement);
    }

    element.appendChild(fragment);
    return characters;
  }

  function countCorrectCurrentCharacters() {
    const typedText = inputElement.value;
    let correct = 0;

    for (let i = 0; i < typedText.length; i += 1) {
      if (typedText[i] === currentSentence[i]) {
        correct += 1;
      }
    }

    return correct;
  }

  function updatePrompt() {
    const typedText = inputElement.value;

    currentCharacters.forEach((element, index) => {
      element.classList.remove("is-correct", "is-incorrect", "is-current");

      if (index < typedText.length) {
        if (typedText[index] === currentSentence[index]) {
          element.classList.add("is-correct");
        } else {
          element.classList.add("is-incorrect");
        }
      } else if (index === typedText.length) {
        element.classList.add("is-current");
      }
    });
  }

  function getMetrics() {
    const elapsedSeconds = startedAt
      ? Math.min((Date.now() - startedAt) / 1000, duration)
      : 0;

    const correctCharacters =
      completedCorrectCharacters + countCorrectCurrentCharacters();

    // WPM memakai standar 5 karakter = 1 kata.
    const wpm =
      elapsedSeconds > 0
        ? Math.round((correctCharacters / 5) * (60 / elapsedSeconds))
        : 0;

    const accuracy =
      keystrokes > 0
        ? Math.max(0, Math.round(((keystrokes - errors) / keystrokes) * 100))
        : 100;

    const timeLeft = startedAt
      ? Math.max(0, Math.ceil(duration - elapsedSeconds))
      : duration;

    return { wpm, accuracy, timeLeft };
  }

  function updateStats() {
    const metrics = getMetrics();

    document.getElementById("time-left").textContent = metrics.timeLeft;
    document.getElementById("wpm").textContent = metrics.wpm;
    document.getElementById("accuracy").textContent = `${metrics.accuracy}%`;
  }

  function startTimer() {
    if (startedAt || isFinished) return;

    startedAt = Date.now();
    hintElement.hidden = true;
    statusElement.textContent =
      "Ronde berjalan. Terus mengetik sampai waktunya habis.";

    timer = window.setInterval(() => {
      if (Date.now() - startedAt >= duration * 1000) {
        finishGame();
      } else {
        updateStats();
      }
    }, 100);
  }

  function advanceSentence() {
    if (isTransitioning || isFinished) return;

    isTransitioning = true;
    inputElement.disabled = true;
    viewport.classList.add("is-advancing");
    statusElement.textContent = "Bagus, lanjut ke kalimat berikutnya.";

    transitionTimer = window.setTimeout(() => {
      if (isFinished) return;

      completedCorrectCharacters += countCorrectCurrentCharacters();

      // Siapkan posisi kedua kalimat tanpa animasi, lalu hidupkan lagi.
      viewport.classList.add("no-transition");
      viewport.classList.remove("is-advancing");

      const previousCurrentLine = currentLine;
      currentLine = nextLine;
      nextLine = previousCurrentLine;

      currentLine.classList.remove("is-next");
      currentLine.classList.add("is-current");

      nextLine.classList.remove("is-current");
      nextLine.classList.add("is-next");

      currentSentence = nextSentence;
      nextSentence = getNextSentence();

      currentCharacters = renderSentence(currentLine, currentSentence);
      renderSentence(nextLine, nextSentence);

      inputElement.value = "";
      inputElement.maxLength = currentSentence.length;

      updatePrompt();
      updateStats();

      window.requestAnimationFrame(() => {
        viewport.classList.remove("no-transition");
        isTransitioning = false;
        inputElement.disabled = false;
        inputElement.focus();
        statusElement.textContent = "Terus mengetik sampai waktunya habis.";
      });
    }, 420);
  }

  function finishGame() {
    if (isFinished) return;

    isFinished = true;
    window.clearInterval(timer);
    window.clearTimeout(transitionTimer);

    viewport.classList.remove("is-advancing", "no-transition");
    inputElement.disabled = true;

    const metrics = getMetrics();

    document.getElementById("final-wpm").textContent = `${metrics.wpm} WPM`;
    document.getElementById("final-accuracy").textContent =
      `${metrics.accuracy}%`;
    document.getElementById("final-errors").textContent = errors;

    resultElement.hidden = false;
    statusElement.textContent = "Waktu habis!";
    updateStats();
  }

  function resetGame() {
    window.clearInterval(timer);
    window.clearTimeout(transitionTimer);

    startedAt = null;
    timer = null;
    transitionTimer = null;
    completedCorrectCharacters = 0;
    keystrokes = 0;
    errors = 0;
    isTransitioning = false;
    isFinished = false;

    shuffleSentences();

    currentSentence = getNextSentence();
    nextSentence = getNextSentence();

    currentLine = currentLineElement;
    nextLine = nextLineElement;

    currentLine.className = "typing-sentence is-current";
    nextLine.className = "typing-sentence is-next";

    currentCharacters = renderSentence(currentLine, currentSentence);
    renderSentence(nextLine, nextSentence);

    inputElement.value = "";
    inputElement.maxLength = currentSentence.length;
    inputElement.disabled = false;

    viewport.classList.remove("is-advancing", "no-transition");
    hintElement.hidden = false;
    resultElement.hidden = true;
    statusElement.textContent = "Ketik kalimat sesuai teks yang tampil.";

    updatePrompt();
    updateStats();
  }

  viewport.addEventListener("click", () => {
    if (isFinished) return;

    inputElement.focus();
    inputElement.setSelectionRange(
      inputElement.value.length,
      inputElement.value.length,
    );
  });

  inputElement.addEventListener("keydown", (event) => {
    if (isFinished || isTransitioning) return;

    if (
      ["ArrowLeft", "ArrowRight", "Home", "End", "Enter"].includes(event.key)
    ) {
      event.preventDefault();
      return;
    }

    if (
      event.key.length === 1 &&
      !event.ctrlKey &&
      !event.metaKey &&
      !event.altKey &&
      !event.isComposing &&
      inputElement.value.length < currentSentence.length
    ) {
      const position = inputElement.value.length;

      keystrokes += 1;

      if (event.key !== currentSentence[position]) {
        errors += 1;
      }

      startTimer();
    }
  });

  inputElement.addEventListener("input", () => {
    if (isFinished || isTransitioning) return;

    inputElement.setSelectionRange(
      inputElement.value.length,
      inputElement.value.length,
    );

    updatePrompt();
    updateStats();

    if (inputElement.value.length >= currentSentence.length) {
      advanceSentence();
    }
  });

  inputElement.addEventListener("paste", (event) => {
    event.preventDefault();
  });

  document
    .getElementById("restart-button")
    .addEventListener("click", resetGame);

  resetGame();
})();
