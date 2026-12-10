# Diana GELLO with ROS 2

This workspace provides calibration and ROS 2 joint-state publishing for Diana GELLO. Use the separate Diana driver and follower controller to connect a real robot. The following instructions cover single-arm and dual-arm setups.

## Setup Environment

### Option 1: Diana Labs Container

For a containerized setup, use the Diana deployment in Labs. From the Labs repository, start the deployment that matches the hardware, such as `deployments/diana3_single_example`, `deployments/diana7g2_single_example`, or `deployments/diana7g2_duo_example`. Configure the station's GELLO ports, robot IPs, and robot model before running `task start` in that deployment directory.

The quick-start commands below are for standalone ROS 2 use. When Labs is running, use its GELLO and robot services and keep the station's topic routing. Do not start a second publisher on a serial port already in use by Labs.

### Option 2: Local Setup

#### Prerequisites

- The local examples use ROS 2 Jazzy and `colcon`. See the [ROS 2 Jazzy installation guide](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html).
- To connect a real Diana robot, install [diana_ros2](https://github.com/AgileRobots-APAC/diana_ros2) and [diana_follower_controllers](https://github.com/AgileRobots-APAC/diana_follower_controllers) for the same ROS 2 distribution. Build the Diana SDK for the actual robot model. Publishing GELLO data alone does not require the robot driver.
- If using a Robotiq gripper, install its bringup package or use the Labs gripper service.

#### Further Dependency Installations

Install the [Python requirements](requirements.txt) and NumPy for the Python environment used by the GELLO package. If you use a virtual environment for calibration, use the same Python version as ROS 2 and make sure it can import the ROS 2 modules. In each terminal, source ROS 2 and the workspace for the packages you use.

## Getting Started - Pre-assembled Diana GELLO Single

Use two terminals with the Jazzy `diana_ros2` workspace built for Diana3 sourced in both. Check that `ros2 pkg prefix diana_bringup` returns an installation path.

- In [diana_gello_single.yaml](src/diana_gello_state_publisher/config/diana_gello_single.yaml), set `com_port` to the GELLO serial ID, set `robot_type: diana3`, and enter the calibration values.
- Copy the Diana3 robot configuration from the follower controller submodule:

  ```bash
  cd /workspace/ros2
  cp -n src/diana_follower_controllers/config/diana3_gello_joint_follower.yaml diana_robot_single.yaml
  ```

- In `diana_robot_single.yaml`, set `robot_ip` to the robot's IP, set `mock_hardware: false` for real hardware, and set `activate_controller: false`. Keep `namespace: ""` and `target_topic_name: gello/joint_states`.
- Build the packages and start GELLO in terminal 1:

  ```bash
  cd /workspace/ros2
  colcon build --packages-select diana_gello_state_publisher diana_follower_controllers && \
    source install/setup.bash && \
    ros2 launch diana_gello_state_publisher main.launch.py config_file:=diana_gello_single.yaml
  ```

- Start the Diana follower in terminal 2:

  ```bash
  cd /workspace/ros2
  source install/setup.bash
  ros2 launch diana_follower_controllers follower.launch.py \
    config_file:="$PWD/diana_robot_single.yaml"
  ```

- Verify joint order and direction on `/gello/joint_states` before [activating the controller](#2-launch-the-diana-follower-controller).

## Getting Started - Pre-assembled Diana GELLO Duo

Use two terminals with the Jazzy `diana_ros2` workspace built for Diana7G2 sourced in both. Check that `ros2 pkg prefix diana_bringup` returns an installation path.

- In [diana_gello_duo.yaml](src/diana_gello_state_publisher/config/diana_gello_duo.yaml), set separate GELLO serial IDs and calibration values for `LEFT` and `RIGHT`. Set `robot_type: diana7g2` on both sides.
- Copy the Diana7G2 dual-arm robot configuration from the follower controller submodule:

  ```bash
  cd /workspace/ros2
  cp -n src/diana_follower_controllers/config/diana7g2_gello_joint_follower.yaml diana_robot_duo.yaml
  ```

- In `diana_robot_duo.yaml`, set each robot's `robot_ip`, set `mock_hardware: false` for real hardware, and set `activate_controller: false` for both arms. Keep the `left` and `right` namespaces and `target_topic_name: gello/joint_states`.
- Build the packages and start both GELLO publishers in terminal 1:

  ```bash
  cd /workspace/ros2
  colcon build --packages-select diana_gello_state_publisher diana_follower_controllers && \
    source install/setup.bash && \
    ros2 launch diana_gello_state_publisher main.launch.py config_file:=diana_gello_duo.yaml
  ```

- Start both Diana followers in terminal 2:

  ```bash
  cd /workspace/ros2
  source install/setup.bash
  ros2 launch diana_follower_controllers follower.launch.py \
    config_file:="$PWD/diana_robot_duo.yaml"
  ```

- Verify joint order and direction independently on `/left/gello/joint_states` and `/right/gello/joint_states` before [activating the controllers](#2-launch-the-diana-follower-controller).

## Detailed Launch Routine and Configuration

### 1. **Run the GELLO Publisher**  
#### Step 1: Determine the port IDs of your communication converters
      
To proceed, you need to know the port IDs of your communication converters (U2D2 or OpenRB-150).
This can be determined by running:

```bash
ls /dev/serial/by-id
```

Example output:
- U2D2: `usb-FTDI_USB__-__Serial_Converter_FT7WBG6` 
- OpenRB-150: `usb-ROBOTIS_OpenRB-150_2B375CB3503059384C2E3120FF053624-if00`

Use the ID to update `com_port` in the matching Diana configuration under `ros2/src/diana_gello_state_publisher/config/`. Enter the device name in YAML, without the `/dev/serial/by-id/` prefix. For dual-arm setups, put each device ID in the matching `LEFT` or `RIGHT` section.

Build the publisher from the repository root so the package is available to the calibration script:

```bash
cd ros2
colcon build --packages-select diana_gello_state_publisher
source install/setup.bash
```

#### Step 2: Configure the assembly offsets of your GELLO

A pre-assembled Diana GELLO can use an existing calibration if it matches the device and mounting. Verify the reported joint positions and directions before enabling the follower. Otherwise, calibrate the device using the steps below.

- `joint_signs`: Direction of each arm joint. The standard Diana GELLO mounting uses `1 -1 1 1 1 -1 1`.
- `assembly_offsets`: Assembly offsets printed by the calibration script.
- `gripper_range_rad`: Raw motor angles for the closed and open positions, in that order, when the GELLO has a gripper.

Use `get_offsets.py` under `ros2/src/diana_gello_state_publisher/scripts/`. Stop any other GELLO process using the serial port before running it.

1. Move the GELLO arms to the reference pose for their mounting and hold the GELLO gripper open, if fitted.

    <p align="left">
      <img src="../imgs/franka_gello_single_v05_annotated.jpg" height="300px"/>
      <img src="../imgs/franka_gello_duo_v05_annotated.jpg" height="300px"/>
    </p>

2. Run the script for the applicable mounting. The examples use `diana7g2`; use `diana3` for a Diana3. The reference joint angles are in radians, in J1–J7 order. Pass the full serial path to `--port`. Replace `/workspace` with the path to this repository when running locally.

    - Single arm (standard mounting):
      ```bash
      cd /workspace/ros2/src/diana_gello_state_publisher/scripts/
      python3 get_offsets.py \
          --robot-type diana7g2 \
          --start-joints 0 0 0 1.571 0 1.571 0 \
          --joint-signs 1 -1 1 1 1 -1 1 \
          --baudrate 57600 \
          --port "/dev/serial/by-id/<your_com_port_id>"
      ```

    - Dual arm left (side mounting):
      ```bash
      cd /workspace/ros2/src/diana_gello_state_publisher/scripts/
      python3 get_offsets.py \
          --robot-type diana7g2 \
          --start-joints -1.58 -0.79 1.80 2.76 1.48 1.64 -1.52 \
          --joint-signs 1 -1 1 1 1 -1 1 \
          --baudrate 57600 \
          --port "/dev/serial/by-id/<your_left_com_port_id>"
      ```

    - Dual arm right (side mounting):
      ```bash
      cd /workspace/ros2/src/diana_gello_state_publisher/scripts/
      python3 get_offsets.py \
          --robot-type diana7g2 \
          --start-joints 1.57 -0.79 -1.80 2.76 -1.57 1.64 1.52 \
          --joint-signs 1 -1 1 1 1 -1 1 \
          --baudrate 57600 \
          --port "/dev/serial/by-id/<your_right_com_port_id>"
      ```

Copy the printed calibration values into `diana_gello_single.yaml` or `diana_gello_duo.yaml` under `ros2/src/diana_gello_state_publisher/config/`, or into an external copy of the template. For dual-arm setups, write each result to the matching `LEFT` or `RIGHT` section. Enter numeric values only if the script displays angles as `np.float64(...)`.

If the Dynamixel chain already runs at `115200` or `1000000`, pass that rate to `--baudrate` and use the same rate in YAML. The script defaults to `57600` and does not scan. If the GELLO has no gripper motor, use `--no-gripper` and set `gripper: false` in YAML.

Rebuild the Diana GELLO package after editing a template under the package's `config/` directory:

```bash
cd /workspace/ros2
colcon build --packages-select diana_gello_state_publisher
source install/setup.bash
```

An external configuration loaded by absolute path does not require a rebuild.

#### Step 3: Launch the GELLO publisher:

Use a configuration from `src/diana_gello_state_publisher/config/` or pass an absolute path to an edited copy.

```bash
# Single arm
ros2 launch diana_gello_state_publisher main.launch.py config_file:=diana_gello_single.yaml

# Dual arm (run instead of the single-arm command)
ros2 launch diana_gello_state_publisher main.launch.py config_file:=diana_gello_duo.yaml
```

The default is `diana_gello_single.yaml` when `config_file` is omitted. In a second terminal with the workspace sourced, verify the output for your setup before enabling follower motion:

```bash
# Single arm
ros2 topic echo /gello/joint_states --once
```

```bash
# Dual arm
ros2 topic echo /left/gello/joint_states --once
ros2 topic echo /right/gello/joint_states --once
```

Check all seven positions and move the GELLO joints one at a time to verify the order and direction. In a dual-arm setup, confirm that each device changes only the corresponding side.

**Configuration parameters:**

- `com_port`: device ID from `/dev/serial/by-id/`, without the directory prefix
- `namespace`: empty for single arm; `left` or `right` for dual arm; match the corresponding follower
- `robot_type`: Diana model, such as `diana3`, `diana7`, or `diana7g2`
- `num_arm_joints`: `7` for the Diana arm configurations
- `joint_signs`: seven signs, in J1–J7 order, as used during calibration
- `gripper`: whether a gripper motor is connected to the GELLO handle
- `assembly_offsets`: seven calibration offsets, in J1–J7 order
- `gripper_range_rad`: raw motor angles for the closed and open positions, in that order
- `baudrate`: XL330 serial baud (`57600` factory, `115200`, or `1000000`). Omitted keys default to `57600`. EEPROM is written only if the live chain baud differs from this value.
- `publishing_rate`: ROS joint-state timer in Hz (any integer ≥ 1). Recommended values in the table below. Omitted keys default to `25`.
- Dynamixel control parameters: `dynamixel_...` (see below)

**Baud rate and publish rate:**

The publisher scans `(desired, 115200, 57600, 1000000)` until every expected ID answers `model_number`. If live baud differs from YAML `baudrate`, it SyncWrites EEPROM `baud_rate` and reopens at the desired rate. Mixed-baud chains abort with no write. Package YAML stays factory `57600` / `25` so stock GELLOs are unchanged.

| `baudrate` | Unique-Hz ceiling | Warn threshold | Recommended `publishing_rate` |
|---|---|---|---|
| `57600` | ~25 | 25 | **25** (factory; no EEPROM write) |
| `115200` | ~55 | 50 | **30** or **50** |
| `1000000` | ~135 | 100 | **100** |

The table is recommended, not an enum. `publishing_rate` may be any integer ≥ 1 (e.g. `115200` → `40`). Above the warn thresholds (25 / 50 / 100) the node still starts and republishes the last sample due to the baudrate speed ceiling. `latency_timer=1` is recommended for 50 Hz at 115200 and 100 Hz at 1 Mbps (Linux FTDI default is 16 ms). See [Troubleshooting](#the-movement-of-the-follower-robot-is-slightly-jerky).

**Virtual Springs and Dampers:**<a name="virtual-springs-dampers"></a>

Each Dynamixel motor has an internal PID controller that can be configured to behave like a virtual spring and damper. Damping is useful to prevent the operator from moving the GELLO arm faster than the real robot can follow. The spring-like behavior allows to support individual joints that could sag to an unwanted position when having 7 degrees of freedom.

This is done by setting the following parameters in the configuration file. Each parameter is an array, where each value corresponds to a GELLO joint in ascending order. The gripper, if enabled, is the last entry (e.g. 8 values for 7 arm joints plus gripper). Use one entry per connected motor.

  - `dynamixel_torque_enable`: Enable (1) / disable (0) torque of a joint. Must be enabled for the other control parameters to take effect.
  - `dynamixel_goal_position`: Goal positions in radians. For arm joints, these are the desired joint angles of the robot (same as the published joint states). For the gripper, it is the raw motor angle, i.e. a value within `gripper_range_rad`.
  - `dynamixel_kp_p`: Proportional gains. Determines the rotary spring-like behavior. Sensible values: 0 to ~1000.
  - `dynamixel_kp_i`: Integral gains. Recommended to be 0 for all joints.
  - `dynamixel_kp_d`: Derivative gains. Determines the damping behavior. Sensible values: 0 to ~1000.

When the GELLO publisher is started, these parameters are used to configure the Dynamixel motors. The motors then operate in their internal "Current-based Position Control" mode with a current limit set to 600mA. Check the [Dynamixel documentation](https://emanual.robotis.com/docs/en/dxl/x/xl330-m288/) for more information on the control parameters.

> ⚠️ **Warning for OpenRB-150:**  
> If using the OpenRB-150 instead of the U2D2 communication converter, do not enable torque until an external 5V power supply is connected to the board's power terminal and the jumper is set to "VIN(DXL)". Using USB power for torque operation may damage your computer's USB port.
> Please refer to the [OpenRB-150 manual](https://emanual.robotis.com/docs/en/parts/controller/openrb-150/#when-running-5v-dynamixel-with-the-usb-power) for more information.

The Diana templates leave torque disabled by default. For passive operation, keep every `dynamixel_torque_enable` entry at zero.

### 2. **Launch the Diana Follower Controller**

Install and source `diana_ros2` and `diana_follower_controllers`. Prepare a flat Diana robot configuration for a single arm or separate `LEFT` and `RIGHT` sections for dual arm. Use the actual robot IPs and robot model. Keep `activate_controller: false` and include `joint_follower_controller` in `controller_names`.

```bash
ros2 launch diana_follower_controllers follower.launch.py \
  config_file:=/path/to/diana_robot.yaml
```

**Configuration parameters:**

- `robot_type` must match the GELLO configuration and the Diana SDK build. In dual-arm setups, set `namespace` to `left` and `right` respectively.
- For standalone use, set `target_topic_name: gello/joint_states`. In Labs, use the deployment configuration and keep its relay to `follower/gello/joint_states` in the appropriate namespace.
- `sync_after_activation: true` allows the follower to move to the GELLO pose on activation. Verify the GELLO joint positions and directions, align it near the robot's current pose, and clear the motion area before activating the controller.

After these checks, activate the controllers for your setup from a sourced terminal:

```bash
# Single arm
ros2 control switch_controllers -c /controller_manager \
  --activate joint_follower_controller --strict
```

```bash
# Dual arm
ros2 control switch_controllers -c /left/controller_manager \
  --activate joint_follower_controller --strict
ros2 control switch_controllers -c /right/controller_manager \
  --activate joint_follower_controller --strict
```

### 3. **Launch the Gripper Manager**

Skip this step if the Diana robot has no gripper to control. For a Robotiq 2F-85 in a standalone setup, source the workspace providing `robotiq_gripper_bringup` and pass the path to your Robotiq configuration:

```bash
ros2 launch robotiq_gripper_bringup robotiq_gripper_controller_client.launch.py \
  config_file:=/path/to/config_robotiq_gripper.yaml
```

In a Labs deployment, use its `robotiq-gripper` service and configure `config_robotiq_gripper.yml` in the station directory.

**Configuration parameters:**

- `namespace`: for direct use with the Diana GELLO publisher, set `gripper` for a single arm or `left/gripper` and `right/gripper` for dual arm. In Labs, use the gripper namespaces in the deployment configuration.
- `com_port`: use the serial path of the Robotiq adapter, as listed by `ls /dev/serial/by-id/`.

## Packages Overview

### 1. `diana_follower_controllers` (external)

This package provides the joint follower for Diana robots, with the hardware connection supplied by `diana_ros2`.

#### Key Features:

- Follows seven-axis joint position targets using a joint impedance controller.
- Supports one or two Diana arms through per-robot settings and namespaces.

#### Launch Files:

- **`follower.launch.py`**: Starts the Diana bringup and loads the selected controllers.

### 2. `diana_gello_state_publisher`
This package provides a ROS 2 node that reads input from the GELLO and publishes it as `sensor_msgs/msg/JointState` messages.

#### Key Features:
- Publishes GELLO state to the `/gello/joint_states` topic.
- Optionally sets the internal control parameters of the Dynamixel motors. This allows for [virtual springs and dampers](#virtual-springs-dampers) in the GELLO joints.

#### Launch Files:
- **`main.launch.py`**: Launches the GELLO publisher node.

### 3. `robotiq_gripper_bringup` (optional, external)

This package connects a supported Robotiq gripper to the Diana setup.

#### Key Features:

- Accepts gripper width commands on the configured `gripper_client/target_gripper_width_percent` topic.
- Keeps each gripper in its own namespace in dual-arm setups.

#### Launch Files:

- **`robotiq_gripper_controller_client.launch.py`**: Starts the Robotiq interface and gripper command client.

## Build and Test

> ⚠️ **Important:**  
> All commands for building and testing must be executed from the `ros2` directory of this repository.

### Building the project

Build the Diana GELLO publisher:

```bash
colcon build --packages-select diana_gello_state_publisher
```

### Testing the project

Run the tests for the Diana GELLO publisher:

```bash
colcon test --packages-select diana_gello_state_publisher
```

## Troubleshooting

### SerialException(msg.errno, "could not open port {}: {}".format(self._port, msg))

The open com port could not be opened. Possible reasons are:
- Check that the GELLO YAML contains the device name from `ls /dev/serial/by-id`. For the calibration script's `--port` argument, pass the full path, such as `/dev/serial/by-id/usb-FTDI_***`.
- The device was plugged in after the docker container started, re-open the container
  
### Diana driver or SDK does not match the robot

Check that the `robot_type` in the GELLO and follower configurations matches the actual Diana arm. The Diana SDK build must support that same model. See the [Diana driver setup instructions](https://github.com/AgileRobots-APAC/diana_ros2#select-the-diana-arm-for-libfranka-static-build) before rebuilding the driver for a different arm type.

### The movement of the follower robot is slightly jerky

If the movements of the follower robot do not feel smooth or you experience frequent force threshold errors, this may be related to high USB latency on your machine. `latency_timer=1` is required for unique ~50 Hz at 115200 baud (and 100 Hz at 1 Mbps). To fix this, try the following (non-permanent) fix **on your host PC**:

1. Check which `ttyUSBx`/`ttyACMx` is mapped to your U2D2 or OpenRB-150 device: `ls -la /dev/serial/by-id/`
2. Reduce the USB latency from the default 16ms to 1ms: `echo 1 | sudo tee /sys/bus/usb-serial/devices/ttyUSB0/latency_timer` (replace `ttyUSB0` with your actual device)

If this helps, you can add a permanent udev rule:
1. Create a new file `/etc/udev/rules.d/99-gello.rules` **on your host PC**:
    ```
    # Lower latency_timer (1 instead of default 16 ms) & permission fix for U2D2 and OpenRB-150 devices
    ACTION=="add", ATTRS{idVendor}=="0403", ATTRS{idProduct}=="6014" MODE="0666", ATTR{device/latency_timer}="1"
    ACTION=="add", ATTRS{idVendor}=="2f5d", ATTRS{idProduct}=="2202" MODE="0666", ATTR{device/latency_timer}="1"
    ```
    > Note: This also sets the device permissions (`MODE="0666"`), this part is optional.
2. Reload and trigger the new rules: `sudo udevadm control --reload-rules && sudo udevadm trigger`
3. Unplug and replug your U2D2 or OpenRB-150 devices

## Acknowledgements
The source code for the Robotiq gripper control is based on
[ros2_robotiq_gripper](https://github.com/PickNikRobotics/ros2_robotiq_gripper.git), licensed under the BSD 3-Clause license.

