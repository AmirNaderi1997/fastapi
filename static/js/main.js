function updateTehranTime() {
    const options = {
        timeZone: 'Asia/Tehran',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit',
        hour12: false
    };
    const formatter = new Intl.DateTimeFormat([], options);
    const timeString = formatter.format(new Date());
    document.getElementById('tehran-clock').textContent = timeString + " (Tehran)";
}

setInterval(updateTehranTime, 1000);
updateTehranTime();

function setTheme(themeName) {
    document.body.className = themeName;
    localStorage.setItem('theme', themeName);
    document.body.classList.remove('dark-mode'); // Reset dark mode when switching base themes
}

function toggleDarkMode() {
    document.body.classList.toggle('dark-mode');
    if (document.body.classList.contains('dark-mode')) {
        localStorage.setItem('darkMode', 'enabled');
    } else {
        localStorage.setItem('darkMode', 'disabled');
    }
}

// Load saved theme
(function () {
    const savedTheme = localStorage.getItem('theme') || 'theme-1';
    const savedDarkMode = localStorage.getItem('darkMode');

    document.body.className = savedTheme;
    if (savedDarkMode === 'enabled') {
        document.body.classList.add('dark-mode');
    }
})();
