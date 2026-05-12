#!/usr/bin/env python3

"""
This test is used to collect data from the color sensor.
It must be run on the robot.
"""

from time import sleep
from utils.brick import EV3ColorSensor, wait_ready_sensors, TouchSensor

COLOR_SENSOR_DATA_FILE = "../data_analysis/color_sensor.csv"

# complete this based on your hardware setup
COLOR_SENSOR = EV3ColorSensor(1)
TOUCH_SENSOR = TouchSensor(2)

wait_ready_sensors(True)  # True = show init messages


def collect_color_sensor_data():
    "Collect color sensor data."

    # Open output file (overwrite each run)
    with open(COLOR_SENSOR_DATA_FILE, "w") as f:
        # Optional header (nice for plotting later)
        f.write("R,G,B\n")

        print("Color sensor collection started.")
        print("Press the touch sensor to record ONE RGB sample each press.\n")

        while True:
            # If touch sensor is pressed, take exactly one sample
            if TOUCH_SENSOR.is_pressed():
                r, g, b = COLOR_SENSOR.get_rgb()

                # Print to terminal
                print(f"RGB = {r}, {g}, {b}")

                # Write to file
                f.write(f"{r},{g},{b}\n")
                f.flush()  # ensures data is saved immediately

                # Debounce: wait until the button is released
                while TOUCH_SENSOR.is_pressed():
                    sleep(0.01)

                # Small delay to avoid accidental double-taps
                sleep(0.05)

            # Small loop delay so we don't max out the CPU
            sleep(0.01)


if __name__ == "__main__":
    collect_color_sensor_data()
