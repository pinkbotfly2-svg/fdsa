
import os
import json
import threading
import subprocess
import time
from datetime import datetime
import requests
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

# Global variables for bot state
bot_process = None
dataset_process = None
training_process = None
ai_process = None
recording_process = None # Added for smart recording

bot_status = {
    'dataset_collecting': False,
    'training': False,
    'ai_running': False,
    'ps99_bot_running': False,
    'voice_control': False,
    'recording': False # This might be redundant with recording_process status
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/status')
def get_status():
    return jsonify(bot_status)

@app.route('/start_ps99_bot', methods=['POST'])
def start_ps99_bot():
    global bot_process
    try:
        if not bot_status['ps99_bot_running']:
            bot_process = subprocess.Popen(['python', 'ps99_bot.py'])
            bot_status['ps99_bot_running'] = True
            return jsonify({'success': True, 'message': 'PS99 Bot started successfully!'})
        else:
            return jsonify({'success': False, 'message': 'PS99 Bot is already running'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error starting PS99 Bot: {str(e)}'})

@app.route('/stop_ps99_bot', methods=['POST'])
def stop_ps99_bot():
    global bot_process
    try:
        if bot_process:
            bot_process.terminate()
            bot_process = None
        bot_status['ps99_bot_running'] = False
        return jsonify({'success': True, 'message': 'PS99 Bot stopped'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error stopping PS99 Bot: {str(e)}'})

@app.route('/start_dataset', methods=['POST'])
def start_dataset():
    global dataset_process
    try:
        if not bot_status['dataset_collecting']:
            dataset_process = subprocess.Popen(['python', 'create_dataset.py'])
            bot_status['dataset_collecting'] = True
            return jsonify({'success': True, 'message': 'Dataset collection started!'})
        else:
            return jsonify({'success': False, 'message': 'Dataset collection already running'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/stop_dataset', methods=['POST'])
def stop_dataset():
    global dataset_process
    try:
        if dataset_process:
            dataset_process.terminate()
            dataset_process = None
        bot_status['dataset_collecting'] = False
        return jsonify({'success': True, 'message': 'Dataset collection stopped'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/start_training', methods=['POST'])
def start_training():
    global training_process
    try:
        if not bot_status['training']:
            # Check if we have training data
            if not os.path.exists('Data/Train_Data') or not os.listdir('Data/Train_Data'):
                return jsonify({'success': False, 'message': 'No training data found. Please collect data first.'})

            training_process = subprocess.Popen(['python', 'train.py'])
            bot_status['training'] = True
            return jsonify({'success': True, 'message': 'Training started!'})
        else:
            return jsonify({'success': False, 'message': 'Training already in progress'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/start_ai', methods=['POST'])
def start_ai():
    global ai_process
    try:
        if not bot_status['ai_running']:
            # Check if model exists
            if not os.path.exists('Data/Model/model.json'):
                return jsonify({'success': False, 'message': 'No trained model found. Please train the model first.'})

            ai_process = subprocess.Popen(['python', 'ai.py'])
            bot_status['ai_running'] = True
            return jsonify({'success': True, 'message': 'AI started!'})
        else:
            return jsonify({'success': False, 'message': 'AI already running'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/stop_ai', methods=['POST'])
def stop_ai():
    global ai_process
    try:
        if ai_process:
            ai_process.terminate()
            ai_process = None
        bot_status['ai_running'] = False
        return jsonify({'success': True, 'message': 'AI stopped'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/get_ps99_data')
def get_ps99_data():
    """Fetch PS99 game data from API"""
    try:
        # Fetch eggs data
        eggs_response = requests.get('https://biggamesapi.io/api/collection/eggs')
        pets_response = requests.get('https://biggamesapi.io/api/collection/pets')

        data = {
            'eggs': eggs_response.json().get('data', []) if eggs_response.status_code == 200 else [],
            'pets': pets_response.json().get('data', []) if pets_response.status_code == 200 else [],
            'timestamp': datetime.now().isoformat()
        }

        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/upload_training_file', methods=['POST'])
def upload_training_file():
    """Handle file uploads for training"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': 'No file uploaded'})

        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No file selected'})

        # Create upload directory
        upload_dir = 'Data/Uploads'
        os.makedirs(upload_dir, exist_ok=True)

        # Save file
        filename = file.filename
        filepath = os.path.join(upload_dir, filename)
        file.save(filepath)

        return jsonify({'success': True, 'message': f'File {filename} uploaded successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Upload error: {str(e)}'})

@app.route('/get_recordings')
def get_recordings():
    """Get list of recorded action sequences"""
    try:
        recordings_dir = 'Data/Recordings'
        if not os.path.exists(recordings_dir):
            return jsonify([])

        recordings = []
        for file in os.listdir(recordings_dir):
            if file.endswith('.json'):
                filepath = os.path.join(recordings_dir, file)
                with open(filepath, 'r') as f:
                    data = json.load(f)

                recordings.append({
                    'filename': file,
                    'action_count': len(data),
                    'created': os.path.getctime(filepath)
                })

        return jsonify(recordings)
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/replay_recording', methods=['POST'])
def replay_recording():
    """Replay a specific recording"""
    try:
        data = request.get_json()
        filename = data.get('filename')

        if not filename:
            return jsonify({'success': False, 'message': 'No filename provided'})

        # This would trigger the replay in the PS99 bot
        # For now, just return success
        return jsonify({'success': True, 'message': f'Replaying {filename}'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Replay error: {str(e)}'})

# Check process status periodically
def check_processes():
    global bot_process, dataset_process, training_process, ai_process, recording_process

    while True:
        try:
            # Check dataset process
            if dataset_process and dataset_process.poll() is not None:
                bot_status['dataset_collecting'] = False
                dataset_process = None

            # Check training process
            if training_process and training_process.poll() is not None:
                bot_status['training'] = False
                training_process = None

            # Check AI process
            if ai_process and ai_process.poll() is not None:
                bot_status['ai_running'] = False
                ai_process = None

            # Check PS99 bot process
            if bot_process and bot_process.poll() is not None:
                bot_status['ps99_bot_running'] = False
                bot_process = None

            # Check smart recording process
            if recording_process and not recording_process.is_alive():
                bot_status['recording'] = False
                recording_process = None

            time.sleep(2)
        except Exception as e:
            print(f"Process check error: {e}")
            time.sleep(5)

# Start process monitoring thread
threading.Thread(target=check_processes, daemon=True).start()

# PS99 API Integration
PS99_API_BASE = "https://biggamesapi.io/api"

@app.route('/api/ps99/pets')
def get_ps99_pets():
    try:
        response = requests.get(f"{PS99_API_BASE}/collection/pets")
        if response.status_code == 200:
            return jsonify(response.json())
        else:
            return jsonify({"error": "Failed to fetch pets"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/ps99/eggs')
def get_ps99_eggs():
    try:
        response = requests.get(f"{PS99_API_BASE}/collection/eggs")
        if response.status_code == 200:
            return jsonify(response.json())
        else:
            return jsonify({"error": "Failed to fetch eggs"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/ps99/collections')
def get_ps99_collections():
    try:
        pets_response = requests.get(f"{PS99_API_BASE}/collection/pets")
        eggs_response = requests.get(f"{PS99_API_BASE}/collection/eggs")

        if pets_response.status_code == 200 and eggs_response.status_code == 200:
            return jsonify({
                "pets": pets_response.json().get("data", []),
                "eggs": eggs_response.json().get("data", []),
                "timestamp": datetime.now().isoformat()
            })
        else:
            return jsonify({"error": "Failed to fetch collections"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Enhanced recording functionality
@app.route('/start_smart_recording', methods=['POST'])
def start_smart_recording():
    try:
        data = request.get_json()
        recording_name = data.get('name', 'smart_recording')
        target_action = data.get('target', 'chest_opening')  # chest_opening, pet_hatching, etc.

        # Start recording with AI recognition
        global recording_process
        if recording_process is None or not recording_process.is_alive():
            recording_process = threading.Thread(
                target=smart_record_actions,
                args=(recording_name, target_action)
            )
            recording_process.start()
            bot_status['recording'] = True # Update status
            return jsonify({"status": "Smart recording started", "target": target_action})
        else:
            return jsonify({"status": "Recording already active"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def smart_record_actions(name, target):
    """Enhanced recording with PS99-specific recognition"""
    # This would integrate with your existing recording but add PS99-specific detection
    # For chest opening, pet hatching, rebirth sequences, etc.
    print(f"Starting smart recording for {target}")
    # In a real scenario, this would contain logic to:
    # 1. Capture screen/game state
    # 2. Use AI to recognize game elements (pets, eggs, chests, UI elements)
    # 3. Log actions and states to a file (e.g., Data/Recordings/{name}.json)
    # 4. Simulate user actions if needed for automation testing
    time.sleep(10) # Simulate recording duration
    print(f"Finished smart recording for {target}")


# Area marking for precise automation
@app.route('/mark_game_area', methods=['POST'])
def mark_game_area():
    try:
        data = request.get_json()
        area_type = data.get('type', 'chest_area')  # chest_area, hatch_area, rebirth_area
        coordinates = data.get('coordinates', {})

        # Save area coordinates for precise automation
        areas_file = os.path.join('Data', 'game_areas.json')

        if os.path.exists(areas_file):
            with open(areas_file, 'r') as f:
                areas = json.load(f)
        else:
            areas = {}

        areas[area_type] = {
            "coordinates": coordinates,
            "timestamp": datetime.now().isoformat()
        }

        with open(areas_file, 'w') as f:
            json.dump(areas, f, indent=2)

        return jsonify({"status": f"Area '{area_type}' marked successfully"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/get_game_areas')
def get_game_areas():
    try:
        areas_file = os.path.join('Data', 'game_areas.json')
        if os.path.exists(areas_file):
            with open(areas_file, 'r') as f:
                areas = json.load(f)
            return jsonify(areas)
        else:
            return jsonify({})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Voice command processing
@app.route('/voice_command', methods=['POST'])
def process_voice_command():
    try:
        data = request.get_json()
        command = data.get('command', '').lower()

        response = {"status": "unknown_command"}

        if "open chest" in command or "chest" in command:
            # This would trigger the actual chest opening sequence in your bot
            # For now, we simulate a response
            response = {"status": "executing_chest_opening", "action": "chest_sequence"}
        elif "hatch egg" in command or "egg" in command:
            # This would trigger egg hatching
            response = {"status": "executing_egg_hatching", "action": "hatch_sequence"}
        elif "rebirth" in command:
            # This would trigger rebirth
            response = {"status": "executing_rebirth", "action": "rebirth_sequence"}
        elif "repeat" in command or "replay" in command:
            # This would replay the last recorded sequence
            response = {"status": "replaying_last_action", "action": "repeat_sequence"}
        elif "stop" in command:
            # This would stop all ongoing bot actions
            response = {"status": "stopping_all_actions", "action": "stop"}
        elif "start recording" in command:
            # Example: "start recording chest opening"
            parts = command.split("start recording")
            if len(parts) > 1:
                target = parts[1].strip()
                # Call the start_smart_recording endpoint
                # This is a simplified simulation, in a real app you might use internal calls or queues
                # For demonstration, we just return the command to be processed by the frontend
                response = {"status": "requesting_start_recording", "target": target if target else "chest_opening"}
            else:
                response = {"status": "requesting_start_recording", "target": "chest_opening"} # Default if no target specified
        elif "mark area" in command:
            # Example: "mark area chest_area with coordinates x100 y200 x200 y300"
            # This is complex to parse directly, so a dedicated UI is better
            # For now, we'll just acknowledge the intent
            response = {"status": "requesting_area_marking"}


        return jsonify(response)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Ensure required directories exist
    os.makedirs('Data/Train_Data', exist_ok=True)
    os.makedirs('Data/Model', exist_ok=True)
    os.makedirs('Data/Screenshots', exist_ok=True)
    os.makedirs('Data/Recordings', exist_ok=True)
    os.makedirs('Data/Templates', exist_ok=True)
    os.makedirs('Data', exist_ok=True) # Ensure Data directory exists for game_areas.json

    app.run(host='0.0.0.0', port=5000, debug=True)