import json
import numpy as np
from pathlib import Path
from dataclasses import dataclass
from typing import List

###########---PROCESSES PARAMETERS AND HANDLES ANY ERRORS

##### define config Class #####
@dataclass(frozen=True)
class Config:
    refresh_hz: int
    resolution: List[int]
    window_size: List[int]
    fullscr: bool
    units: str

    trial_duration: float
    trial_num: int
    min_trial_duration: float
    waveform: str
    phase_offset: List[int]

    stimuli_num: int
    stimuli_shapes: List[str]
    stimuli_freqs: List[int]
    stimuli_position: List[List[int]]
    stimuli_size: List[List[int]]

##### handling functions ######
def require_int(x, name):
    if not isinstance(x, (int)):
        raise TypeError(f"{name} must be an integer. input was {x}")

def require_num(x, name):
    if not isinstance(x, (float, int)):
        raise TypeError(f"{name} must be a number (int/float). input was {x}")

def require_array(x, name):
    if not isinstance(x, (list, np.array)):
        raise TypeError(f"{name} must be a list or an array. input: {x}")

def require_array_of_ints(x, name):
    if not isinstance(x, (list, np.array)):
        raise TypeError(f"{name} must be a list or an array. input: {x}")
    for i in range(len(x)-1):
        if not isinstance(x[i], int):
            raise TypeError(f"every index in {x} must be an int. index {i} is {x[i]}.")

def require_array_of_nums(x, name):
    if not isinstance(x, (list, np.array)):
        raise TypeError(f"{name} must be a list or an array. input: {x}")
    for i in range(len(x)-1):
        if not isinstance(x[i], (int, float)):
            raise TypeError(f"every index in {x} must be an int. index {i} is {x[i]}.")
        
def require_bool(x, name):
    if not isinstance(x, bool):
        raise TypeError(f"{name} must be a boolean value. input: {x}")
    
def require_string(x, name):
    if not isinstance(x, str):
        raise TypeError(f"{name} must be a string. input: {x}")
    
def require_array_of_strings(x, name):
    if not isinstance(x, (list)):
        raise TypeError(f"{name} must be a list. input: {x}")
    for i in range(len(x)-1):
        if not isinstance(x[i], str):
            raise TypeError(f"{name} must be contain strings. index {i} is {x[i]}")
    
def build_config(params_name='parameters') -> Config:
    # directory where current file lives
    base_dir = Path(__file__).parent

    # path to parameters file
    params_path = base_dir / f"{params_name}.json"
    # print(f"path to parameters file: {params_path}")

    # try catch to open file
    try: 
        with open(f'{params_path}', 'r') as file:
            params = json.load(file)
    except FileNotFoundError:
        print("JSON parameters file not found")
    except json.JSONDecodeError:
        print("Failed to decode parameters JSON from file")



    monitor_params, ssvep_params, stimulus_params = params["monitor"], params["ssvep"], params["stimulus"]

    ##### handle monitor parameters ####
    require_int(monitor_params["refresh_rate"], "refresh rate")
    require_array_of_ints(monitor_params["resolution"], "resolution")
    require_array_of_ints(monitor_params["window_size"], "window size") 
    require_bool(monitor_params["fullscr"], "fullscreen")
    require_string(monitor_params["units"], "units")

    # ensure resolution is an array of length 2
    if len(monitor_params["resolution"]) != 2:
        raise ValueError("Monitor resolution must be an array of length 2")

    # ensure window size is an array of length 2
    if len(monitor_params["window_size"]) != 2:
        raise ValueError("window size must be an array of length 2")

    # make sure units are either "pix" or "pix" or "deg"
    if (monitor_params["units"] != "pix" and monitor_params["units"] != "deg"):
        raise ValueError("units must be either 'pix' or 'deg'")


    ##### handle ssvep parameters ####
    require_num(ssvep_params["trial_duration"], "trial duration")
    require_array_of_ints(ssvep_params["phase_offset"], "phase offset")
    require_string(ssvep_params["waveform"], "waveform")
    require_num(ssvep_params["min_trial_duration"], "minimum trial duration")

    # make sure waveform is square or sinusoid ***WE CAN ONLY HANDLE SQUARE RIGHT NOW***
    if (ssvep_params["waveform"] != "square" and ssvep_params["waveform"] != "sine"):
        raise ValueError("waveform must be either 'square' or 'sine'")

    ##### stimulus parameters #####
    require_int(stimulus_params["stimuli_num"], "stimuli numbers")
    require_array_of_strings(stimulus_params["stimuli_shapes"], "stimuli shapes")
    require_array_of_ints(stimulus_params["stimuli_frequencies"], "stimuli frequencies")

    # make sure size of shape, frequency, position, and size arrays are all the same and equal to stimuli number
    if not (stimulus_params["stimuli_num"] == len(stimulus_params["stimuli_shapes"]) == len(stimulus_params["stimuli_frequencies"])
            == len(stimulus_params["stimuli_position"]) == len(stimulus_params["stimuli_size"])):
        raise ValueError("Stimuli number must equal the dimensions of arrays for shapes, frequencies, position, and size")

    # make sure frequencies are frame-locked
    for stim_freq in stimulus_params["stimuli_frequencies"]:
        if monitor_params["refresh_rate"] % stim_freq != 0:
            raise ValueError(f"all stimulus frequencies must be integer divisors of refresh rate.\
                             \nmonitor refresh rate: {monitor_params['refresh_rate']}\
                             \nfrequency that raised error: {stim_freq}")

    return Config( 
        refresh_hz=monitor_params["refresh_rate"],
        resolution=monitor_params["resolution"],
        window_size=monitor_params["window_size"],
        fullscr=monitor_params["fullscr"],
        units=monitor_params["units"],
        trial_duration=ssvep_params["trial_duration"],
        phase_offset=ssvep_params["phase_offset"],
        waveform=ssvep_params["waveform"],
        min_trial_duration=ssvep_params["min_trial_duration"],
        stimuli_num=stimulus_params["stimuli_num"],
        stimuli_shapes=stimulus_params["stimuli_shapes"],
        stimuli_freqs=stimulus_params["stimuli_frequencies"],
        stimuli_position=stimulus_params["stimuli_position"],
        stimuli_size=stimulus_params["stimuli_size"],
        trial_num=ssvep_params["trial_num"]
    )
