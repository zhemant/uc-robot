import time
import sys
import threading
from pynput import keyboard
sys.path.insert(0, '/home/ubuntu/uc-robot/unitree_sdk2_python')
from unitree_sdk2py.core.channel import ChannelFactoryInitialize
from unitree_sdk2py.go2.sport.sport_client import SportClient
from unitree_sdk2py.comm.motion_switcher.motion_switcher_client import MotionSwitcherClient
from unitree_sdk2py.utils.thread import RecurrentThread

# Speed settings
SLOW_SPEED = {
    'vx_forward': 0.2,
    'vx_backward': -0.2,
    'vyaw_left': 0.3,
    'vyaw_right': -0.3
}

FAST_SPEED = {
    'vx_forward': 0.4,
    'vx_backward': -0.4,
    'vyaw_left': 0.5,
    'vyaw_right': -0.5
}

class MovementState:
    IDLE = 0
    FORWARD = 1
    BACKWARD = 2
    TURN_LEFT = 3
    TURN_RIGHT = 4
    
    def __init__(self):
        self.state = self.IDLE
        self.vx = 0.0
        self.vy = 0.0
        self.vyaw = 0.0
        self.is_fast = False
        self.lock = threading.Lock()
    
    def set_movement(self, state, vx, vy, vyaw, is_fast=False):
        with self.lock:
            self.state = state
            self.vx = vx
            self.vy = vy
            self.vyaw = vyaw
            self.is_fast = is_fast
    
    def get_movement(self):
        with self.lock:
            return self.state, self.vx, self.vy, self.vyaw, self.is_fast
    
    def reset(self):
        with self.lock:
            self.state = self.IDLE
            self.vx = 0.0
            self.vy = 0.0
            self.vyaw = 0.0
            self.is_fast = False

class MovementCommandThread(RecurrentThread):
    def __init__(self, sport_client, movement_state):
        super().__init__(interval=0.4, target=self.send_command, name="movement_controller")
        self.sport_client = sport_client
        self.movement_state = movement_state
        self._stop_event = threading.Event()
    
    def send_command(self):
        state, vx, vy, vyaw, is_fast = self.movement_state.get_movement()
        if state != self.movement_state.IDLE:
            self.sport_client.Move(vx, vy, vyaw)
    
    def stop(self):
        self._stop_event.set()
        self.Wait(timeout=1.0)

class KeyboardController:
    def __init__(self):
        self.sport_client = None
        self.msc = None
        self.movement_state = MovementState()
        self.movement_thread = None
        self.key_states = {}
        self.shift_pressed = False
    
    def Init(self):
        ChannelFactoryInitialize(0, sys.argv[1] if len(sys.argv) > 1 else None)
        
        self.sport_client = SportClient()
        self.sport_client.SetTimeout(5.0)
        self.sport_client.Init()
        
        self.msc = MotionSwitcherClient()
        self.msc.SetTimeout(5.0)
        self.msc.Init()
        
        self.movement_thread = MovementCommandThread(self.sport_client, self.movement_state)
    
    def release_sport_mode(self):
        status, result = self.msc.CheckMode()
        while result.get('name'):
            self.sport_client.StandDown()
            self.msc.ReleaseMode()
            time.sleep(1)
            status, result = self.msc.CheckMode()
    
    def start_movement(self, state, vx, vy, vyaw, is_fast=False):
        self.movement_state.set_movement(state, vx, vy, vyaw, is_fast)
        if not self.movement_thread._stop_event.is_set():
            self.movement_thread.Start()
    
    def stop_movement(self):
        self.movement_state.reset()
        self.sport_client.StopMove()
        self.sport_client.BalanceStand()
    
    def on_press(self, key):
        try:
            if hasattr(key, 'char') and key.char in ['w', 'a', 's', 'd']:
                self.key_states[key.char] = True
            elif key == keyboard.Key.shift or key == keyboard.Key.shift_r:
                self.shift_pressed = True
        except AttributeError:
            pass
    
    def on_release(self, key):
        try:
            if hasattr(key, 'char') and key.char in ['w', 'a', 's', 'd']:
                self.key_states[key.char] = False
                
                if key.char == 'w':
                    self.stop_movement()
                elif key.char == 's':
                    self.stop_movement()
                elif key.char == 'a':
                    self.stop_movement()
                elif key.char == 'd':
                    self.stop_movement()
            
            elif key == keyboard.Key.shift or key == keyboard.Key.shift_r:
                self.shift_pressed = False
            
            elif key == keyboard.Key.space or (hasattr(key, 'char') and key.char == 'q'):
                self.stop_movement()
                return False
            
            elif key == keyboard.Key.esc:
                self.stop_movement()
                return False
        
        except AttributeError:
            pass
    
    def start(self):
        with keyboard.Listener(on_press=self.on_press, on_release=self.on_release) as listener:
            listener.join()

if __name__ == "__main__":
    print("WARNING: Please ensure there are no obstacles around the robot while running this example.")
    input("Press Enter to continue...")
    
    controller = KeyboardController()
    controller.Init()
    controller.release_sport_mode()
    
    print("\n" + "="*50)
    print("Keyboard Control for GO2 Robot")
    print("="*50)
    print("\nControls:")
    print("  W        : Move forward (slow)")
    print("  S        : Move backward (slow)")
    print("  A        : Turn left (slow)")
    print("  D        : Turn right (slow)")
    print("  Shift+W  : Move forward (fast)")
    print("  Shift+S  : Move backward (fast)")
    print("  Shift+A  : Turn left (fast)")
    print("  Shift+D  : Turn right (fast)")
    print("  Space/ESC: Emergency stop & Balance stand")
    print("  B        : Balance stand manually")
    print("  Q        : Quit program")
    print("\nNote: Release any WASD key to stop and return to balance stand")
    print("="*50 + "\n")
    
    try:
        controller.start()
    except KeyboardInterrupt:
        controller.stop_movement()
        print("\nProgram interrupted by user")
    
    print("Exiting...")
