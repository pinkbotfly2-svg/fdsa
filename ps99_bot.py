
import os
import cv2
import json
import time
import numpy as np
from datetime import datetime
from threading import Thread, Event
from PIL import Image, ImageGrab
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import requests
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional, Tuple
import speech_recognition as sr
import pyttsx3

from game_control import *
from predict import predict
from keras.models import model_from_json

@dataclass
class GameAction:
    timestamp: datetime
    action_type: str  # 'click', 'key_press', 'key_release', 'drag'
    coordinates: Optional[Tuple[int, int]]
    key: Optional[str]
    screenshot_path: str
    description: str

@dataclass
class PS99GameState:
    pets_visible: List[str]
    eggs_visible: List[str]
    current_area: str
    player_stats: Dict[str, Any]
    screenshot_path: str

class PS99Bot:
    def __init__(self):
        self.recording = Event()
        self.replaying = Event()
        self.learning = Event()
        
        self.recorded_actions = []
        self.templates = {}
        self.game_state = None
        self.voice_commands = {
            'start recording': self.start_recording,
            'stop recording': self.stop_recording,
            'replay': self.replay_actions,
            'open chests': self.open_chests_routine,
            'hatch eggs': self.hatch_eggs_routine,
            'collect pets': self.collect_pets_routine,
            'mark area': self.mark_area_interactive,
            'stop': self.stop_all
        }
        
        # Initialize AI model
        self.model = None
        self.load_model()
        
        # Initialize voice recognition
        self.recognizer = sr.Recognizer()
        self.tts = pyttsx3.init()
        self.microphone = sr.Microphone()
        
        # Game window detection
        self.game_window = None
        self.roi_areas = {}  # Regions of Interest marked by user
        
        # PS99 API integration
        self.api_base = "https://biggamesapi.io/api"
        
        self.setup_gui()
        
    def load_model(self):
        """Load the trained AI model if available"""
        try:
            if os.path.exists('Data/Model/model.json'):
                with open('Data/Model/model.json', 'r') as f:
                    model_json = f.read()
                self.model = model_from_json(model_json)
                self.model.load_weights("Data/Model/weights.h5")
                print("AI model loaded successfully!")
            else:
                print("No trained model found. Please train the model first.")
        except Exception as e:
            print(f"Error loading model: {e}")
    
    def setup_gui(self):
        """Setup the GUI interface for the bot"""
        self.root = tk.Tk()
        self.root.title("PS99 Intelligent Game Bot")
        self.root.geometry("800x600")
        
        # Main notebook for tabs
        notebook = ttk.Notebook(self.root)
        
        # Control tab
        control_frame = ttk.Frame(notebook)
        notebook.add(control_frame, text="Bot Control")
        
        # Recording controls
        ttk.Label(control_frame, text="Recording & Replay", font=("Arial", 12, "bold")).pack(pady=5)
        
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Start Recording", command=self.start_recording).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Stop Recording", command=self.stop_recording).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Replay Actions", command=self.replay_actions).pack(side=tk.LEFT, padx=5)
        
        # Quick actions
        ttk.Label(control_frame, text="Quick Actions", font=("Arial", 12, "bold")).pack(pady=(20,5))
        
        quick_frame = ttk.Frame(control_frame)
        quick_frame.pack(pady=10)
        
        ttk.Button(quick_frame, text="Open Chests", command=self.open_chests_routine).pack(side=tk.LEFT, padx=5)
        ttk.Button(quick_frame, text="Hatch Eggs", command=self.hatch_eggs_routine).pack(side=tk.LEFT, padx=5)
        ttk.Button(quick_frame, text="Collect Pets", command=self.collect_pets_routine).pack(side=tk.LEFT, padx=5)
        
        # Voice control
        ttk.Label(control_frame, text="Voice Control", font=("Arial", 12, "bold")).pack(pady=(20,5))
        voice_frame = ttk.Frame(control_frame)
        voice_frame.pack(pady=10)
        
        ttk.Button(voice_frame, text="Start Voice Control", command=self.start_voice_control).pack(side=tk.LEFT, padx=5)
        self.voice_status = ttk.Label(voice_frame, text="Voice: Inactive")
        self.voice_status.pack(side=tk.LEFT, padx=10)
        
        # Learning tab
        learning_frame = ttk.Frame(notebook)
        notebook.add(learning_frame, text="Learning & Templates")
        
        ttk.Label(learning_frame, text="Template Management", font=("Arial", 12, "bold")).pack(pady=5)
        
        template_frame = ttk.Frame(learning_frame)
        template_frame.pack(pady=10)
        
        ttk.Button(template_frame, text="Load Templates", command=self.load_templates).pack(side=tk.LEFT, padx=5)
        ttk.Button(template_frame, text="Mark Area", command=self.mark_area_interactive).pack(side=tk.LEFT, padx=5)
        ttk.Button(template_frame, text="Upload Training Data", command=self.upload_training_data).pack(side=tk.LEFT, padx=5)
        
        # Status tab
        status_frame = ttk.Frame(notebook)
        notebook.add(status_frame, text="Game Status")
        
        self.status_text = tk.Text(status_frame, height=20, width=80)
        self.status_text.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(status_frame, orient=tk.VERTICAL, command=self.status_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.status_text.config(yscrollcommand=scrollbar.set)
        
        notebook.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        # Start monitoring thread
        Thread(target=self.monitor_game, daemon=True).start()
    
    def log_status(self, message):
        """Log status message to GUI"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.status_text.see(tk.END)
        self.root.update()
    
    def start_recording(self):
        """Start recording user actions"""
        self.recording.set()
        self.recorded_actions.clear()
        self.log_status("Recording started - perform your actions in PS99!")
        Thread(target=self.record_actions, daemon=True).start()
    
    def stop_recording(self):
        """Stop recording actions"""
        self.recording.clear()
        self.log_status(f"Recording stopped - captured {len(self.recorded_actions)} actions")
        self.save_recorded_actions()
    
    def record_actions(self):
        """Record user mouse and keyboard actions"""
        from pynput import mouse, keyboard
        
        def on_click(x, y, button, pressed):
            if self.recording.is_set() and pressed:
                screenshot_path = self.save_screenshot()
                action = GameAction(
                    timestamp=datetime.now(),
                    action_type='click',
                    coordinates=(x, y),
                    key=None,
                    screenshot_path=screenshot_path,
                    description=f"Click at ({x}, {y})"
                )
                self.recorded_actions.append(action)
                self.log_status(f"Recorded click at ({x}, {y})")
        
        def on_key_press(key):
            if self.recording.is_set():
                try:
                    key_str = key.char
                except AttributeError:
                    key_str = str(key)
                
                screenshot_path = self.save_screenshot()
                action = GameAction(
                    timestamp=datetime.now(),
                    action_type='key_press',
                    coordinates=None,
                    key=key_str,
                    screenshot_path=screenshot_path,
                    description=f"Key press: {key_str}"
                )
                self.recorded_actions.append(action)
                self.log_status(f"Recorded key press: {key_str}")
        
        # Start listeners
        mouse_listener = mouse.Listener(on_click=on_click)
        key_listener = keyboard.Listener(on_press=on_key_press)
        
        mouse_listener.start()
        key_listener.start()
        
        while self.recording.is_set():
            time.sleep(0.1)
        
        mouse_listener.stop()
        key_listener.stop()
    
    def save_screenshot(self):
        """Save current screenshot"""
        screenshot = ImageGrab.grab()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        path = f"Data/Screenshots/screenshot_{timestamp}.png"
        
        os.makedirs("Data/Screenshots", exist_ok=True)
        screenshot.save(path)
        return path
    
    def replay_actions(self):
        """Replay recorded actions"""
        if not self.recorded_actions:
            self.log_status("No actions to replay!")
            return
        
        self.replaying.set()
        self.log_status(f"Replaying {len(self.recorded_actions)} actions...")
        Thread(target=self._replay_thread, daemon=True).start()
    
    def _replay_thread(self):
        """Replay actions in separate thread"""
        for i, action in enumerate(self.recorded_actions):
            if not self.replaying.is_set():
                break
            
            self.log_status(f"Replaying action {i+1}/{len(self.recorded_actions)}: {action.description}")
            
            if action.action_type == 'click' and action.coordinates:
                click(*action.coordinates)
            elif action.action_type == 'key_press' and action.key:
                try:
                    press(action.key)
                except:
                    self.log_status(f"Failed to press key: {action.key}")
            
            time.sleep(0.5)  # Delay between actions
        
        self.replaying.clear()
        self.log_status("Replay completed!")
    
    def detect_game_elements(self, screenshot):
        """Detect PS99 game elements using template matching"""
        elements = {
            'chests': [],
            'eggs': [],
            'pets': [],
            'buttons': []
        }
        
        # Convert PIL to opencv
        cv_image = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        
        # Template matching for known elements
        for template_name, template_data in self.templates.items():
            template = cv2.imread(template_data['path'], 0)
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            
            result = cv2.matchTemplate(gray, template, cv2.TM_CCOEFF_NORMED)
            locations = np.where(result >= 0.8)
            
            for pt in zip(*locations[::-1]):
                elements[template_data['category']].append({
                    'name': template_name,
                    'coordinates': pt,
                    'confidence': result[pt[1], pt[0]]
                })
        
        return elements
    
    def open_chests_routine(self):
        """Automated chest opening routine"""
        self.log_status("Starting chest opening routine...")
        
        for _ in range(10):  # Try to find chests for 10 iterations
            screenshot = ImageGrab.grab()
            elements = self.detect_game_elements(screenshot)
            
            if elements['chests']:
                chest = elements['chests'][0]  # Click first chest found
                click(*chest['coordinates'])
                self.log_status(f"Clicked chest at {chest['coordinates']}")
                time.sleep(2)
            else:
                self.log_status("No chests found, waiting...")
                time.sleep(1)
    
    def hatch_eggs_routine(self):
        """Automated egg hatching routine"""
        self.log_status("Starting egg hatching routine...")
        
        # This would implement smart egg hatching based on PS99 API data
        eggs_data = self.fetch_ps99_eggs()
        if eggs_data:
            self.log_status(f"Found {len(eggs_data)} egg types in PS99 database")
            # Implement hatching logic based on best odds
    
    def collect_pets_routine(self):
        """Automated pet collection routine"""
        self.log_status("Starting pet collection routine...")
        
        # Use image detection to find and collect pets
        screenshot = ImageGrab.grab()
        elements = self.detect_game_elements(screenshot)
        
        for pet in elements['pets']:
            click(*pet['coordinates'])
            self.log_status(f"Collected pet at {pet['coordinates']}")
            time.sleep(0.5)
    
    def mark_area_interactive(self):
        """Interactive area marking for specific tasks"""
        self.log_status("Click and drag to mark an area for the bot to focus on...")
        
        # Create overlay window for area selection
        overlay = tk.Toplevel(self.root)
        overlay.attributes('-alpha', 0.3)
        overlay.attributes('-topmost', True)
        overlay.attributes('-fullscreen', True)
        overlay.configure(bg='red')
        
        canvas = tk.Canvas(overlay, highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)
        
        start_x = start_y = 0
        
        def start_select(event):
            nonlocal start_x, start_y
            start_x, start_y = event.x, event.y
        
        def end_select(event):
            end_x, end_y = event.x, event.y
            
            # Save ROI
            roi_name = f"area_{len(self.roi_areas)}"
            self.roi_areas[roi_name] = {
                'x1': min(start_x, end_x),
                'y1': min(start_y, end_y),
                'x2': max(start_x, end_x),
                'y2': max(start_y, end_y)
            }
            
            self.log_status(f"Marked area: {roi_name} at ({start_x},{start_y}) to ({end_x},{end_y})")
            overlay.destroy()
        
        canvas.bind('<Button-1>', start_select)
        canvas.bind('<ButtonRelease-1>', end_select)
    
    def start_voice_control(self):
        """Start voice command recognition"""
        self.voice_status.config(text="Voice: Listening...")
        Thread(target=self.voice_control_loop, daemon=True).start()
    
    def voice_control_loop(self):
        """Main voice control loop"""
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)
        
        while True:
            try:
                with self.microphone as source:
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=3)
                
                command = self.recognizer.recognize_google(audio).lower()
                self.log_status(f"Voice command: {command}")
                
                # Process voice commands
                for trigger, action in self.voice_commands.items():
                    if trigger in command:
                        self.tts.say(f"Executing {trigger}")
                        self.tts.runAndWait()
                        action()
                        break
                
            except sr.WaitTimeoutError:
                pass
            except sr.UnknownValueError:
                pass
            except Exception as e:
                self.log_status(f"Voice recognition error: {e}")
                time.sleep(1)
    
    def upload_training_data(self):
        """Upload documents, images, or folders for training"""
        file_types = [
            ("All supported", "*.png;*.jpg;*.jpeg;*.pdf;*.txt;*.json"),
            ("Images", "*.png;*.jpg;*.jpeg"),
            ("Documents", "*.pdf;*.txt;*.json"),
            ("All files", "*.*")
        ]
        
        files = filedialog.askopenfilenames(filetypes=file_types)
        
        if files:
            self.log_status(f"Processing {len(files)} files for training...")
            
            for file_path in files:
                self.process_training_file(file_path)
    
    def process_training_file(self, file_path):
        """Process uploaded training file"""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext in ['.png', '.jpg', '.jpeg']:
            # Process image for template creation
            img = cv2.imread(file_path)
            template_name = os.path.basename(file_path)
            
            # Ask user to categorize the template
            category = self.ask_template_category()
            
            self.templates[template_name] = {
                'path': file_path,
                'category': category
            }
            
            self.log_status(f"Added template: {template_name} ({category})")
        
        elif ext in ['.txt', '.json']:
            # Process text data for command learning
            with open(file_path, 'r') as f:
                content = f.read()
            
            # Parse and learn from text data
            self.learn_from_text(content)
    
    def ask_template_category(self):
        """Ask user to categorize uploaded template"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Template Category")
        dialog.geometry("300x150")
        
        ttk.Label(dialog, text="What type of game element is this?").pack(pady=10)
        
        category_var = tk.StringVar(value="chests")
        
        for category in ["chests", "eggs", "pets", "buttons", "other"]:
            ttk.Radiobutton(dialog, text=category.title(), variable=category_var, value=category).pack()
        
        result = {"category": "chests"}
        
        def confirm():
            result["category"] = category_var.get()
            dialog.destroy()
        
        ttk.Button(dialog, text="Confirm", command=confirm).pack(pady=10)
        dialog.wait_window()
        
        return result["category"]
    
    def fetch_ps99_eggs(self):
        """Fetch PS99 egg data from API"""
        try:
            response = requests.get(f"{self.api_base}/collection/eggs")
            if response.status_code == 200:
                return response.json().get('data', [])
        except Exception as e:
            self.log_status(f"API Error: {e}")
        return []
    
    def fetch_ps99_pets(self):
        """Fetch PS99 pet data from API"""
        try:
            response = requests.get(f"{self.api_base}/collection/pets")
            if response.status_code == 200:
                return response.json().get('data', [])
        except Exception as e:
            self.log_status(f"API Error: {e}")
        return []
    
    def monitor_game(self):
        """Monitor game state continuously"""
        while True:
            try:
                screenshot = ImageGrab.grab()
                elements = self.detect_game_elements(screenshot)
                
                # Update game state
                self.game_state = PS99GameState(
                    pets_visible=[pet['name'] for pet in elements['pets']],
                    eggs_visible=[egg['name'] for egg in elements['eggs']],
                    current_area="Unknown",  # Could be determined by image analysis
                    player_stats={},
                    screenshot_path=self.save_screenshot()
                )
                
                # AI-powered decision making
                if self.model and not self.recording.is_set() and not self.replaying.is_set():
                    self.ai_decision_making(screenshot)
                
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                self.log_status(f"Monitoring error: {e}")
                time.sleep(5)
    
    def ai_decision_making(self, screenshot):
        """AI-powered decision making based on current game state"""
        try:
            # Convert screenshot for AI model
            img_array = np.array(screenshot.resize((150, 150))).astype('float32')/255.
            prediction = self.model.predict(img_array.reshape(1,150,150,3))
            
            # Process AI prediction and execute actions
            if prediction is not None:
                # This would implement the AI's decision logic
                pass
                
        except Exception as e:
            self.log_status(f"AI decision error: {e}")
    
    def save_recorded_actions(self):
        """Save recorded actions to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"Data/Recordings/actions_{timestamp}.json"
        
        os.makedirs("Data/Recordings", exist_ok=True)
        
        # Convert actions to serializable format
        actions_data = []
        for action in self.recorded_actions:
            actions_data.append({
                'timestamp': action.timestamp.isoformat(),
                'action_type': action.action_type,
                'coordinates': action.coordinates,
                'key': action.key,
                'screenshot_path': action.screenshot_path,
                'description': action.description
            })
        
        with open(filename, 'w') as f:
            json.dump(actions_data, f, indent=2)
        
        self.log_status(f"Saved recording to {filename}")
    
    def load_templates(self):
        """Load existing templates"""
        template_dir = "Data/Templates"
        if os.path.exists(template_dir):
            for file in os.listdir(template_dir):
                if file.endswith(('.png', '.jpg', '.jpeg')):
                    # Load template configuration
                    config_file = os.path.join(template_dir, f"{os.path.splitext(file)[0]}.json")
                    if os.path.exists(config_file):
                        with open(config_file, 'r') as f:
                            config = json.load(f)
                        
                        self.templates[file] = {
                            'path': os.path.join(template_dir, file),
                            'category': config.get('category', 'other')
                        }
            
            self.log_status(f"Loaded {len(self.templates)} templates")
    
    def stop_all(self):
        """Stop all bot activities"""
        self.recording.clear()
        self.replaying.clear()
        self.learning.clear()
        self.log_status("All bot activities stopped")
    
    def run(self):
        """Start the bot GUI"""
        self.load_templates()
        self.log_status("PS99 Intelligent Game Bot started!")
        self.log_status("Available voice commands: start recording, stop recording, replay, open chests, hatch eggs, collect pets, mark area, stop")
        self.root.mainloop()

if __name__ == "__main__":
    bot = PS99Bot()
    bot.run()
