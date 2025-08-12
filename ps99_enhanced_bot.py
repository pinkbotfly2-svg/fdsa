
import cv2
import numpy as np
import pyautogui
import time
import json
import requests
from datetime import datetime
import speech_recognition as sr
import pyttsx3
from PIL import Image, ImageEnhance
import threading

class PS99EnhancedBot:
    def __init__(self):
        self.is_running = False
        self.voice_engine = pyttsx3.init()
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.game_areas = self.load_game_areas()
        self.ps99_data = {}
        
    def load_game_areas(self):
        """Load marked game areas from file"""
        try:
            with open('Data/game_areas.json', 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def fetch_ps99_data(self):
        """Fetch latest PS99 data from API"""
        try:
            pets_response = requests.get("https://biggamesapi.io/api/collection/pets")
            eggs_response = requests.get("https://biggamesapi.io/api/collection/eggs")
            
            if pets_response.status_code == 200 and eggs_response.status_code == 200:
                self.ps99_data = {
                    "pets": pets_response.json().get("data", []),
                    "eggs": eggs_response.json().get("data", []),
                    "last_updated": datetime.now().isoformat()
                }
                return True
        except Exception as e:
            print(f"Failed to fetch PS99 data: {e}")
        return False
    
    def detect_chest_on_screen(self):
        """Detect chests using image recognition"""
        screenshot = pyautogui.screenshot()
        screenshot_np = np.array(screenshot)
        screenshot_cv = cv2.cvtColor(screenshot_np, cv2.COLOR_RGB2BGR)
        
        # Enhanced chest detection logic would go here
        # This is a simplified version
        chest_templates = ['chest_gold.png', 'chest_diamond.png', 'chest_rainbow.png']
        
        for template_name in chest_templates:
            template_path = f'Data/Templates/{template_name}'
            try:
                template = cv2.imread(template_path)
                if template is not None:
                    result = cv2.matchTemplate(screenshot_cv, template, cv2.TM_CCOEFF_NORMED)
                    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                    
                    if max_val > 0.8:  # High confidence threshold
                        return max_loc, template.shape[:2]
            except:
                continue
        
        return None, None
    
    def execute_chest_sequence(self):
        """Execute smart chest opening sequence"""
        print("🎯 Executing chest opening sequence...")
        
        chest_pos, chest_size = self.detect_chest_on_screen()
        if chest_pos:
            # Click on detected chest
            pyautogui.click(chest_pos[0] + chest_size[1]//2, chest_pos[1] + chest_size[0]//2)
            time.sleep(0.5)
            
            # Wait for chest opening animation
            time.sleep(2)
            
            # Click to collect rewards
            pyautogui.click(960, 540)  # Center screen click
            time.sleep(1)
            
            self.speak("Chest opened successfully!")
            return True
        else:
            self.speak("No chests detected on screen")
            return False
    
    def execute_egg_hatching_sequence(self):
        """Execute smart egg hatching sequence"""
        print("🥚 Executing egg hatching sequence...")
        
        if 'hatch_area' in self.game_areas:
            area = self.game_areas['hatch_area']['coordinates']
            pyautogui.click(area['x'], area['y'])
            time.sleep(1)
            
            # Multiple hatches
            for i in range(10):
                pyautogui.click(area['x'], area['y'])
                time.sleep(0.1)
            
            self.speak("Egg hatching sequence completed!")
            return True
        else:
            self.speak("Hatch area not marked. Please mark the egg hatching area first.")
            return False
    
    def execute_rebirth_sequence(self):
        """Execute smart rebirth sequence"""
        print("🔄 Executing rebirth sequence...")
        
        if 'rebirth_area' in self.game_areas:
            area = self.game_areas['rebirth_area']['coordinates']
            pyautogui.click(area['x'], area['y'])
            time.sleep(2)
            
            # Confirm rebirth
            pyautogui.click(960, 600)  # Confirm button location
            time.sleep(1)
            
            self.speak("Rebirth completed!")
            return True
        else:
            self.speak("Rebirth area not marked. Please mark the rebirth area first.")
            return False
    
    def listen_for_voice_commands(self):
        """Listen for voice commands continuously"""
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)
        
        while self.is_running:
            try:
                with self.microphone as source:
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=3)
                
                command = self.recognizer.recognize_google(audio).lower()
                print(f"Voice command received: {command}")
                
                if "open chest" in command or "chest" in command:
                    self.execute_chest_sequence()
                elif "hatch egg" in command or "egg" in command:
                    self.execute_egg_hatching_sequence()
                elif "rebirth" in command:
                    self.execute_rebirth_sequence()
                elif "stop" in command:
                    self.stop()
                    break
                    
            except sr.WaitTimeoutError:
                pass
            except sr.UnknownValueError:
                pass
            except Exception as e:
                print(f"Voice recognition error: {e}")
                time.sleep(1)
    
    def speak(self, text):
        """Text to speech output"""
        self.voice_engine.say(text)
        self.voice_engine.runAndWait()
    
    def start(self):
        """Start the enhanced PS99 bot"""
        self.is_running = True
        self.fetch_ps99_data()
        
        # Start voice command listening in separate thread
        voice_thread = threading.Thread(target=self.listen_for_voice_commands)
        voice_thread.daemon = True
        voice_thread.start()
        
        self.speak("PS99 Enhanced Bot started! Voice commands are active.")
        print("🤖 PS99 Enhanced Bot is now running!")
        print("Available voice commands: 'open chest', 'hatch egg', 'rebirth', 'stop'")
        
        # Main bot loop
        while self.is_running:
            time.sleep(1)
    
    def stop(self):
        """Stop the bot"""
        self.is_running = False
        self.speak("PS99 Bot stopped.")
        print("🛑 PS99 Enhanced Bot stopped!")

if __name__ == "__main__":
    bot = PS99EnhancedBot()
    try:
        bot.start()
    except KeyboardInterrupt:
        bot.stop()
