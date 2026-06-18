let currentBoard = [0, 0, 0, 0, 0, 0, 0, 0, 0]; 
let gamestatus = true
let currentTurn = "X"
const WINNING_COMBINATIONS = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8], 
    [0, 3, 6], [1, 4, 7], [2, 5, 8], 
    [0, 4, 8], [2, 4, 6]             
];

function askTheAI(boardState) {
    if (!gamestatus) return;

    document.getElementById('console').innerHTML = "AI is thinking...";

    fetch("http://127.0.0.1:5000/predict", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ board: boardState })
    })
    .then(response => response.json())
    .then(data => {
        let targetIndex = data.ai_move;

        console.log(`%c🤖 AI Brain returned choice for cell: ${targetIndex}`, "color: #00bcd4; font-weight: bold;");
        
        if (currentBoard[targetIndex] !== 0) {
            console.log(`AI attempted illegal move at ${targetIndex}. Finding fallback cell...`);
            targetIndex = currentBoard.findIndex(cell => cell === 0);
        }

        if (targetIndex !== -1) {
            makeMoveOnHTMLGrid(targetIndex, "O");
            if (gamestatus) {
                document.getElementById('console').innerHTML = "Your turn (X)";
            }
        }
    })
    .catch(error => console.error("Error connecting to the AI bridge:", error));
}
function makeMoveOnHTMLGrid(index, player) {
    if (currentTurn != player || gamestatus == false) return

    const cell = document.getElementById(`cell-${index}`);
    cell.innerText = player;
    currentBoard[index] = (player === "X") ? 1 : -1;

    if (checkWin(currentBoard, 1)) {
        document.getElementById('console').innerHTML = "Player Wins"
        gamestatus = false
    } else if (checkWin(currentBoard, -1)) {
        document.getElementById('console').innerHTML = "AI Wins"
        gamestatus = false
    } else if (!currentBoard.includes(0)) {
        document.getElementById('console').innerHTML = "Its a Tie"
        gamestatus = false
    } else {
        console.log(currentBoard);
        currentTurn = (currentTurn == "X") ? "O" : "X"
        if (currentTurn == "O") {
            document.getElementById('console').innerHTML = "AI's Turn"
            askTheAI(currentBoard)
        }
        else {
            document.getElementById('console').innerHTML = "Your Turn"
        }
    }
}
function resetGame() {
    currentBoard = [0, 0, 0, 0, 0, 0, 0, 0, 0];
    currentTurn = "X"
    gamestatus = true
    document.getElementById('Cells').innerHTML = `
        <div id="cell-0" class="cell" onclick="makeMoveOnHTMLGrid(0, 'X')"></div>
        <div id="cell-1" class="cell" onclick="makeMoveOnHTMLGrid(1, 'X')"></div>
        <div id="cell-2" class="cell" onclick="makeMoveOnHTMLGrid(2, 'X')"></div>
        <div id="cell-3" class="cell" onclick="makeMoveOnHTMLGrid(3, 'X')"></div>
        <div id="cell-4" class="cell" onclick="makeMoveOnHTMLGrid(4, 'X')"></div>
        <div id="cell-5" class="cell" onclick="makeMoveOnHTMLGrid(5, 'X')"></div>
        <div id="cell-6" class="cell" onclick="makeMoveOnHTMLGrid(6, 'X')"></div>
        <div id="cell-7" class="cell" onclick="makeMoveOnHTMLGrid(7, 'X')"></div>
        <div id="cell-8" class="cell" onclick="makeMoveOnHTMLGrid(8, 'X')"></div>
    `
}
function checkWin(board, player) {
    // .some() checks if AT LEAST ONE winning combination meets the condition
    return WINNING_COMBINATIONS.some(combination => {
        // .every() ensures all 3 indexes in that combination belong to the target player
        return combination.every(index => {
            return board[index] === player;
        });
    });
}