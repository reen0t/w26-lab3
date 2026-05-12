#!/usr/bin/env python3

"""
This test is used to collect data from the ultrasonic sensor.
It must be run on the robot.

(Yes, this is the “make the robot do the flute thing” script.)
"""

# Import the sound helper (Simple Audio wrapper used in ECSE 211)
from utils import sound

# Import BrickPi hardware interfaces (touch sensor, ultrasonic sensor, motor, etc.)
from utils.brick import TouchSensor, EV3UltrasonicSensor, wait_ready_sensors, reset_brick, Motor

# Import sleep so we can pace readings (and avoid the sensor going absolutely crazy fast)
from time import sleep


# ----------------------------
# Global parameters / settings
# ----------------------------

# Default delay between ultrasonic readings (aka “how fast we sample”)
DELAY_SEC = 0.4  # seconds of delay between measurements

# Build the 7 flute notes (DO RE MI FA SOL LA TI) as simple audio sounds.
# duration=0.2 means each note is short and snappy (like a robot flute)
# volume=100 because robots do not believe in quiet.
SOUND1 = sound.Sound(duration=0.2, pitch="C4", volume=100)  # DO
SOUND2 = sound.Sound(duration=0.2, pitch="D4", volume=100)  # RE
SOUND3 = sound.Sound(duration=0.2, pitch="E4", volume=100)  # MI
SOUND4 = sound.Sound(duration=0.2, pitch="F4", volume=100)  # FA
SOUND5 = sound.Sound(duration=0.2, pitch="G4", volume=100)  # SOL
SOUND6 = sound.Sound(duration=0.2, pitch="A4", volume=100)  # LA
SOUND7 = sound.Sound(duration=0.2, pitch="B4", volume=100)  # TI


# ----------------------------
# “Play note” helper functions
# (Yes it’s repetitive, but it’s also very explicit and readable.)
# ----------------------------

def play_sound1():
    "Play a single note. (DO / C4)"
    SOUND1.play()
    SOUND1.wait_done()

def play_sound2():
    "Play a single note. (RE / D4)"
    SOUND2.play()
    SOUND2.wait_done()

def play_sound3():
    "Play a single note. (MI / E4)"
    SOUND3.play()
    SOUND3.wait_done()

def play_sound4():
    "Play a single note. (FA / F4)"
    SOUND4.play()
    SOUND4.wait_done()

def play_sound5():
    "Play a single note. (SOL / G4)"
    SOUND5.play()
    SOUND5.wait_done()

def play_sound6():
    "Play a single note. (LA / A4)"
    SOUND6.play()
    SOUND6.wait_done()

def play_sound7():
    "Play a single note. (TI / B4)"
    SOUND7.play()
    SOUND7.wait_done()


# ----------------------------
# Startup banner (for vibes + debugging)
# ----------------------------

print("Program start.\nWaiting for sensors and motors to turn on...")


# ----------------------------
# Hardware setup
# ----------------------------
# Touch sensor 1: start/stop (emergency stop behavior)
# Ultrasonic sensor: distance -> note
# Touch sensor 2: “speed up mode” (0.4s -> 0.2s)
# Motor D: the drum stick motor (spins forever-ish)

TOUCH_SENSOR = TouchSensor(1)
US_SENSOR = EV3UltrasonicSensor(2)
TOUCH_SENSOR2 = TouchSensor(3)
MOTOR_1 = Motor("D")


# ----------------------------
# Core mapping: distance -> note
# ----------------------------

def play_based_on_sensor(us_data):
    """
    Given the ultrasonic reading (in cm), play the note that matches the interval.

    This is basically the entire flute logic:
      <10  -> C4
      <15  -> D4
      <20  -> E4
      <25  -> F4
      <30  -> G4
      <35  -> A4
      <40  -> B4
      else -> silence
    """

    # If the sensor reading is close, we play low notes.
    # If it's farther, we play higher notes.
    # If it’s too far, we play nothing (because the robot refuses).
    if us_data < 10:
        print(us_data)  # print distance so we can see what’s going on live
        play_sound1()
    elif us_data < 15:
        print(us_data)
        play_sound2()
    elif us_data < 20:
        print(us_data)
        play_sound3()
    elif us_data < 25:
        # (Tiny style note: usually you'd print then play, but either is fine.)
        play_sound4()
        print(us_data)
    elif us_data < 30:
        play_sound5()
        print(us_data)
    elif us_data < 35:
        print(us_data)
        play_sound6()
    elif us_data < 40:
        print(us_data)
        play_sound7()
    else:
        # Out of range => no sound.
        print("No sound played by flute")
        print(us_data)


# ----------------------------
# Wait for BrickPi hardware to be ready
# ----------------------------

wait_ready_sensors(True)
print("Done waiting.")


# ----------------------------
# Main loop function
# ----------------------------

def collect_continuous_us_data():
    """
    Collect continuous data from the ultrasonic sensor between two button presses.

    Flow:
    - Wait for Touch Sensor 1 press (start)
    - Start motor and begin “flute + drum”
    - Keep going until Touch Sensor 1 is pressed again (stop)
    - Always reset safely on exit
    """

    try:
        # 1) WAIT FOR START PRESS
        # Busy-wait loop: we do literally nothing until the user presses TS1.
        # (BrickPi classic: "press to start or we stare into the void forever.")
        while not TOUCH_SENSOR.is_pressed():
            pass  # do nothing while waiting for first button press

        print("Touch sensor pressed")

        # Small delay to avoid accidental double-press / bounce / chaos
        sleep(1)

        # 2) START MOTOR (drum)
        # Start strong then regulate inside loop.
        MOTOR_1.set_power(100)
        print("Starting to play the flute and the drum")

        # Use a local variable for delay so it's super clear what we are sleeping on.
        # (This avoids confusion with the global DELAY_SEC constant.)
        delay_sec = 0.4

        # 3) MAIN LOOP UNTIL STOP PRESS
        while not TOUCH_SENSOR.is_pressed():

            # Keep motor running at steady power (drum vibe).
            MOTOR_1.set_power(50)

            # Debug print so we can see we're in the loop
            print("sensor unlocked")

            # Grab ultrasonic distance in cm
            us_data = US_SENSOR.get_value()

            # Convert that distance into a note and play it
            play_based_on_sensor(us_data)

            # If Touch Sensor 2 is being held: “fast mode” (double tempo)
            # Otherwise: normal mode
            if TOUCH_SENSOR2.is_pressed():
                delay_sec = 0.2
            else:
                delay_sec = 0.4

            # Sleep so we don’t spam readings and so the flute has a stable rhythm
            sleep(delay_sec)

    except BaseException:
        # Catch everything (including Ctrl+C) so we always shut down safely.
        pass

    finally:
        # SAFETY CLEANUP SECTION (very important for BrickPi)
        print("Done the flute")

        # Reset brick to turn off sensors/motors/etc cleanly
        reset_brick()

        # Also explicitly cut motor power 
        MOTOR_1.set_power(0)

        # exit the program (we’re done)
        exit()


if __name__ == "__main__":
    collect_continuous_us_data()
