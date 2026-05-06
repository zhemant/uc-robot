# Keyboard Control for GO2 Robot

## Location
`/home/ubuntu/uc-robot/unitree_sdk2_python/keyboard_walk/`

## Setup

```bash
cd /home/ubuntu/uc-robot/unitree_sdk2_python/keyboard_walk
pip install pynput cyclonedds
```

## Usage

Run the keyboard control script:

```bash
python3 keyboard_control.py
```

Or use the shell script:

```bash
./run.sh
```

## Controls

### Slow Movement (Default)
| Key | Action |
|-----|--------|
| **W** | Move forward (0.2 m/s) |
| **S** | Move backward (-0.2 m/s) |
| **A** | Turn left (0.3 rad/s) |
| **D** | Turn right (-0.3 rad/s) |

### Fast Movement (Hold Shift)
| Key | Action |
|-----|--------|
| **Shift+W** | Move forward (0.4 m/s) |
| **Shift+S** | Move backward (-0.4 m/s) |
| **Shift+A** | Turn left (0.5 rad/s) |
| **Shift+D** | Turn right (-0.5 rad/s) |

### Command Keys
| Key | Action |
|-----|--------|
| **Space/ESC** | Emergency stop + Balance stand |
| **B** | Manual Balance stand |
| **Q** | Quit program |

## Behavior

- **Hold a key**: Robot moves continuously
- **Release a key**: Robot stops + enters Balance stand
- **Turn in place**: A/D only rotate (no linear movement)

## Safety

- Robot returns to balanced stand after every movement
- Emergency stop available via Space/ESC
- Always ensure clear space before running
