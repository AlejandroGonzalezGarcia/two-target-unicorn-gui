import csv
from pathlib import Path
import numpy as np
import os
import queue

def write_csv(participant_id, save_queue, stop_event, folder="results"):
    """
    takes chunks of EEG data from a queue and adds it to a csv file for the specified participant

    parameters
    -----
    participant_id: str
        participant id
    save_queue: queue.Queue 
        queue for threads that holds EEG data
    stop_event: threading.Event
        stop event for threads
    folder: str
        name of folder holding results 
    """
    # TODO: IMPROVE BY CHECKING IF PARTICIPANT ALREADY EXISTS
    # create path to specified folder, do nothing if already exists
    base_dir = Path(__file__).parent
    dir = base_dir / folder / f"{participant_id}"
    dir.mkdir(exist_ok=True)
    file = dir / "eeg.csv"

    # create csv header for unicorn EEG
    header = [
        "EEG1", "EEG2", "EEG3", "EEG4",
        "EEG5", "EEG6", "EEG7", "EEG8",
        "AccX", "AccY", "AccZ", 
        "GyroX", "GyroY", "GyroZ",
        "Battery", "Counter",
        "Timestamp"
    ]

    with open(file, mode='w', newline='') as f:
        # create csv writer
        writer = csv.writer(f)

        # create columns
        writer.writerow(header)
        print(f"Writing eeg data to file: {file}")
        while not stop_event.is_set():
            chunk, timestamps = save_queue.get()
            # print(f"got chunk of size {len(chunk)} from save queue")

            data = np.column_stack((chunk, timestamps))
            writer.writerows(data)
    return

def write_markers(participant_id, marker_queue, stop_event, folder="results"):
    """
    writes markers to a separate csv file. these markers can later be lined up with data collection

    parameters
    -----
    participant_id: str
        participant id
    marker_queue: queue.Queue
        queue that stores markers
    stop_event: threading.Event
        event that signals threads to end processes
    folder: str
        folder where csv file for markers will be stored
    """
    # establish current directory
    base_dir = Path(__file__).parent
    # create path for markers csv file
    dir = base_dir / folder / f"{participant_id}"
    dir.mkdir(exist_ok=True)
    file = dir / "markers.csv"

    # csv header
    header = ["timestamp", "event", "trial"]

    with open(file, mode='w', newline="") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        writer.writeheader()
        print(f"Writing markers to file {file}")
        while not stop_event.is_set():
            # try catch to fetch marker from marker queue
            try:
                marker = marker_queue.get(timeout=0.2)
                # print(f"Got marker from queue: {marker}")
            except queue.Empty: # wait for marker to arrive
                continue
            
            # if marker queue contains nothing, break out of loop
            if marker is None:
                break
        
            # get row data from marker
            row = {
                "timestamp": marker.get("timestamp"),
                "event": marker.get("event"),
                "trial": marker.get("trial"),
            }
            # write to csv
            writer.writerow(row)
            # flush f
            f.flush()





# write_markers(2121, False, False, folder="results")
