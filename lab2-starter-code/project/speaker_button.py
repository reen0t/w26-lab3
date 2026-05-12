#!/usr/bin/env python3

"""
Module to play sounds when the touch sensor is pressed.
This file must be run on the robot.

Implement a function that plays a sound when the button (touch sensor) is pressed. In the file
speaker_button.py, implement the function play_sound_on_button_press() that will sample the touch
sensor and play a sound when it is pressed.
The code should contain:
• A while loop that continuously samples the touch sensor.
• An if statement that checks for the touch sensor status.
Hint: You can get the status of the touch sensor by calling “TOUCH_SENSOR.is_pressed()”,
which should return a boolean.
• A call to play_sound() if conditions are met.
"""
 
from utils import sound
from utils.brick import TouchSensor, wait_ready_sensors

SOUND = sound.Sound(duration=0.3, pitch="A4", volume=99)
TOUCH_SENSOR = TouchSensor(1)


wait_ready_sensors() # Note: Touch sensors actually have no initialization time


def play_sound():
    "Play a single note."
    SOUND.play()
    SOUND.wait_done()


def play_sound_on_button_press():
    "In an infinite loop, play a single note when the touch sensor is pressed."
    try:
        while True:
            if TOUCH_SENSOR.is_pressed():
                play_sound()        


    except BaseException as error:  # capture all exceptions including KeyboardInterrupt (Ctrl-C)
        print(error)
        exit()


if __name__=='__main__':
    play_sound()

    # TODO Implement this function
    play_sound_on_button_press()
