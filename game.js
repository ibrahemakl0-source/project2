// Game configuration
const config = {
    playerSpeed: 5,
    starSpeed: 2,
    asteroidSpeed: 3,
    starSpawnRate: 1500, // milliseconds
    asteroidSpawnRate: 2000, // milliseconds
    maxHealth: 100,
    starValue: 5,
    asteroidDamage: 10,
    winScore: 100
};

// Game state
const gameState = {
    score: 0,
    health: config.maxHealth,
    isPlaying: false,
    stars: [],
    asteroids: [],
    keys: {},
    gameLoopId: null,
    starSpawnerId: null,
    asteroidSpawnerId: null
};

// DOM Elements
const menuScreen = document.getElementById('menu-screen');
const gameScreen = document.getElementById('game-screen');
const endScreen = document.getElementById('end-screen');
const startButton = document.getElementById('start-button');
const restartButton = document.getElementById('restart-button');
const player = document.getElementById('player');
const scoreDisplay = document.getElementById('score');
const healthDisplay = document.getElementById('health');
const finalScoreDisplay = document.getElementById('final-score');
const endTitle = document.getElementById('end-title');
const endMessage = document.getElementById('end-message');

// Game container dimensions
const gameContainer = document.querySelector('.game-container');
let gameWidth = gameContainer.clientWidth;
let gameHeight = gameContainer.clientHeight;

// Player initial position
let playerX = gameWidth / 2 - 25; // 25 is half the player width
let playerY = gameHeight - 100;

// Event Listeners
startButton.addEventListener('click', startGame);
restartButton.addEventListener('click', startGame);

window.addEventListener('keydown', (e) => {
    gameState.keys[e.key] = true;
});

window.addEventListener('keyup', (e) => {
    gameState.keys[e.key] = false;
});

// For touch controls on mobile
gameScreen.addEventListener('touchstart', handleTouchStart);
gameScreen.addEventListener('touchmove', handleTouchMove);

let touchStartX = null;
let touchStartY = null;

function handleTouchStart(e) {
    if (!gameState.isPlaying) return;
    
    const touch = e.touches[0];
    touchStartX = touch.clientX;
    touchStartY = touch.clientY;
}

function handleTouchMove(e) {
    if (!gameState.isPlaying || touchStartX === null || touchStartY === null) return;
    
    e.preventDefault();
    const touch = e.touches[0];
    const diffX = touch.clientX - touchStartX;
    const diffY = touch.clientY - touchStartY;
    
    // Update player position based on touch movement
    playerX += diffX * 0.5;
    playerY += diffY * 0.5;
    
    // Keep player within bounds
    playerX = Math.max(0, Math.min(playerX, gameWidth - 50));
    playerY = Math.max(0, Math.min(playerY, gameHeight - 50));
    
    // Update touch start position
    touchStartX = touch.clientX;
    touchStartY = touch.clientY;
}

// Game Functions
function startGame() {
    // Reset game state
    gameState.score = 0;
    gameState.health = config.maxHealth;
    gameState.isPlaying = true;
    gameState.stars = [];
    gameState.asteroids = [];
    
    // Clear any existing game elements
    const existingStars = document.querySelectorAll('.star');
    const existingAsteroids = document.querySelectorAll('.asteroid');
    
    existingStars.forEach(star => star.remove());
    existingAsteroids.forEach(asteroid => asteroid.remove());
    
    // Reset player position
    playerX = gameWidth / 2 - 25;
    playerY = gameHeight - 100;
    
    // Update displays
    scoreDisplay.textContent = gameState.score;
    healthDisplay.textContent = gameState.health;
    
    // Show game screen, hide others
    menuScreen.style.display = 'none';
    gameScreen.style.display = 'block';
    endScreen.style.display = 'none';
    
    // Start game loops
    gameState.gameLoopId = setInterval(gameLoop, 16); // ~60fps
    gameState.starSpawnerId = setInterval(spawnStar, config.starSpawnRate);
    gameState.asteroidSpawnerId = setInterval(spawnAsteroid, config.asteroidSpawnRate);
}

