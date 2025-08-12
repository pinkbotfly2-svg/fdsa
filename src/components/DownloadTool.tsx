import React from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Download, FileText } from 'lucide-react';

export const DownloadTool: React.FC = () => {
  const batchScript = `@echo off
setlocal DisableDelayedExpansion

echo.
echo ================================================
echo  PS99 Companion Full Automated Setup Script
echo ================================================
echo.

rem 1. Create project directory
if not exist "ps99_companion" mkdir "ps99_companion"
cd "ps99_companion"

rem 2. Write requirements.txt
> requirements.txt (
  echo requests
  echo Pillow
  echo pytesseract
  echo opencv-python
)

rem 3. Write config.py
> config.py (
  echo API_BASE        = "https://ps99.biggamesapi.io/api"
  echo EGGS_ENDPOINT   = f"{API_BASE}/collection/eggs"
  echo LEADER_ENDPOINT = f"{API_BASE}/players/leaderboard"
  echo.
  echo TARGET_EGG      = "Sigma Beach Egg - Tier 6"
  echo REFRESH_SECONDS = 60
  echo.
  echo LOG_FILE        = "ps99_log.csv"
  echo SCREENSHOT_PATH = "latest_screen.png"
)

rem 4. Write api.py
> api.py (
  echo import requests
  echo from config import EGGS_ENDPOINT, LEADER_ENDPOINT
  echo.
  echo def fetch_eggs_data():
  echo     r = requests.get(EGGS_ENDPOINT)
  echo     r.raise_for_status()
  echo     return r.json()
  echo.
  echo def fetch_leaderboard():
  echo     r = requests.get(LEADER_ENDPOINT)
  echo     r.raise_for_status()
  echo     return r.json().get("players", [])
)

rem 5. Write detection.py
> detection.py (
  echo import cv2
  echo from PIL import ImageGrab
  echo import pytesseract
  echo from config import SCREENSHOT_PATH
  echo.
  echo def capture_screenshot():
  echo     img = ImageGrab.grab()
  echo     img.save(SCREENSHOT_PATH)
  echo     return cv2.imread(SCREENSHOT_PATH)
  echo.
  echo def ocr_extract_text(img):
  echo     gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
  echo     return pytesseract.image_to_string(gray)
  echo.
  echo def detect_asset(img, template_path, threshold=0.8):
  echo     template = cv2.imread(template_path, 0)
  echo     gray     = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
  echo     res      = cv2.matchTemplate(gray, template, cv2.TM_CCOEFF_NORMED)
  echo     loc      = zip(*(res >= threshold).nonzero()[::-1])
  echo     return bool(list(loc))
)

rem 6. Write overlay.py
> overlay.py (
  echo import tkinter as tk
  echo from threading import Thread
  echo.
  echo class Overlay(tk.Tk):
  echo     def __init__(self):
  echo         super().__init__()
  echo         self.attributes("-topmost", True)
  echo         self.overrideredirect(True)
  echo         self.config(bg="black", padx=10, pady=10)
  echo         self.label = tk.Label(self, text="", fg="white", bg="black", font=("Consolas", 12))
  echo         self.label.pack()
  echo         self.geometry("+100+100")
  echo.
  echo     def update_text(self, lines):
  echo         self.label.config(text=chr(10).join(lines))
  echo         self.update_idletasks()
  echo.
  echo def start_overlay():
  echo     ov = Overlay()
  echo     Thread(target=ov.mainloop, daemon=True).start()
  echo     return ov
)

rem 7. Write logger.py
> logger.py (
  echo import csv
  echo import os
  echo from config import LOG_FILE
  echo.
  echo def setup_log():
  echo     if not os.path.exists(LOG_FILE):
  echo         with open(LOG_FILE, "w", newline="") as f:
  echo             writer = csv.writer(f)
  echo             writer.writerow(["timestamp", "egg", "pet", "chance_pct", "one_in"])
  echo.
  echo def log_entry(timestamp, egg, pet, chance_pct, one_in):
  echo     with open(LOG_FILE, "a", newline="") as f:
  echo         csv.writer(f).writerow([timestamp, egg, pet, f"{chance_pct:.2f}", one_in])
)

rem 8. Write main.py
> main.py (
  echo import time
  echo import os
  echo from datetime import datetime
  echo.
  echo from config     import TARGET_EGG, REFRESH_SECONDS
  echo from api        import fetch_eggs_data, fetch_leaderboard
  echo from detection  import capture_screenshot, ocr_extract_text, detect_asset
  echo from overlay    import start_overlay
  echo from logger     import setup_log, log_entry
  echo.
  echo def calculate_odds(chance):
  echo     one_in = int(round(1 / chance)) if chance > 0 else None
  echo     return chance * 100, one_in
  echo.
  echo def main():
  echo     setup_log()
  echo     ov = start_overlay()
  echo.
  echo     while True:
  echo         os.system("cls" if os.name=="nt" else "clear")
  echo         timestamp = datetime.now().isoformat(timespec="seconds")
  echo.
  echo         eggs = fetch_eggs_data()
  echo         lines = [f"PS99 Companion ({timestamp})", "-"*30]
  echo         for egg in eggs:
  echo             name = egg["configData"]["name"]
  echo             if name.lower() != TARGET_EGG.lower():
  echo                 continue
  echo             lines.append(f"Egg: {name}")
  echo             for pet in egg["configData"]["pets"]:
  echo                 pct, one_in = calculate_odds(pet["chance"])
  echo                 lines.append(f"{pet['name']}: {pct:.2f}% (1 in {one_in})")
  echo                 log_entry(timestamp, name, pet["name"], pct, one_in)
  echo.
  echo         leaders = fetch_leaderboard()
  echo         lines.append("")
  echo         lines.append("Leaderboard:")
  echo         for i, p in enumerate(leaders[:5], start=1):
  echo             lines.append(f"{i}. {p.get('name')} — {p.get('score')}")
  echo.
  echo         img = capture_screenshot()
  echo         text = ocr_extract_text(img)
  echo         asset_found = detect_asset(img, "template.png")
  echo         lines.append("")
  echo         lines.append(f"Detected Text: {text.strip()[:50]}")
  echo         lines.append(f"Asset Template Found: {asset_found}")
  echo.
  echo         ov.update_text(lines)
  echo         print(chr(10).join(lines))
  echo.
  echo         time.sleep(REFRESH_SECONDS)
  echo.
  echo if __name__ == "__main__":
  echo     main()
)

rem 9. Create virtual environment & install deps
echo.
echo Creating Python virtual environment...
python -m venv venv
call venv\\Scripts\\activate
echo Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo ================================================
echo  Setup complete! Launching PS99 Companion now...
echo ================================================
echo.
python main.py

pause`;

  const downloadScript = () => {
    const blob = new Blob([batchScript], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'ps99_companion_setup.bat';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Download className="w-5 h-5 text-green-500" />
          Standalone Desktop Tool
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="text-sm text-muted-foreground">
          Download a complete Python-based PS99 companion tool with screen capture, 
          OCR text detection, and overlay features for desktop use.
        </div>
        
        <div className="bg-muted p-4 rounded-lg">
          <h4 className="font-semibold mb-2 flex items-center gap-2">
            <FileText className="w-4 h-4" />
            Features Include:
          </h4>
          <ul className="text-sm space-y-1 text-muted-foreground">
            <li>• Real-time egg odds calculation</li>
            <li>• Screen capture and OCR text detection</li>
            <li>• Overlay display with game stats</li>
            <li>• CSV logging of pet chances</li>
            <li>• Leaderboard tracking</li>
            <li>• Asset template matching</li>
          </ul>
        </div>

        <Button 
          onClick={downloadScript}
          className="w-full"
          size="lg"
        >
          <Download className="w-4 h-4 mr-2" />
          Download PS99 Desktop Tool (.bat)
        </Button>
        
        <div className="text-xs text-muted-foreground">
          Requires Python 3.7+ and Windows. The script will automatically set up 
          the environment and install all dependencies.
        </div>
      </CardContent>
    </Card>
  );
};