(() => {
  const boardSize = 4;
  const gameDuration = 90;

  // Luas piece: 4 + 4 + 3 + 3 + 2 = 16 kotak.
  const startingPieces = [
    {
      id: "bar-a",
      name: "Garis A",
      color: "#b7d985",
      cells: [
        [0, 0],
        [0, 1],
        [0, 2],
        [0, 3],
      ],
    },
    {
      id: "bar-b",
      name: "Garis B",
      color: "#c4b4e8",
      cells: [
        [0, 0],
        [0, 1],
        [0, 2],
        [0, 3],
      ],
    },
    {
      id: "corner-a",
      name: "Sudut A",
      color: "#f2bd9d",
      cells: [
        [0, 0],
        [0, 1],
        [1, 0],
      ],
    },
    {
      id: "corner-b",
      name: "Sudut B",
      color: "#9cc8c5",
      cells: [
        [0, 1],
        [1, 0],
        [1, 1],
      ],
    },
    {
      id: "domino",
      name: "Dua kotak",
      color: "#edcf77",
      cells: [
        [0, 0],
        [0, 1],
      ],
    },
  ];

  const boardElement = document.getElementById("puzzle-board");
  const trayElement = document.getElementById("piece-tray");
  const timeElement = document.getElementById("puzzle-time");
  const piecesLeftElement = document.getElementById("pieces-left");
  const moveCountElement = document.getElementById("move-count");
  const statusElement = document.getElementById("puzzle-status");
  const rotateButton = document.getElementById("rotate-piece");
  const startButton = document.getElementById("start-puzzle");
  const resetButton = document.getElementById("reset-puzzle");
  const resultElement = document.getElementById("puzzle-result");

  let pieces = [];
  let board = [];
  let selectedPieceId = null;
  let remainingTime = gameDuration;
  let validMoves = 0;
  let invalidAttempts = 0;
  let timer = null;
  let isPlaying = false;
  let isFinished = false;

  function copyStartingPieces() {
    return startingPieces.map((piece) => ({
      ...piece,
      cells: piece.cells.map(([row, column]) => [row, column]),
      placed: false,
    }));
  }

  function getPiece(pieceId) {
    return pieces.find((piece) => piece.id === pieceId);
  }

  function updateStats() {
    timeElement.textContent = remainingTime;
    piecesLeftElement.textContent = pieces.filter(
      (piece) => !piece.placed,
    ).length;
    moveCountElement.textContent = validMoves;
  }

  function renderBoard() {
    boardElement.replaceChildren();

    for (let row = 0; row < boardSize; row += 1) {
      for (let column = 0; column < boardSize; column += 1) {
        const cell = document.createElement("button");
        cell.type = "button";
        cell.className = "puzzle-cell";
        cell.dataset.row = row;
        cell.dataset.column = column;
        cell.setAttribute(
          "aria-label",
          `Baris ${row + 1}, kolom ${column + 1}`,
        );

        const pieceId = board[row][column];

        if (pieceId) {
          const piece = getPiece(pieceId);
          cell.classList.add("is-filled");
          cell.style.setProperty("--piece-color", piece.color);
          cell.title = `${piece.name}. Klik tanpa memilih piece untuk mengambilnya kembali.`;
        }

        boardElement.appendChild(cell);
      }
    }
  }

  function renderPieceShape(piece, shapeElement) {
    const rowCount = Math.max(...piece.cells.map(([row]) => row)) + 1;
    const columnCount =
      Math.max(...piece.cells.map(([, column]) => column)) + 1;
    const filledCells = new Set(
      piece.cells.map(([row, column]) => `${row},${column}`),
    );

    shapeElement.replaceChildren();
    shapeElement.style.gridTemplateColumns = `repeat(${columnCount}, 18px)`;

    for (let row = 0; row < rowCount; row += 1) {
      for (let column = 0; column < columnCount; column += 1) {
        const miniCell = document.createElement("span");
        miniCell.className = "piece-mini-cell";

        if (filledCells.has(`${row},${column}`)) {
          miniCell.classList.add("is-filled");
          miniCell.style.setProperty("--piece-color", piece.color);
        }

        shapeElement.appendChild(miniCell);
      }
    }
  }

  function renderTray() {
    trayElement.replaceChildren();

    pieces
      .filter((piece) => !piece.placed)
      .forEach((piece) => {
        const pieceButton = document.createElement("button");
        pieceButton.type = "button";
        pieceButton.className = "puzzle-piece";
        pieceButton.dataset.pieceId = piece.id;
        pieceButton.disabled = !isPlaying;

        if (piece.id === selectedPieceId) {
          pieceButton.classList.add("is-selected");
        }

        const shapeElement = document.createElement("span");
        shapeElement.className = "piece-shape";
        renderPieceShape(piece, shapeElement);

        const nameElement = document.createElement("span");
        nameElement.className = "piece-name";
        nameElement.textContent = piece.name;

        pieceButton.append(shapeElement, nameElement);
        trayElement.appendChild(pieceButton);
      });

    rotateButton.disabled = !isPlaying || !selectedPieceId;
  }

  function rotateCells(cells) {
    const rotated = cells.map(([row, column]) => [column, -row]);
    const minRow = Math.min(...rotated.map(([row]) => row));
    const minColumn = Math.min(...rotated.map(([, column]) => column));

    return rotated.map(([row, column]) => [row - minRow, column - minColumn]);
  }

  function tryPlacePiece(row, column) {
    const piece = getPiece(selectedPieceId);

    if (!piece) {
      statusElement.textContent = "Pilih piece dari tray terlebih dahulu.";
      return;
    }

    const targetCells = piece.cells.map(([pieceRow, pieceColumn]) => [
      row + pieceRow,
      column + pieceColumn,
    ]);

    const outsideBoard = targetCells.some(
      ([targetRow, targetColumn]) =>
        targetRow < 0 ||
        targetRow >= boardSize ||
        targetColumn < 0 ||
        targetColumn >= boardSize,
    );

    const overlaps = targetCells.some(
      ([targetRow, targetColumn]) => board[targetRow][targetColumn] !== null,
    );

    if (outsideBoard || overlaps) {
      invalidAttempts += 1;
      statusElement.textContent = outsideBoard
        ? "Piece keluar dari papan. Coba posisi lain atau putar piece."
        : "Kotaknya bertumpuk dengan piece lain. Coba posisi lain.";
      updateStats();
      return;
    }

    targetCells.forEach(([targetRow, targetColumn]) => {
      board[targetRow][targetColumn] = piece.id;
    });

    piece.placed = true;
    selectedPieceId = null;
    validMoves += 1;

    renderBoard();
    renderTray();
    updateStats();

    if (pieces.every((item) => item.placed)) {
      finishGame(true);
    } else {
      statusElement.textContent = "Piece terpasang. Pilih piece berikutnya.";
    }
  }

  function returnPieceToTray(pieceId) {
    const piece = getPiece(pieceId);

    if (!piece) return;

    for (let row = 0; row < boardSize; row += 1) {
      for (let column = 0; column < boardSize; column += 1) {
        if (board[row][column] === pieceId) {
          board[row][column] = null;
        }
      }
    }

    piece.placed = false;
    selectedPieceId = pieceId;

    renderBoard();
    renderTray();
    updateStats();
    statusElement.textContent = `${piece.name} dikembalikan ke tray.`;
  }

  function finishGame(won) {
    if (isFinished) return;

    isFinished = true;
    isPlaying = false;
    window.clearInterval(timer);
    timer = null;

    document.getElementById("result-title").textContent = won
      ? "Puzzle selesai!"
      : "Waktu habis";

    document.getElementById("result-time").textContent =
      `${remainingTime} detik`;

    document.getElementById("result-moves").textContent = validMoves;
    document.getElementById("result-errors").textContent = invalidAttempts;

    resultElement.hidden = false;
    startButton.disabled = true;
    rotateButton.disabled = true;
    renderTray();

    statusElement.textContent = won
      ? "Keren, semua piece berhasil masuk!"
      : "Belum selesai. Tekan Ulangi untuk mencoba lagi.";
  }

  function startGame() {
    if (isPlaying || isFinished) return;

    isPlaying = true;
    startButton.disabled = true;
    resultElement.hidden = true;

    renderTray();
    statusElement.textContent =
      "Pilih piece, putar jika perlu, lalu klik kotak tujuan di papan.";

    timer = window.setInterval(() => {
      remainingTime -= 1;
      updateStats();

      if (remainingTime <= 0) {
        remainingTime = 0;
        updateStats();
        finishGame(false);
      }
    }, 1000);
  }

  function resetGame() {
    window.clearInterval(timer);

    pieces = copyStartingPieces();
    board = Array.from({ length: boardSize }, () =>
      Array(boardSize).fill(null),
    );
    selectedPieceId = null;
    remainingTime = gameDuration;
    validMoves = 0;
    invalidAttempts = 0;
    timer = null;
    isPlaying = false;
    isFinished = false;

    resultElement.hidden = true;
    startButton.disabled = false;
    statusElement.textContent = "Tekan Mulai untuk memulai timer.";

    renderBoard();
    renderTray();
    updateStats();
  }

  trayElement.addEventListener("click", (event) => {
    const button = event.target.closest(".puzzle-piece");

    if (!button || !isPlaying) return;

    const pieceId = button.dataset.pieceId;
    selectedPieceId = selectedPieceId === pieceId ? null : pieceId;

    renderTray();

    statusElement.textContent = selectedPieceId
      ? "Klik kotak kiri-atas tujuan piece di papan."
      : "Pilih piece dari tray.";
  });

  boardElement.addEventListener("click", (event) => {
    const cell = event.target.closest(".puzzle-cell");

    if (!cell || !isPlaying) return;

    const row = Number(cell.dataset.row);
    const column = Number(cell.dataset.column);
    const pieceId = board[row][column];

    if (pieceId && !selectedPieceId) {
      returnPieceToTray(pieceId);
      return;
    }

    if (!selectedPieceId) {
      statusElement.textContent =
        "Pilih piece dari tray, atau klik piece di papan untuk mengambilnya.";
      return;
    }

    tryPlacePiece(row, column);
  });

  rotateButton.addEventListener("click", () => {
    if (!isPlaying || !selectedPieceId) return;

    const piece = getPiece(selectedPieceId);
    piece.cells = rotateCells(piece.cells);

    renderTray();
    statusElement.textContent = `${piece.name} diputar. Klik kotak kiri-atas tujuan di papan.`;
  });

  startButton.addEventListener("click", startGame);
  resetButton.addEventListener("click", resetGame);

  resetGame();
})();
