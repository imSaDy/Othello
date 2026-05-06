Write-Host "Step 1: Compiling C++ Engine..." -ForegroundColor Cyan

# Notice how we now point to engine_src\ for the C++ files
g++ -O3 engine_src\main.cpp engine_src\OthelloBoard.cpp engine_src\OthelloAI.cpp -o engine.exe

if ($LASTEXITCODE -ne 0) {
    Write-Host "C++ Compilation failed! Please check your code." -ForegroundColor Red
    exit
}
Write-Host "C++ Engine compiled successfully!" -ForegroundColor Green

Write-Host "Step 2: Packaging Python App with PyInstaller..." -ForegroundColor Cyan

# We tell PyInstaller to include the assets folder and the engine.exe
# Note: Ensure you have pyinstaller installed (pip install pyinstaller)
pyinstaller --noconfirm --onedir --windowed --icon="assets\logo.ico" --add-data="assets;assets" --add-data="engine.exe;." main.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "Build Complete! Your finalized game is inside the 'dist\main' folder." -ForegroundColor Green
} else {
    Write-Host "PyInstaller packaging failed." -ForegroundColor Red
}