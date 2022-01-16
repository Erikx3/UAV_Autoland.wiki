The communication between the Raspberry Pi and the Pixhawk works via the RTPS/DDS interface. For implementation manual, see [PX4 Manual](https://docs.px4.io/master/en/ros/ros2_comm.html).

## Current status
We were able to establish the connection, using the UART interface of the RPi and the Pixhawk.

### Hardware Setup
To connect the pixhawk and the raspberry pi, use the enclosed cable. On the pixhawk side, it is pluggend into the TELEM1 port and on the raspberry pi side, use one of the four usb ports. \
Only connect the cable to the raspberry pi, when the raspberry pi is fully booted!!! When the cable is connected prior to the booting process, the raspberry pi will not be able to start. Until now, the reason for this is not known.

### Software Setup
#### Pixhawk
At first, the correct Firmware must be installed on the Pixhawk. Usually this should be done already. If not, follow these steps:
1. [Install Toolchain on Linux](https://docs.px4.io/master/en/dev_setup/dev_env_linux_ubuntu.html). It says that Ubuntu 20 is not supported, but it does work, so no worry. You can also do this in a virtual machine.
2. [Install RTPS/DDS](https://docs.px4.io/master/en/dev_setup/fast-dds-installation.html). It is needed to build the proper PX4 Target.
3. Clone Repository:\
`git clone https://github.com/PX4/PX4-Autopilot.git --recursive -b release/1.11`
4. Build Target and upload:\
`make px4_fmu-v5_rtps upload`

If the correct Firmware is installed, type the following command into the NuttShell to start the transmission:\
`micrortps_client start -t UART -d /dev/ttyS3`\
When the phyiscal Interface is changed, the device '/dev/ttyS3' must be adjusted. Therefore, see [this](https://docs.px4.io/master/en/hardware/serial_port_mapping.html) site.

#### Raspberry Pi 4
The Ubuntu 20 SD Cards from Maarten are already set up. \
To start the rtps agent, run the command. \
`micrortps_agent start -t UART -d /dev/USB0`\
This is tested for a setup where only a mouse, a keyboard and the pixhawk were connected to the raspberry pi. If other devices are connected, it may be, that the device path for the pixhawk is different (e.g. /dev/USB1). \
The given command starts the rtps agent program which handles the connection. To see if the setup works correctly, start the example code. Therefore, open a new terminal and source the ROS2 workspace:\
`source ~/px4_ros_com_ros2/install/setup.sh`\
Then, start the supplied program:\
`ros2 launch px4_ros_com sensor_combined_listener.launch.py`\
If it shows the realistic and timely changing measurements, the communication works. \
\
See [here](https://docs.px4.io/master/en/ros/ros2_comm.html#ros-2-example-applications) for more information on how to read and write data via the rtps interface.

## Next Steps
- [x] Evaluate other ways for physical connection