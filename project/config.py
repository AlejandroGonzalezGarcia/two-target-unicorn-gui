import yaml
from dataclasses import dataclass
from pathlib import Path
from typing import Union

# ----DEFINE DATACLASSES
@dataclass
class StreamConfig:
    max_chunk_size: int
    timeout: float

@dataclass
class BufferConfig:
    buffer_duration: Union[float, int]

@dataclass
class PlotTimeConfig:
    plot_duration: Union[float, int]
    n_channels: int

@dataclass
class ParticipantConfig:
    participant_id: str

# @dataclass
# class PsychopyConfig:


@dataclass
class Config:
    stream: StreamConfig
    buffer: BufferConfig
    plot_time: PlotTimeConfig
    participant: ParticipantConfig

    def validate(self, fs, n_ch):
        """
        parameter validation

        parameters
        --------
        fs: int
            sampling frequency 
        n_ch: int
            number of eeg channels
        """
        # ----STREAM PARAMETER VALIDATION----
        # VALUE VALIDATION
        if self.stream.max_chunk_size <= 0:
            raise ValueError("max stream chunk size must be > 0")
        if self.stream.max_chunk_size > fs:
            raise ValueError("keep sampling chunk size smaller than sampling frequency")

        if self.stream.timeout <= 0:
            raise ValueError("timeout for stream collection must be > 0")
        
        # TYPE VALIDATION
        if not isinstance(self.stream.max_chunk_size, int):
            raise TypeError("max stream chunk size must be an integer of samples")
        if not isinstance(self.stream.timeout, float):
            raise TypeError("timeout for data streaming must be a float")
        
        # ----BUFFER PARAMETER VALIDATION----
        # VALUE VALIDATION
        if self.buffer.buffer_duration <= 0:
            raise ValueError("buffer duration must be > 0")
        
        # TYPE VALIDATION
        if not isinstance(self.buffer.buffer_duration, (float, int)):
            raise TypeError("buffer duration must be a number")
        
        # ----PLOTTING PARAMETER VALIDATION----
        # VALUE VALIDATION
        if self.plot_time.plot_duration <= 0:
            raise ValueError("plot duration time must be > 0")
        if self.plot_time.n_channels <= 0:
            raise ValueError("n_channels for plotting must be > 0 (disable plotting if you do not wish to plot)")
        if self.plot_time.n_channels > n_ch:
            raise ValueError(f"number of channels for plotting must be < {n_ch} for this eeg device")
        if self.plot_time.plot_duration > self.buffer.buffer_duration:
            raise ValueError("plot duration must be < buffer duration. decrease plot duration or increase buffer duration")
        
        # TYPE VALIDATION
        if not isinstance(self.plot_time.plot_duration, (int, float)):
            raise TypeError("plot duration must be a number")
        if not isinstance(self.plot_time.n_channels, int):
            raise TypeError("number of channels must be a integer")

        # ----PARTICIPANT PARAMETER VALIDATION----
        # VALUE VALIDATION
        if len(self.participant.participant_id) == 0:
            raise ValueError("participant ID must not be an empty string")
        
        # TYPE VALIDATION
        if not isinstance(self.participant.participant_id, str):
            raise TypeError("participant ID must be a string. if numbers only, please wrap in \"\"")


# --------LOAD PARAMETERS
def load_config(fs, n_ch) -> Config:
    """
    loads parameters from config.yaml

    paremeters
    ------
    fs: int
        eeg sampling frequency
    n_ch: int
        number of eeg channels
    """
    path = Path("config.yaml")

    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    
    with open(path, 'r') as f:
        data = yaml.safe_load(f)

    # create Config object by accessing values of data dictionary
    config = Config(
        stream=StreamConfig(**data['stream']),
        buffer=BufferConfig(**data['buffer']),
        plot_time=PlotTimeConfig(**data['plot_time']),
        participant=ParticipantConfig(**data['participant'])
    )

    # validate parameters
    config.validate(fs, n_ch)
    return config


config = load_config(250, 8)
print(config)