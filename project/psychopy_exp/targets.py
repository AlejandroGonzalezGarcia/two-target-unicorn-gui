import numpy as np
from psychopy import visual

class Target:
    target_list = []
    def __init__(self, shape, size, win):
        self.shape = shape
        self.size = size
        self.win = win
        # self.refresh_rate = refresh_rate

        Target.target_list.append(self)

    def draw_target(self):
        if self.shape == "square":
            visual.Rect(
                self.win,
                width=self.size[0],
                height=self.size[1],
                pos=self.position,
                fillColor="white",
            ).draw()
        elif self.shape == "circle":
            visual.Circle(
                win=self.win,
                radius=self.size,
                pos=self.position,
                fillColor="white"
            ).draw()
        elif self.shape == "triangle":
            visual.Polygon(
                win=self.win,
                edges=3,
                radius=self.size,
                pos=self.position,
                fillColor="white"
            ).draw()

    def is_on_this_frame(self, frameN, frames_per_cycle):
        # determines whether the target is on in the current frame
        half_period = int((frames_per_cycle / 2))

        # we will start counting from frame = 0 
        phase = frameN % int(frames_per_cycle)

        # return true if we are at the first half of the cycle (the ON phase)
        return phase < half_period


        
    


    

    

    
