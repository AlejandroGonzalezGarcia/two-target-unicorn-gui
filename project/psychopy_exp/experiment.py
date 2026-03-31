from psychopy import visual, event, core
from .trials import Trial
from .parameters import build_config
from .utilities import display_message, save_results

def run_experiment(participant_id="dummy", stop_event=None, marker_queue=None, decode_active=None, decision_queue=None):
    print("Starting PsychoPy Experiment")
    #---- import experiment parameters
    params = build_config()

    #---- create window
    if params.fullscr == True:
        win = visual.Window(
            fullscr=True,
            units=params.units,
            color="grey",
            waitBlanking=True
        )
    else:
        win = visual.Window(
            size=params.window_size,
            units=params.units,
            color="grey",
            waitBlanking=True
        )

    core.wait(0.5)

    # print("getActualFrameRate:", win.getActualFrameRate(nIdentical=20, nMaxFrames=300))
    # print("getMsPerFrame:", win.getMsPerFrame(nFrames=240, showVisual=False))

    #---- intro message
    intro_text = "Welcome!"
    display_message(win, intro_text)

    # create trial list
    trial_list = Trial.create_trials(
        params.trial_num, params.trial_duration, params.stimuli_shapes,
        params.stimuli_size, params.stimuli_freqs, params.stimuli_position,
        params.refresh_hz, win
        )

    #---- run experiment
    results = Trial.run_all_trials(
        trial_list, params.min_trial_duration, win, 
        marker_queue=marker_queue,
        decode_active=decode_active,
        decision_queue=decision_queue
        )
    # def run_all_trials(trial_list, min_trial_duration, win, marker_queue=None, trial_pause=5.0)

    #---- save results
    save_results(participant_id, results)

    #---- end message
    end_text = "Thank you for completing the experiment. Bye!"
    display_message(win, end_text)

    print(results)

    win.close()
    core.quit()

def main():
    run_experiment()

if __name__ == "__main__":
    main()