function endGame(won = false) {
    gameState.isPlaying = false;
    
    // Stop game loops
    clearInterval(gameState.gameLoopId);
    clearInterval(gameState.starSpawnerId);
    clearInterval(gameState.asteroidSpawnerId);
    
    // Update end screen
    if (won) {
        endTitle.textContent = 'Victory!';
        endTitle.style.color = '#4aff54'; // Green
        endMessage.textContent = `Congratulations! You scored ${gameState.score} points!`;
    } else {
        endTitle.textContent = 'Game Over';
        endTitle.style.color = '#ff4a54'; // Red
        endMessage.textContent = `Your final score: ${gameState.score}`;
    }
    
    finalScoreDisplay.textContent = gameState.score;
    
    // Show end screen, hide others
    menuScreen.style.display = 'none';
    gameScreen.style.display = 'none';
    endScreen.style.display = 'flex';
}

function gameLoop() {
    // Move player based on key presses
    movePlayer();
    
    // Update game elements
    updateStars();
    updateAsteroids();
    
    // Check for collisions
    checkCollisions();
    
    // Update player position
    player.style.left = `${playerX}px`;
    player.style.top = `${playerY}px`;
    
    // Check win condition
    if (gameState.score >= config.winScore) {
        endGame(true);
    }
    
    // Check lose condition
    if (gameState.health <= 0) {
        endGame(false);
    }
}

function movePlayer() {
    // Move left/right with arrow keys or A/D
    if (gameState.keys['ArrowLeft'] || gameState.keys['a'] || gameState.keys['A']) {
        playerX -= config.playerSpeed;
    }
    if (gameState.keys['ArrowRight'] || gameState.keys['d'] || gameState.keys['D']) {
        playerX += config.playerSpeed;
    }
    
    // Move up/down with arrow keys or W/S
    if (gameState.keys['ArrowUp'] || gameState.keys['w'] || gameState.keys['W']) {
        playerY -= config.playerSpeed;
    }
    if (gameState.keys['ArrowDown'] || gameState.keys['s'] || gameState.keys['S']) {
        playerY += config.playerSpeed;
    }
    
    // Keep player within bounds
    playerX = Math.max(0, Math.min(playerX, gameWidth - 50));
    playerY = Math.max(0, Math.min(playerY, gameHeight - 50));
}

function spawnStar() {
    if (!gameState.isPlaying) return;
    
    // Create star element
    const star = document.createElement('div');
    star.classList.add('star');
    
    // Random position at the top of the screen
    const starX = Math.random() * (gameWidth - 30);
    const starY = -30;
    
    // Set position
    star.style.left = `${starX}px`;
    star.style.top = `${starY}px`;
    
    // Add to game screen
    gameScreen.appendChild(star);
    
    // Add to game state
    gameState.stars.push({
        element: star,
        x: starX,
        y: starY
    });
}

function updateStars() {
    for (let i = gameState.stars.length - 1; i >= 0; i--) {
        const star = gameState.stars[i];
        
        // Move star down
        star.y += config.starSpeed;
        star.element.style.top = `${star.y}px`;
        
        // Remove if off screen
        if (star.y > gameHeight) {
            star.element.remove();
            gameState.stars.splice(i, 1);
        }
    }
}

function spawnAsteroid() {
    if (!gameState.isPlaying) return;
    
    // Create asteroid element
    const asteroid = document.createElement('div');
    asteroid.classList.add('asteroid');
    
    // Random position at the top of the screen
    const asteroidX = Math.random() * (gameWidth - 40);
    const asteroidY = -40;
    
    // Set position
    asteroid.style.left = `${asteroidX}px`;
    asteroid.style.top = `${asteroidY}px`;
    
    // Add to game screen
    gameScreen.appendChild(asteroid);
    
    // Add to game state
    gameState.asteroids.push({
        element: asteroid,
        x: asteroidX,
        y: asteroidY
    });
}

function updateAsteroids() {
    for (let i = gameState.asteroids.length - 1; i >= 0; i--) {
        const asteroid = gameState.asteroids[i];
        
        // Move asteroid down
        asteroid.y += config.asteroidSpeed;
        asteroid.element.style.top = `${asteroid.y}px`;
        
        // Remove if off screen
        if (asteroid.y > gameHeight) {
            asteroid.element.remove();
            gameState.asteroids.splice(i, 1);
        }
    }
}

