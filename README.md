
# tkMcapDecode

`tkMcapDecode` is a Python utility designed to decode `.mcap` log files. It extracts and converts specific topics from the logs into a structured, usable format.

## Installation & Usage

### 1. Install Dependencies
Ensure you have the required Python packages installed by running:
```
pip install -r requirements.txt
```
### 2. Decode an MCAP File
Run the decoding script and pass the path to your `.mcap` file as an argument:
```
python3 decode_mcap.py file_to_read.mcap
```

## Extracted Data: Radar Point Cloud

The script extracts various topics from the `.mcap` file. For the radar point cloud, the `decodeCloud` function parses the raw data into a custom NumPy array (`points`) based on the dtype defined in `cloud.py`. This standard array format makes it easy to manipulate or convert the data for downstream applications


Below is the structure of the decoded `PointRadarInfo` data:

| Field | Type | Description |
| :--- | :--- | :--- |
| `x`, `y`, `z` | `float32` | 3D spatial coordinates of the point. |
| `intensity` | `float32` | Normalized intensity value (range: 0 to 1). |
| `snr` | `float32` | Signal-to-Noise Ratio. |
| `max_unambiguous_velocity` | `float32` | The maximum unambiguous velocity of the radar. |
| `radial_ambiguous_velocity` | `float32` | The ambiguous radial velocity for each individual point. |
| `radial_unambiguous_velocity`| `float32` | *Placeholder field (currently left at `0`).* |
| `compensated_vx` | `float32` | *Placeholder field (currently left at `0`).* |
| `compensated_vy` | `float32` | *Placeholder field (currently left at `0`).* |
| `time` | `float32` | *Placeholder field (currently left at `0`).* |

> **Note:** The raw data may contain an `st_0` field, but this is automatically ignored and discarded by the decoding function.



## Extracted Data: other messages
In addition to point clouds, various other types of data can be extracted from the MCAP files. The tables below outline the internal structure and specific fields of these messages. Every message includes a `head` (Header) containing the timestamp and metadata.

### `tk::msg::BoundingBox`
Used for representing detected/tracked objects in 3D space.

| Field | Type | Description |
| :--- | :--- | :--- |
| **`pose`** | `tk::math::PoseCovd` | 3D Position and orientation of the object (with covariance). |
| **`twist`** | `tk::math::TwistCovd` | Linear and angular velocity of the object (with covariance). |
| **`size`** | `tk::math::Vec<double, 3>` | 3D dimensions of the bounding box (length, width, height). |
| **`id`** | `uint64_t` | Unique tracking identifier for the object. |
| **`classId`** | `uint64_t` | Classification ID of the object. |
| **`probability`** | `float` | Confidence score or detection probability of the object. |

### `tk::msg::CarState`
Contains comprehensive telemetry and dynamic data of the ego-vehicle.

| Field | Type | Description |
| :--- | :--- | :--- |
| **`speed`** | `double` | Vehicle longitudinal speed. |
| **`steerAngle` / `wheelAngle`** | `double` | Steering wheel angle and actual tire steering angle. |
| **`throttle` / `brakePressure`** | `double` | Throttle and brake pedal inputs/pressures. |
| **`engineTorque` / `engineFrictionTorque`** | `double` | Applied engine torque and internal friction torque. |
| **`engineTemperature`** | `double` | Engine operating temperature. |
| **`gear`** | `tk::navigation::VehicleGear` | Current engaged gear state (Enum). |
| **`parkBrake`** | `double` | Parking brake status/pressure. |
| **`rpm`** | `uint32_t` | Engine revolutions per minute. |
| **`batteryVoltage` / `fuelLevel`** | `double` | Current battery voltage and fuel tank level. |
| **`wheelSpeeds`** | `VectorStatic<double, 16>` | Array containing the rotational speeds of individual wheels. |

### `tk::msg::Imu`
Inertial Measurement Unit data for raw acceleration and rotation rates.

| Field | Type | Description |
| :--- | :--- | :--- |
| **`orientation`** | `tk::math::Quaterniond` | 3D orientation represented as a quaternion. |
| **`angularVelocity`** | `tk::math::Vec<double, 3>` | 3D rotational speed (roll, pitch, yaw rates). |
| **`linearAcceleration`** | `tk::math::Vec<double, 3>` | 3D linear acceleration (x, y, z axes). |
| **`*Cov`** | `tk::math::Mat<double, 3, 3>` | 3x3 Covariance matrices for orientation, velocity, and acceleration. |

### `tk::msg::Odometry`
Estimated vehicle position and velocity relative to a specific reference frame.

| Field | Type | Description |
| :--- | :--- | :--- |
| **`twistFrameId`** | `tk::data::String<64>` | Reference frame name for the velocity data. |
| **`pose`** | `tk::math::PoseCovd` | Estimated position and orientation in the global/local frame. |
| **`twist`** | `tk::math::TwistCovd` | Estimated linear and angular velocity in the twist frame. |