function checkCollisions() {
    const playerRect = {
        x: playerX,
        y: playerY,
        width: 50,
        height: 50
    };
    
    // Check star collisions
    for (let i = gameState.stars.length - 1; i >= 0; i--) {
        const star = gameState.stars[i];
        const starRect = {
            x: star.x,
            y: star.y,
            width: 30,
            height: 30
        };
        
        if (isColliding(playerRect, starRect)) {
            // Collect star
            star.element.classList.add('collect');
            
            // Update score
            gameState.score += config.starValue;
            scoreDisplay.textContent = gameState.score;
            
            // Remove star after animation
            setTimeout(() => {
                star.element.remove();
                gameState.stars.splice(i, 1);
            }, 300);
            
            // Play sound effect
            playSound('collect');
        }
    }
    
    // Check asteroid collisions
    for (let i = gameState.asteroids.length - 1; i >= 0; i--) {
        const asteroid = gameState.asteroids[i];
        const asteroidRect = {
            x: asteroid.x,
            y: asteroid.y,
            width: 40,
            height: 40
        };
        
        if (isColliding(playerRect, asteroidRect)) {
            // Take damage
            gameState.health -= config.asteroidDamage;
            healthDisplay.textContent = gameState.health;
            
            // Flash player
            player.classList.add('flash');
            setTimeout(() => {
                player.classList.remove('flash');
            }, 300);
            
            // Remove asteroid
            asteroid.element.remove();
            gameState.asteroids.splice(i, 1);
            
            // Play sound effect
            playSound('hit');
        }
    }
}

function isColliding(rect1, rect2) {
    return (
        rect1.x < rect2.x + rect2.width &&
        rect1.x + rect1.width > rect2.x &&
        rect1.y < rect2.y + rect2.height &&
        rect1.y + rect1.height > rect2.y
    );
}

function playSound(type) {
    // Create audio context on first interaction
    if (!window.audioContext) {
        window.audioContext = new (window.AudioContext || window.webkitAudioContext)();
    }
    
    const context = window.audioContext;
    const oscillator = context.createOscillator();
    const gainNode = context.createGain();
    
    oscillator.connect(gainNode);
    gainNode.connect(context.destination);
    
    if (type === 'collect') {
        // Star collection sound
        oscillator.type = 'sine';
        oscillator.frequency.setValueAtTime(880, context.currentTime);
        oscillator.frequency.exponentialRampToValueAtTime(440, context.currentTime + 0.2);
        gainNode.gain.setValueAtTime(0.3, context.currentTime);
        gainNode.gain.exponentialRampToValueAtTime(0.01, context.currentTime + 0.2);
        oscillator.start();
        oscillator.stop(context.currentTime + 0.2);
    } else if (type === 'hit') {
        // Asteroid hit sound
        oscillator.type = 'sawtooth';
        oscillator.frequency.setValueAtTime(110, context.currentTime);
        oscillator.frequency.exponentialRampToValueAtTime(55, context.currentTime + 0.2);
        gainNode.gain.setValueAtTime(0.3, context.currentTime);
        gainNode.gain.exponentialRampToValueAtTime(0.01, context.currentTime + 0.2);
        oscillator.start();
        oscillator.stop(context.currentTime + 0.2);
    }
}

// Handle window resize
window.addEventListener('resize', () => {
    // Update game dimensions
    const newGameWidth = gameContainer.clientWidth;
    const newGameHeight = gameContainer.clientHeight;
    
    // Adjust player position proportionally
    playerX = (playerX / gameWidth) * newGameWidth;
    playerY = (playerY / gameHeight) * newGameHeight;
    
    // Update game dimensions
    gameWidth = newGameWidth;
    gameHeight = newGameHeight;
    
    // Keep player within bounds
    playerX = Math.max(0, Math.min(playerX, gameWidth - 50));
    playerY = Math.max(0, Math.min(playerY, gameHeight - 50));
});

// Add a small easter egg
const konami = ['ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight', 'b', 'a'];
let konamiIndex = 0;

window.addEventListener('keydown', (e) => {
    if (e.key === konami[konamiIndex]) {
        konamiIndex++;
        if (konamiIndex === konami.length) {
            // Activate cheat mode
            config.playerSpeed = 8;
            config.starValue = 10;
            config.asteroidDamage = 5;
            
            // Visual feedback
            player.style.filter = 'hue-rotate(90deg) brightness(1.2)';
            
            // Reset index
            konamiIndex = 0;
        }
    } else {
        konamiIndex = 0;
    }
});